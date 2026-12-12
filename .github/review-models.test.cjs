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
const body = 'Built-by: ' + astra + '\nBuilt-by-effort: high';
const hash = text => require('node:crypto').createHash('sha256').update(text).digest('hex');
const subject = {pr_body_sha256: hash(body), repository, pr_number: 12, head_sha: sha, base_sha: base, merge_base_sha: fork};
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
    assert.match(workflow, /workflow_run:\s+workflows: \[CI, Review metadata\]\s+types: \[completed\]/);
    assert.match(workflow, /ref: \$\{\{ github.sha \}\}/);
    assert.match(workflow, /persist-credentials: false/);
    assert.doesNotMatch(workflow, /head_sha|download-artifact|github\.event\.pull_request/);
    assert.match(read('workflows/ci.yml'), /node --test \.github\/review-models\.test\.cjs/);
});

const owner = {login: repository.split('/')[0], type: 'User', id: 45};
const repo = {owner, full_name: repository, default_branch: 'main'};
const pr = {state: 'open', number: 12, base: {ref: 'main', sha: base, repo}, head: {sha},
            body, user: owner, merged: false};
const comment = data => ({user: owner, id: 7,
    created_at: '2026-12-12T01:00:00Z', updated_at: '2026-12-12T01:00:00Z',
    body: '<!-- review-bound v1 -->\n```json\n' + JSON.stringify(data) + '\n```'});
const run = {event: 'pull_request', path: '.github/workflows/ci.yml', head_sha: sha, repository: repo};
const workflow = read('workflows/review-bound.yml');
const script = new (Object.getPrototypeOf(async function () {}).constructor)(
    'context', 'github', 'require', workflow.split('          script: |\n')[1]);

async function deliver({event = 'issue_comment', changes = {}, comments = [comment(record())],
                        pull = pr, merge = fork, reread = pull, ancestry = true, next = comments, previous = 0,
                        duplicate = false, moved = false, fixture = {}, journal = [], fault = '',
                        compare = null} = {}) {
    const context = {repo: {owner: owner.login, repo: 'earth-rehearsal'}, runId: 45, sha: base, eventName: event,
        payload: {repository: repo, action: 'created', issue: {number: pull.number, pull_request: {}}, ...changes}};
    const results = [];
    function read(source, value) {
        if (source === fault) throw new Error('Simulated unavailable ' + source);
        return value;
    }
    const history = () => read('statuses', [...journal, ...(previous ? [{
        context: 'review-bound', creator: {login: 'github-actions[bot]'},
        description: typeof previous === 'string' ? previous : 'Owner record withdrawn #' + previous
    }] : [])]);
    let reads = 0, lists = 0, branches = 0;
    const github = {rest: {
        pulls: {list() {}, get: async () => ({data: read('pull', reads++ ? reread : pull)})},
        issues: {listComments() {}},
        repos: {
            getCommit: async () => ({data: fixture.commit}),
            listCommitStatusesForRef() {},
            getCombinedStatusForRef: async () => ({data: {statuses: history().slice(0, 1)}}),
            getBranch: async () => ({data: {commit: {sha: read('main', moved && branches++ ? fork : base)}}}),
            compareCommitsWithBasehead: async ({basehead}) => {
                const [from, to] = read('compare', basehead.split('...'));
                if (compare) return {data: {merge_base_commit: {sha: compare(from, to)}}};
                return {data: {merge_base_commit: {sha: from === base || !ancestry ? merge : from}}};
            },
            createCommitStatus: async status => results.push(status)
        }
    }, paginate: async method => {
        if (method === github.rest.repos.listCommitStatusesForRef) return history();
        if (method === github.rest.pulls.list) return duplicate ? [pull, pull] : [pull];
        assert.equal(method, github.rest.issues.listComments);
        return read('comments', lists++ ? next : comments);
    }};
    await script(context, github, path => {
        assert.equal(path, './.github/review-bound.cjs');
        return {run: args => require('./review-bound.cjs').run({...args, readRun: async (repo, id) => {
            assert.equal(repo, repository);
            assert.equal(id, 432);
            return fixture.run;
        }})};
    });
    assert.ok(results.length <= 1);
    if (results.length) assert.ok(['success', 'failure'].includes(results[0].state));
    for (const status of results) {
        journal.unshift({...status, creator: {login: 'github-actions[bot]'}});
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
        assert.equal(await deliver({comments}), 'failure');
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

const plan = author => [author + '@high', opus + '@high', neon + '@high'];
function api() {
    const files = ['review-preflight.cjs', 'review-history.cjs', 'grouped-reviews.json', 'workflows/review-metadata.yml', 'review-models.json', 'review-bound.cjs', 'review-record.cjs', 'workflows/review-bound.yml'];
    return {
        '': {...repo, permissions: {push: true}}, '/user': owner, '/issues/12/comments?per_page=1': [],
        '/pulls/12': pr, '/issues/12': {locked: false, state: 'open', pull_request: {}},
        '/branches/main': {commit: {sha: base}},
        ['/compare/' + base + '...' + sha + '?per_page=1']: {merge_base_commit: {sha: fork}},
        '/actions/workflows/review-bound.yml': {state: 'active', id: 1},
        ['/commits/' + sha + '/status']: {statuses: [{
            creator: {login: 'github-actions[bot]', type: 'Bot'}, context: 'review-bound',
            state: 'failure', description: 'Awaiting owner evidence ' + stamp(subject),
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
    const check = (fixtures, author = astra) => preflight(12, plan(author), receipt, async path => fixtures[path]);
    for (const mutate of [f => f['/issues/12'].locked = true,
                          f => f['/commits/' + sha + '/status'].statuses[0].state = 'pending',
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
    assert.equal(await deliver({comments: [comment(previous)]}), 'failure');
    const fixtures = api();
    fixtures['/commits/' + sha + '/status'].statuses[0].description += ' #7';
    const dir = mkdtempSync(join(tmpdir(), 'next-'));
    try {
        await preflight(12, plan(astra), join(dir, 'receipt'), async path => fixtures[path]);
    } finally {
        rmSync(dir, {recursive: true});
    }
});

test('a correction cannot carry an unresolved result or omit retained evidence', () => {
    refuses(fixed, [r => r.corrections[0].unresolved = true, r => delete r.corrections[0].before,
        r => r.corrections[0].after.outcome = 'FAIL', r => delete r.history[1].reviews[1].evidence_sha256]);
});

test('reader binds the exact description and effort and writes once', async () => {
    assert.equal(await deliver({pull: {...pr, body: pr.body + '\nchanged'}}), 'failure');
    assert.equal(await deliver({pull: {...pr, body: pr.body.replace('high', 'low')}}), 'failure');
    assert.equal(await deliver({pull: {...pr, body: pr.body + '\nBuilt-by-effort: high'}}), 'failure');
    assert.equal(await deliver({duplicate: true}), 'failure');
    assert.equal(await deliver({event: 'workflow_run', changes: {
        workflow_run: {...run, path: '.github/workflows/review-metadata.yml'}
    }}), 'success');
});

const archive = require('./grouped-reviews.json');
const priorRounds = {
    34: ['fd9a67ecc737adcbfde20497ec3b8610be7a6957', '56078c10e93380f9fe9ce5b5883595228b3078aa'],
    41: ['86d3f0ee5434030f2744bf1a21968797aa2ee9f7', 'c01de4a4590f0b1928dcfcd0c90903b86c5b17e2'],
    43: ['059e7f215505daf6ca510ec87a5045f753f2d170', 'f76e9d0a19d7f81e1148048a1552e961d88e1708']
};

// Synthetic owner records for in-memory tests. These are not provider evidence.
function example(number = 35) {
    const pin = archive.pulls[number];
    const head = pin.candidate;
    const fixed = pin.reviewed !== head;
    const pull = {...pr, number, head: {sha: head, repo}, base: {...pr.base, sha: pin.base}};
    const common = {author_model: astra, author_effort: 'high', pr_body_sha256: hash(body),
        base_sha: pin.base, evidence_sha256: pin.digest};
    const rows = [];
    const rounds = [...(priorRounds[number] || []), pin.reviewed].map((head_sha, index) => {
        const round = fixed ? index + 1 : 3;
        const technical = rows.length * 10 + 10;
        const shared = {...common, round, head_sha, effort: 'high'};
        const verdict = round > 1 || number === 43 ? 'APPROVE' : number === 34 ? 'NEEDS_EVIDENCE' : 'CHANGES';
        rows.push({...shared, reviewer_model: opus, review_id: archive.sources[round].opus,
            verdict, findings: verdict === 'APPROVE' ? [] : ['T']});
        rows.push({...shared, reviewer_model: astra, review_id: archive.sources[round].astra,
            verdict: fixed ? 'FINDINGS' : 'CLEAR', findings: fixed ? ['S' + round] : []});
        return {head_sha, base_sha: pin.base, round, technical, supplementary: technical + 10};
    });
    const fixes = rows.flatMap(row => row.findings.map(id => ({id, finding: 'Fixture error',
        correction: 'Reject invalid row', test: 'node --test demo', before: 'Accepted row', after: 'Rejected row'})));
    rows.push({...common, mode: 'neon-quota-outage', repo: repository, pull_number: number,
        target_sha: base, head_sha: head, round: 3, quota_evidence_sha256: archive.quotaEvidence,
        ...fixed ? {kind: 'builder_correction', verdict: 'BUILDER_FIXED', reviewed_parent: pin.reviewed,
            checks: 'node --test demo', check_run_id: 432, rounds, fixes}
            : {kind: 'grouped_review', verdict: 'RECORDED', technical: 10, supplementary: 20}});
    return {pull, merge: pin.base, rows, fixture: {
        commit: {sha: head, parents: [{sha: pin.reviewed}]},
        run: {id: 432, name: 'CI', event: 'pull_request', path: '.github/workflows/ci.yml',
            head_sha: head, head_repository: repo, repository: repo, status: 'completed',
            conclusion: 'success', pull_requests: [{number, head: {sha: head}}]}
    }};
}

async function historical(number, mutate = () => {}) {
    const input = example(number);
    mutate(input, input.rows.at(-1));
    input.comments ??= input.rows.map((row, i) => ({...comment(row), id: (i + 1) * 10}));
    return deliver(input);
}

test('only pinned candidates can use the verified historical route', async () => {
    assert.deepEqual(Object.keys(archive.pulls), ['34','35','36','38','39','41','42','43','44']);
    for (const number of Object.keys(archive.pulls)) {
        assert.equal(await historical(Number(number)), 'success', number);
    }
    const {historicalReview} = require('./review-history.cjs');
    for (const empty of [null, {}, {pulls: {}}, {...archive, pulls: {}}]) {
        assert.equal(await historicalReview(empty, {number: 35, repository}), false);
    }
});

test('archived receipts reject altered binding, external authors and later withdrawals', async () => {
    for (const n of [35, 34]) {
        for (const change of [
            x => x.pull.number = 45, x => x.pull.user = {...owner, id: 92},
            x => x.pull.head.repo = {full_name: 'elsewhere/fork'}, x => x.pull.body += '!',
            x => x.pull.head.sha = sha, x => x.merge = fork, x => x.duplicate = true,
            (x, r) => r.target_sha = fork, (x, r) => r.quota_evidence_sha256 = hash('incorrect'),
            (x, r) => r.evidence_sha256 = hash('incorrect'), (x, r) => r.author_effort = 'medium',
            (x, r) => r.reviewer_model = astra, (x, r) => r.unresolved = ['F'],
            x => x.rows[0].review_id = x.rows[1].review_id, x => x.rows[0].reviewer_model = astra,
            x => x.rows[1].reviewer_model = old, x => x.rows[1].effort = ['high'],
            x => x.rows[1].verdict = 'UNVERIFIED', x => x.rows.at(-3).verdict = 'CHANGES',
            x => x.rows[1].pr_body_sha256 = hash('stale'), x => x.rows.push({verdict: 'REVOKED'}),
            x => x.rows.push(null), x => x.next = [],
            x => x.comments = x.rows.map((r,i) => ({...comment(r), id: (i+1)*10,
                user: i === 1 ? {...owner, id: 92} : owner})),
            x => x.comments = x.rows.map((r,i) => ({...comment(r), id: (i+1)*10,
                updated_at: i === 0 ? 'edited' : comment(r).created_at})),
            x => {
                x.comments = x.rows.map((r,i) => ({...comment(r), id: (i+1)*10}));
                x.comments.splice(-2, 0, {...comment({verdict: 'REVOKED'}), id: x.comments.at(-3).id + 1});
            }
        ]) assert.notEqual(await historical(n, change), 'success', String(change));
    }
});

test('correction must cover the complete ordered history, exact parent and verified CI run', async () => {
    for (const change of [
        (x, r) => r.rounds.pop(), (x, r) => r.rounds.reverse(), (x, r) => r.rounds[0].technical = 20,
        (x, r) => r.fixes.pop(), (x, r) => r.fixes[0].before = r.fixes[0].after,
        (x, r) => r.fixes[0].test = '', (x, r) => r.fixes[0].unresolved = true,
        (x, r) => r.checks = '', x => x.ancestry = false, x => x.rows[0].head_sha = sha,
        x => x.rows[0].verdict = 'APPROVE', x => x.rows[3].findings = [],
        x => x.fixture.commit.parents.push({sha}), x => x.fixture.commit.parents[0].sha = sha,
        x => x.fixture.run.head_sha = sha, x => x.fixture.run.event = 'push',
        x => x.fixture.run.status = 'in_progress', x => x.fixture.run.conclusion = 'failure',
        x => x.fixture.run.pull_requests = [], x => x.fixture.run.id++,
        x => x.fixture.run.path = 'other', x => x.fixture.run.repository = {full_name:'other'},
        x => x.fixture.run.head_repository = {full_name:'other'}
    ]) assert.notEqual(await historical(41, change), 'success', String(change));
});

test('preflight requires the actual owner, comment access and a supported independent plan', async t => {
    const dir = mkdtempSync(join(tmpdir(), 'plan-'));
    t.after(() => rmSync(dir, {recursive: true}));
    const check = (fixtures, roles = plan(astra)) => preflight(12, roles, join(dir, 'receipt'), async path => fixtures[path]);
    for (const roles of [[], [astra], plan(old), plan('external'), plan('codex'),
                          [astra + '@high', astra + '@high', opus + '@high'],
                          [astra + '@high', neon + '@high', neon + '-high@high'],
                          [astra + '@high', opus + '@low', neon + '@high'],
                          [astra + '@xhigh', opus + '@high', neon + '@high'],
                          [astra + '@high', opus + '@high', neon + '-medium@high']]) {
        await assert.rejects(check(api(), roles));
    }
    for (const mutate of [f => f['/user'] = {id: 92}, f => f[''].permissions.push = false,
        f => f['/issues/12/comments?per_page=1'] = null,
        f => f['/pulls/12'] = {...pr, body: body + ' changed'},
        f => delete f['/contents/.github/grouped-reviews.json?ref=' + base]]) {
        const fixtures = api();
        mutate(fixtures);
        await assert.rejects(check(fixtures));
    }
});

test('archived approval cannot reappear after an intervening record is removed', async () => {
    const previous = 'Owner record withdrawn !25 #30';
    assert.equal(await historical(35, x => x.previous = previous), 'failure');
    assert.equal(await historical(34, x => x.previous = 'Owner record withdrawn !55 #70'), 'failure');
});

test('an open PR needs a stable target, description, comments and unique head', async () => {
    for (const change of [
        x => x.reread = {...x.pull, body: body + ' changed'},
        x => x.reread = {...x.pull, user: {...owner, id: 8}},
        x => x.moved = true, x => x.pull.merged = true, x => x.pull.state = 'closed',
        x => x.pull.base.ref = 'elsewhere',
        x => x.next = x.rows.map((r,i) => ({...comment({...r, verdict:'REVOKED'}), id: (i+1)*10})),
        x => x.rows[0].author_effort = 'low', x => x.rows[0].reviewer_model = 'claude-opus',
        x => x.rows[0].review_id = archive.sources[1].opus, x => x.rows[0].findings = ['OPEN'],
        x => x.rows[1].findings = ['OPEN'], x => x.rows[1].review_id = archive.sources[3].opus,
        (x, r) => r.pull_number++, (x, r) => r.repo = 'another/project',
        (x, r) => r.supplementary = r.technical, (x, r) => r.head_sha = sha
    ]) assert.notEqual(await historical(35, change), 'success', String(change));
});

test('metadata notifications have no access and no candidate checkout', () => {
    const notification = read('workflows/review-metadata.yml');
    assert.match(notification, /permissions: \{\}/);
    assert.match(notification, /types: \[edited\]/);
    assert.doesNotMatch(notification, /uses:|pull_request_target|github\.event/);
    assert.deepEqual(workflow.match(/\S+: write/g), ['statuses: write']);
    assert.match(workflow, /issue_comment:\s+types: \[created, edited, deleted\]/);
});

function pinnedInput(number = 35) {
    const input = example(number);
    input.comments = input.rows.map((row, i) => ({...comment(row), id: (i + 1) * 10}));
    return input;
}

function removeObjection(action) {
    const objection = {...comment({verdict: 'REVOKED'}), id: 15};
    if (action === 'deleted') return {action, comment: objection};
    return {action, comment: {...objection, body: 'Removed'}, changes: {body: {from: objection.body}}};
}

for (const scenario of ['closed', 'edited sibling', 'comments', 'compare', 'statuses', 'main', 'pull']) {
    test('O1 remember withdrawal through ' + scenario, async () => {
        for (const action of ['deleted', 'edited']) {
            const input = pinnedInput();
            const journal = [];
            if (scenario === 'closed') input.pull.state = 'closed';
            if (scenario === 'edited sibling') input.comments[0].updated_at = 'changed';
            const state = await deliver({...input, journal, fault: scenario, changes: removeObjection(action)});
            assert.equal(state, 'failure');
            assert.match(journal[0].description, / !15 #\d+$/);
            assert.equal(await deliver({...pinnedInput(), journal}), 'failure');
        }
    });
}

test('A1 preserve withdrawal after a failed status read and recovery', async () => {
    const journal = [];
    const input = {...pinnedInput(), journal};
    assert.equal(await deliver({...input, changes: removeObjection('deleted')}), 'failure');
    assert.match(journal[0].description, / !15 #/);
    assert.equal(await deliver({...input, fault: 'statuses'}), 'failure');
    assert.equal(await deliver(input), 'failure');
    assert.match(journal[0].description, / !15 #30$/);
});

test('A1 use the strongest counters even when a later write hides them', async () => {
    const journal = ['Owner record withdrawn !5 #5', 'Owner record withdrawn !15 #30'].map(description =>
        ({context: 'review-bound', description, creator: {login: 'github-actions[bot]'}}));
    assert.equal(await deliver({...pinnedInput(), journal}), 'failure');
    assert.match(journal[0].description, / !15 #30$/);
});

function renewal(number) {
    const input = pinnedInput(number);
    const final = input.rows.at(-1);
    const last = input.comments.at(-1);
    input.comments.push({...last, id: last.id + 10});
    input.comments[input.comments.length - 2] = {...comment({...final, target_sha: input.merge}), id: last.id};
    return input;
}

for (const number of [35, 41]) {
    test('A2 renew target without rewriting prior evidence #' + number, async () => {
        assert.equal(await deliver(renewal(number)), 'success');
        const repeated = renewal(number);
        repeated.comments.push({...repeated.comments.at(-1), id: 100});
        assert.equal(await deliver(repeated), 'failure');
        for (const mutate of [
            x => x.comments.splice(-1, 0, {...comment({verdict: 'REVOKED'}), id: x.comments.at(-1).id - 1}),
            x => x.comments[0].updated_at = 'edited',
            x => x.comments.at(-2).body = comment({...x.rows.at(-1), target_sha: x.merge, round: 1}).body,
            x => x.comments.at(-1).body = comment({...x.rows.at(-1), evidence_sha256: hash('other')}).body,
            x => x.comments.at(-1).body = comment({...x.rows.at(-1), target_sha: fork}).body,
            x => x.compare = () => fork,
            x => x.previous = 'Owner record withdrawn !15 #30',
            x => x.comments.at(-2).body = comment({...x.rows.at(-1), target_sha: x.merge, verdict: 'REVOKED'}).body
        ]) {
            const input = renewal(number);
            mutate(input);
            assert.equal(await deliver(input), 'failure', String(mutate));
        }
    });
}

for (const change of ['description', 'target']) {
    test('A3 allow fresh preflight on same-head ' + change + ' change', async t => {
        const journal = [];
        const pull = change === 'description' ? {...pr, body: body + '\nUpdated'} : pr;
        const old = record();
        if (change === 'target') old.base_sha = 'e'.repeat(40);
        const input = {pull, journal, comments: [comment(old)]};
        assert.equal(await deliver(input), 'failure');
        const fixtures = api();
        fixtures['/pulls/12'] = pull;
        fixtures['/commits/' + sha + '/status'].statuses[0].description = journal[0].description;
        const dir = mkdtempSync(join(tmpdir(), 'fresh-'));
        t.after(() => rmSync(dir, {recursive: true}));
        const file = join(dir, 'receipt');
        await preflight(12, plan(astra), file, async path => fixtures[path]);
        const saved = JSON.parse(readFileSync(file, 'utf8'));
        assert.deepEqual(saved.subject, {...subject, pr_body_sha256: hash(pull.body)});
        for (const invalid of [{verdict: 'CHANGES'}, {approvals: []}, {author_model: 'gpt'},
                               {pr_body_sha256: 'bad'}, {base_sha: null}]) {
            assert.equal(await deliver({...input, comments: [comment({...old, ...invalid})]}), 'failure');
            assert.doesNotMatch(journal[0].description, /Awaiting owner evidence/);
        }
    });
}

test('O1 ignore unrelated deletions and untrusted unmark events', async () => {
    for (const action of ['deleted', 'edited']) {
        const changes = removeObjection(action);
        changes.comment.user = {...owner, id: 9};
        assert.equal(await deliver({...pinnedInput(), changes}), 'success');
    }
    assert.equal(await deliver({...pinnedInput(), changes: {
        action: 'deleted', comment: {...comment({}), body: 'unrelated'}
    }}), 'success');
});

test('A2 renewal requires forward target ancestry and a stable merge base', async () => {
    const start = 'e'.repeat(40);
    const mid = 'd'.repeat(40);
    const input = renewal(35);
    const final = input.rows.at(-1);
    input.comments[2].body = comment({...final, target_sha: start}).body;
    input.comments.splice(3, 0, {...comment({...final, target_sha: mid}), id: 35});
    const compare = (a, b) => b === input.pull.head.sha ? input.merge : a;
    assert.equal(await deliver({...input, compare}), 'success');
    for (const [left, right] of [[start, mid], [mid, base], [start, input.pull.head.sha]]) {
        assert.equal(await deliver({...input, compare: (a, b) =>
            a === left && b === right ? fork : compare(a, b)}), 'failure');
    }
});
