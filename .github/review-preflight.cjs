// Public GitHub GETs only. No token, status writes or review dispatch.
const {readFileSync, writeFileSync} = require('node:fs');
const {join} = require('node:path');
const {attributed} = require('./review-bound.cjs');
const {commit, family, stamp} = require('./review-record.cjs');
const {models} = require('./review-models.json');
const repository = 'thepianistdirector/earth-rehearsal';

async function get(path) {
    const response = await fetch('https://api.github.com/repos/' + repository + path,
        {redirect: 'error', signal: AbortSignal.timeout(15000)});
    if (!response.ok) throw new Error('GitHub read failed (' + response.status + ')');
    return response.json();
}

async function preflight(number, author, destination, read = get) {
    if (!Number.isSafeInteger(number) || number < 1 || !destination || !family(author, models)) {
        throw new Error('Expected PR number, supported author model and new private receipt path');
    }
    const project = await read('');
    const pr = await read('/pulls/' + number);
    const base = pr.base.sha;
    const head = pr.head.sha;
    if (project.full_name !== repository || project.default_branch !== 'main' ||
        pr.state !== 'open' || pr.number !== number || pr.base.ref !== 'main' ||
        pr.base.repo.full_name !== repository || !commit(base) || !commit(head) || !attributed(pr.body, author)) {
        throw new Error('Check open PR, base and executed author');
    }
    const workflow = await read('/actions/workflows/review-bound.yml');
    if (workflow.state !== 'active') throw new Error('Inactive review-bound workflow');
    for (const file of ['workflows/review-bound.yml', 'review-models.json', 'review-record.cjs', 'review-bound.cjs']) {
        const remote = await read('/contents/.github/' + file + '?ref=' + base);
        if (!remote?.content || !Buffer.from(remote.content, 'base64').equals(readFileSync(join(__dirname, file)))) {
            throw new Error('Default branch has a different or missing ' + file);
        }
    }
    const issue = await read('/issues/' + number);
    if (issue.locked !== false || issue.state !== 'open' || !issue.pull_request) {
        throw new Error('Owner comment path unavailable');
    }
    const comparison = await read('/compare/' + base + '...' + head + '?per_page=1');
    const subject = {repository, pr_number: number, head_sha: head, base_sha: base,
        merge_base_sha: comparison.merge_base_commit.sha};
    const status = (await read('/commits/' + head + '/status')).statuses.find(s => s.context === 'review-bound');
    const prefix = 'https://github.com/' + repository + '/actions/runs/';
    if (!commit(subject.merge_base_sha) || status?.creator?.login !== 'github-actions[bot]' ||
        status.creator.type !== 'Bot' || status.state !== 'pending' ||
        status.description?.replace(/ #\d+$/, '') !== 'Awaiting owner evidence ' + stamp(subject) ||
        !status.target_url?.startsWith(prefix) || !/^\d+$/.test(status.target_url.slice(prefix.length))) {
        throw new Error('Missing current review-bound readiness status');
    }
    const run = await read('/actions/runs/' + status.target_url.slice(prefix.length));
    if (run.workflow_id !== workflow.id || run.path !== '.github/workflows/review-bound.yml' ||
        !['workflow_run', 'push', 'issue_comment'].includes(run.event) || run.head_sha !== base ||
        run.status !== 'completed' || run.conclusion !== 'success') {
        throw new Error('No working default-branch consumer for this PR');
    }
    const latest = await read('/pulls/' + number);
    if ((await read('/branches/main')).commit.sha !== base || latest.head.sha !== head ||
        latest.base.sha !== base || latest.state !== 'open' || latest.body !== pr.body) {
        throw new Error('PR or base changed during preflight');
    }
    const receipt = {subject, author, consumer: status.target_url, checked_at: new Date().toISOString()};
    writeFileSync(destination, JSON.stringify(receipt, null, 2) + '\n', {flag: 'wx', mode: 0o600});
}

module.exports = {preflight};
if (require.main === module) {
    preflight(Number(process.argv[2]), process.argv[3], process.argv[4]).then(
        () => console.log('Readiness receipt saved. All reviews remain pending.'),
        error => { console.error('Audit blocked. ' + error.message); process.exitCode = 1; });
}
