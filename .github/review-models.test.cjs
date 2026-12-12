// In-memory fixtures only. No GitHub writes or model calls.
const {readFileSync, mkdtempSync, rmSync} = require('node:fs');
const {tmpdir} = require('node:os');
const {join} = require('node:path');
const test = require('node:test');
const assert = require('node:assert/strict');
const read = file => readFileSync(join(__dirname, file), 'utf8');
const {validate, family, stamp} = require('./review-record.cjs');
const {preflight} = require('./review-preflight.cjs');
const models = JSON.parse(read('review-models.json')).models;
const astra = 'gpt-6.3-astra';
const old = 'gpt-6.2-astra';
const opus = 'claude-opus-5-5';
const neon = 'gemini-4-neon';
const sha = 'a'.repeat(40);
const base = 'b'.repeat(40);
const fork = 'c'.repeat(40);
const repository = 'thepianistdirector/earth-rehearsal';
const subject = {repository, pr_number: 12, head_sha: sha, base_sha: base, merge_base_sha: fork};
const proof = (model, n, head_sha = sha) => ({
    model, head_sha, merge_base_sha: fork, effort: 'high', evidence_sha256: n.toString(16).padStart(64, 'a')
});
function record(author = astra, first = opus, second = neon) {
    return {...subject, author_model: author, round: 1, verdict: 'APPROVE',
        verified_effort: {author: proof(author, 1)},
        approvals: [first, second].map((id, i) => ({...proof(id, i + 2), verdict: 'APPROVE'}))};
}

function fixed() {
    const history = [1, 2, 3].map(round => {
        const head_sha = String(round).repeat(40);
        return {round, head_sha, merge_base_sha: fork, reviews: [
            {...proof(opus, 10 * round, head_sha), verdict: 'NEEDS_EVIDENCE', findings: []},
            {...proof(astra, 10 * round + 1, head_sha), verdict: round === 3 ? 'FINDINGS' : 'CLEAR',
                findings: round === 3 ? ['CASE-1'] : []}
        ]};
    });
    const command = 'node --test regression.test.cjs';
    return {...record(), round: 3, verdict: 'BUILDER_FIXED', history, corrections: [{
        round: 3, finding: 'CASE-1', change: 'Reject incomplete records',
        before: {head_sha: history[2].head_sha, result: 'FAIL', command, evidence_sha256: 'c'.repeat(64)},
        after: {head_sha: sha, result: 'PASS', command, evidence_sha256: 'd'.repeat(64)}
    }]};
}

const valid = data => validate(data, subject, models);
function refuses(make, mutations) {
    for (const mutate of mutations) {
        const data = make();
        mutate(data);
        assert.equal(valid(data), false, String(mutate));
    }
}

test('exact identities and independent families, including Astra in either role', () => {
    assert.deepEqual(Object.keys(models).filter(id => models[id] === 'openai'), [astra]);
    assert.ok(valid(record()));
    assert.ok(valid(record(opus, astra)));
    assert.ok(valid(record(neon, opus, astra)));
    assert.ok(valid(record(astra, opus, neon + '-high')));
    assert.equal(valid(record(astra, neon, neon + '-high')), false);
    assert.equal(valid(record(neon, opus, neon + '-high')), false);
    assert.equal(valid(record(astra, astra)), false);
    for (const id of [old, 'gpt', 'gpt-6.3', astra + '-high', neon + '-medium', 'constructor',
                      'toString', '__proto__', [neon], [astra], null, 123, {}]) {
        assert.equal(valid(record(id)), false);
        assert.equal(valid(record(astra, opus, id)), false);
    }
    for (const id of [true, ['google'], 'unknown', 'openai', null]) {
        assert.equal(validate(record(), subject, {...models, [neon]: id}), false);
    }
    const historical = JSON.parse(read('review-models.json').replace(astra, old)).models;
    assert.equal(family(old, historical), 'openai');
    assert.equal(family(astra, historical), undefined);
    assert.equal(validate(record(), subject, historical), false);
});

test('one reviewer and no merge base must never produce success', () => {
    refuses(record, [r => r.approvals.pop(), r => delete r.merge_base_sha, r => delete r.approvals,
        r => r.approvals[0].verdict = 'CLEAR', r => r.verdict = 'NEEDS_EVIDENCE',
        r => r.approvals[1].evidence_sha256 = r.approvals[0].evidence_sha256,
        r => r.round = 4, r => r.round = '1', r => r.round = 0, r => r.author_model = old,
        ...Object.keys(subject).map(key => r => r[key] = '0'.repeat(40))]);
});

test('every counted role needs strict effort and exact execution evidence', () => {
    for (const select of [r => r.verified_effort.author, r => r.approvals[0], r => r.approvals[1]]) {
        for (const delta of [{effort: 'medium'}, {effort: ['high']}, {effort: undefined},
                             {model: old}, {head_sha: base}, {merge_base_sha: base},
                             {evidence_sha256: ['a'.repeat(64)]}, {evidence_sha256: null}, {evidence_sha256: 'x'}]) {
            refuses(record, [r => Object.assign(select(r), delta)]);
        }
        const r = record(opus, astra);
        select(r).effort = 'xhigh';
        assert.ok(valid(r));
    }
    refuses(record, [r => delete r.verified_effort, r => r.verified_effort = {reviewer: proof(astra, 1)}]);
});

test('BUILDER_FIXED preserves three prior outcomes and never substitutes for approval', () => {
    assert.ok(valid(fixed()));
    refuses(fixed, [r => r.round = 2, r => r.history.pop(), r => r.history.reverse(),
        r => r.history[2].reviews.pop(), r => r.history[2].reviews[1].verdict = 'APPROVE',
        r => r.history[1].reviews[0].model = astra, r => r.history[0].reviews[1].effort = 'low',
        r => r.history[2].reviews[1].findings = [], r => r.history[2].reviews[1].findings.push('OPEN'),
        r => r.history[2].head_sha = sha, r => r.corrections = [], r => r.corrections[0].change = ' ',
        r => r.corrections[0].before.result = 'PASS', r => r.corrections[0].after.result = 'FAIL',
        r => r.corrections[0].after.command = 'true', r => r.corrections[0].before.head_sha = sha,
        r => r.corrections[0].after.head_sha = fork, r => r.corrections[0].after.evidence_sha256 = 'c'.repeat(64),
        r => r.approvals.pop(), r => r.approvals[1].model = astra, r => r.verdict = 'APPROVE']);
});
test('default branch events load only the trusted revision', () => {
    const workflow = read('workflows/review-bound.yml');
    assert.equal(workflow.includes('pull_request_target'), false);
    assert.match(workflow, /workflow_run:\s+workflows: \[CI\]\s+types: \[completed\]/);
    assert.match(workflow, /ref: \$\{\{ github.sha \}\}/);
    assert.match(workflow, /persist-credentials: false/);
    assert.doesNotMatch(workflow, /head_sha|download-artifact|github\.event\.pull_request/);
    assert.match(read('workflows/ci.yml'), /node --test \.github\/review-models\.test\.cjs/);
});

const owner = {login: repository.split('/')[0], type: 'User', id: 45};
const repo = {owner, full_name: repository, default_branch: 'main'};
const pr = {state: 'open', number: 12, base: {ref: 'main', sha: base, repo}, head: {sha},
            body: 'Built-by: ' + astra};
const comment = data => ({user: owner, id: 7,
    created_at: '2026-12-12T01:00:00Z', updated_at: '2026-12-12T01:00:00Z',
    body: '<!-- review-bound v1 -->\n```json\n' + JSON.stringify(data) + '\n```'});
const run = {event: 'pull_request', path: '.github/workflows/ci.yml', head_sha: sha, repository: repo};
const workflow = read('workflows/review-bound.yml');
const script = new (Object.getPrototypeOf(async function () {}).constructor)(
    'context', 'github', 'require', workflow.split('          script: |\n')[1]);

async function deliver({event = 'issue_comment', changes = {}, comments = [comment(record())],
                        pull = pr, merge = fork, reread = pull, ancestry = true, next = comments, previous = 0} = {}) {
    const context = {repo: {owner: owner.login, repo: 'earth-rehearsal'}, runId: 45, sha: base, eventName: event,
        payload: {repository: repo, action: 'created', issue: {number: 12, pull_request: {}}, ...changes}};
    const results = [];
    let reads = 0, lists = 0;
    const github = {rest: {
        pulls: {list() {}, get: async () => ({data: reads++ ? reread : pull})},
        issues: {listComments() {}},
        repos: {
            getCombinedStatusForRef: async () => ({data: {statuses: previous ? [{
                context: 'review-bound', creator: {login: 'github-actions[bot]'},
                description: 'Owner record withdrawn #' + previous
            }] : []}}),
            getBranch: async () => ({data: {commit: {sha: base}}}),
            compareCommitsWithBasehead: async ({basehead}) => {
                const [from] = basehead.split('...');
                return {data: {merge_base_commit: {sha: from === base || !ancestry ? merge : from}}};
            },
            createCommitStatus: async status => results.push(status)
        }
    }, paginate: async method => method === github.rest.pulls.list ? [pull] : lists++ ? next : comments};
    await script(context, github, path => {
        assert.equal(path, './.github/review-bound.cjs');
        return require('./review-bound.cjs');
    });
    for (const status of results) {
        assert.equal(status.sha, pull.head.sha);
        assert.equal(status.context, 'review-bound');
        assert.match(status.target_url, /\/actions\/runs\/45$/);
    }
    return results.at(-1)?.state;
}

test('live handler requires an authenticated owner, exact attribution and a current record', async () => {
    assert.equal(await deliver(), 'success');
    for (const comments of [[], [{...comment(record()), user: {...owner, id: 6}}],
                             [{...comment(record()), user: {...owner, type: 'Bot'}}]]) {
        assert.equal(await deliver({comments}), 'pending');
    }
    for (const invalid of [null, {}, {head_sha: sha}, {...record(), author_model: old}]) {
        assert.equal(await deliver({comments: [comment(record()), comment(invalid)]}), 'failure');
    }
    for (const body of ['', 'Built-by: ' + old, pr.body + '\n' + pr.body, pr.body + '\nBuilt-by: [broken]']) {
        assert.notEqual(await deliver({pull: {...pr, body}}), 'success');
    }
    assert.notEqual(await deliver({merge: base}), 'success');
    assert.notEqual(await deliver({comments: [{...comment(record()), body: comment(record()).body + '{}'}]}), 'success');
    assert.notEqual(await deliver({changes: {action: 'deleted', comment: comment(record())}}), 'success');
    assert.notEqual(await deliver({next: []}), 'success');
    assert.notEqual(await deliver({reread: {...pr, head: {sha: fork}}}), 'success');
    assert.equal(await deliver({comments: [comment(fixed())]}), 'success');
    assert.notEqual(await deliver({comments: [comment(fixed())], ancestry: false}), 'success');
});

test('trigger paths ignore unrelated events and never evaluate the candidate workflow', async () => {
    const finished = workflow_run => deliver({event: 'workflow_run', changes: {workflow_run, action: 'completed'}});
    assert.equal(await finished(run), 'success');
    for (const delta of [{head_sha: fork}, {path: 'other'}, {event: 'push'}]) {
        assert.equal(await finished({...run, ...delta}), undefined);
    }
    assert.equal(await deliver({event: 'push', changes: {ref: 'refs/heads/main'}}), 'success');
    assert.equal(await deliver({event: 'pull_request'}), undefined);
    assert.equal(await deliver({changes: {issue: {number: 12}}}), undefined);
});

function api() {
    const files = ['review-models.json', 'review-bound.cjs', 'review-record.cjs', 'workflows/review-bound.yml'];
    return {
        '': repo, '/pulls/12': pr, '/issues/12': {locked: false, state: 'open', pull_request: {}},
        '/branches/main': {commit: {sha: base}},
        ['/compare/' + base + '...' + sha + '?per_page=1']: {merge_base_commit: {sha: fork}},
        '/actions/workflows/review-bound.yml': {state: 'active', id: 1},
        ['/commits/' + sha + '/status']: {statuses: [{
            creator: {login: 'github-actions[bot]', type: 'Bot'}, context: 'review-bound',
            state: 'pending', description: 'Awaiting owner evidence ' + stamp(subject),
            target_url: 'https://github.com/' + repository + '/actions/runs/45'
        }]},
        '/actions/runs/45': {status: 'completed', conclusion: 'success', head_sha: base,
            path: '.github/workflows/review-bound.yml', workflow_id: 1, event: 'workflow_run'},
        ...Object.fromEntries(files.map(key => ['/contents/.github/' + key + '?ref=' + base,
            {content: Buffer.from(read(key)).toString('base64')}]))
    };
}

test('audit preflight refuses stale or unavailable consumers, models and receipt paths', async t => {
    const dir = mkdtempSync(join(tmpdir(), 'preflight-'));
    t.after(() => rmSync(dir, {recursive: true}));
    const receipt = join(dir, 'private.json');
    const check = (fixtures, author = astra) => preflight(12, author, receipt, async path => fixtures[path]);
    for (const mutate of [f => f['/issues/12'].locked = true,
                          f => f['/actions/runs/45'].conclusion = 'startup_failure',
                          f => f['/actions/runs/45'].event = 'pull_request',
                          f => f['/actions/workflows/review-bound.yml'].state = 'disabled_manually',
                          f => f['/commits/' + sha + '/status'].statuses[0].creator.login = 'other',
                          f => f['/commits/' + sha + '/status'].statuses[0].description = 'stale',
                          f => f['/contents/.github/review-models.json?ref=' + base].content = '',
                          f => delete f['/contents/.github/review-bound.cjs?ref=' + base]]) {
        const fixtures = api();
        mutate(fixtures);
        await assert.rejects(check(fixtures));
    }
    await assert.rejects(check(api(), old));
    await check(api());
    assert.deepEqual(JSON.parse(readFileSync(receipt, 'utf8')).subject, subject);
    await assert.rejects(check(api()), {code: 'EEXIST'});
});

test('conflicting old verdict fields and edited owner attestations fail closed', async () => {
    const changed = {...comment(record()), updated_at: '2026-12-12T02:00:00Z'};
    assert.equal(await deliver({comments: [changed]}), 'failure');
    assert.equal(await deliver({comments: [comment({...record(), reviewer_model: astra})]}), 'failure');
    assert.equal(await deliver({comments: [comment({...record(), unresolved: ['open']})]}), 'failure');
    assert.equal(await deliver({comments: [{...comment(record()), id: 6}], previous: 7}), 'failure');
    assert.equal(await deliver({comments: [{...comment(record()), id: 8}], previous: 7}), 'success');
});

test('a past head cannot approve the next head or block fresh evidence collection', async () => {
    const previous = {...record(), head_sha: 'd'.repeat(40)};
    assert.equal(await deliver({comments: [comment(previous)]}), 'pending');
    const fixtures = api();
    fixtures['/commits/' + sha + '/status'].statuses[0].description += ' #7';
    const dir = mkdtempSync(join(tmpdir(), 'next-'));
    try {
        await preflight(12, astra, join(dir, 'receipt'), async path => fixtures[path]);
    } finally {
        rmSync(dir, {recursive: true});
    }
});

test('a correction cannot carry an unresolved result or omit retained evidence', () => {
    refuses(fixed, [r => r.corrections[0].unresolved = true, r => delete r.corrections[0].before,
        r => r.corrections[0].after.outcome = 'FAIL', r => delete r.history[1].reviews[1].evidence_sha256]);
});
