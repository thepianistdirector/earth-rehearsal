// Existing owner CLI session only. No login, status writes or review dispatch.
const {execFileSync} = require('node:child_process');
const {readFileSync, writeFileSync} = require('node:fs');
const {join} = require('node:path');
const {attributed, declaredEffort} = require('./review-bound.cjs');
const {commit, family, stamp, bodyHash} = require('./review-record.cjs');
const {models} = require('./review-models.json');
const repository = 'thepianistdirector/earth-rehearsal';

async function get(path) {
    const route = path === '/user' ? 'user' : 'repos/' + repository + path;
    try {
        return JSON.parse(execFileSync('gh', ['api', '--hostname', 'github.com', '--method', 'GET', route],
            {encoding: 'utf8', timeout: 15000, stdio: ['ignore', 'pipe', 'pipe']}));
    } catch { throw new Error('Required GitHub read unavailable'); }
}

async function preflight(number, roles, destination, read = get) {
    if (!Number.isSafeInteger(number) || number < 1 || !destination ||
        !Array.isArray(roles) || roles.length !== 3) throw new Error('Expected PR, three roles and receipt path');
    const families = roles.map(role => {
        const [model, effort, ...extra] = role.split('@');
        const group = family(model, models);
        if (!group || model === 'gpt-6.2-astra' || !['high', 'xhigh'].includes(effort) || extra.length) {
            throw new Error('Unsupported model or effort');
        }
        return group;
    });
    if (new Set(families).size !== 3) throw new Error('Three independent families required');
    const [author, effort] = roles[0].split('@');
    const project = await read('');
    const pr = await read('/pulls/' + number);
    const base = (await read('/branches/main')).commit.sha;
    const head = pr.head.sha;
    if (project.full_name !== repository || project.default_branch !== 'main' ||
        pr.merged || pr.locked || declaredEffort(pr.body) !== effort || pr.state !== 'open' ||
        pr.number !== number || pr.base.ref !== 'main' ||
        pr.base.repo.full_name !== repository || !commit(base) || !commit(head) || !attributed(pr.body, author)) {
        throw new Error('Check open PR, base and executed author');
    }
    const workflow = await read('/actions/workflows/review-bound.yml');
    if (workflow.state !== 'active') throw new Error('Inactive review-bound workflow');
    for (const file of ['workflows/review-metadata.yml', 'workflows/review-bound.yml',
                        'review-preflight.cjs', 'review-history.cjs', 'grouped-reviews.json',
                        'review-models.json', 'review-record.cjs', 'review-bound.cjs']) {
        const remote = await read('/contents/.github/' + file + '?ref=' + base);
        if (!remote?.content || !Buffer.from(remote.content, 'base64').equals(readFileSync(join(__dirname, file)))) {
            throw new Error('Default branch has a different or missing ' + file);
        }
    }
    const issue = await read('/issues/' + number);
    if (!Number.isSafeInteger(project.owner?.id) || (await read('/user')).id !== project.owner.id ||
        !project.permissions?.push || !Array.isArray(await read('/issues/' + number + '/comments?per_page=1')) ||
        issue.locked !== false || issue.state !== 'open' || !issue.pull_request) {
        throw new Error('Owner comment path unavailable');
    }
    const comparison = await read('/compare/' + base + '...' + head + '?per_page=1');
    const subject = {repository, pr_number: number, head_sha: head, base_sha: base,
        pr_body_sha256: bodyHash(pr.body), merge_base_sha: comparison.merge_base_commit.sha};
    const status = (await read('/commits/' + head + '/status')).statuses.find(s => s.context === 'review-bound');
    const prefix = 'https://github.com/' + repository + '/actions/runs/';
    if (!commit(subject.merge_base_sha) || status?.creator?.login !== 'github-actions[bot]' ||
        status.creator.type !== 'Bot' || status.state !== 'failure' ||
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
        latest.base.ref !== 'main' || latest.locked || latest.user?.id !== pr.user?.id ||
        latest.state !== 'open' || latest.body !== pr.body) {
        throw new Error('PR or base changed during preflight');
    }
    const receipt = {subject, author, roles, consumer: status.target_url, checked_at: new Date().toISOString()};
    writeFileSync(destination, JSON.stringify(receipt, null, 2) + '\n', {flag: 'wx', mode: 0o600});
}

module.exports = {preflight};
if (require.main === module) {
    preflight(Number(process.argv[2]), process.argv.slice(3, -1), process.argv.at(-1)).then(
        () => console.log('Readiness receipt saved. All reviews remain pending.'),
        error => { console.error('Audit blocked. ' + error.message); process.exitCode = 1; });
}
