// Run with node --test .github/review-models.test.cjs. Exercise the checked-in
// GitHub Script with local in-memory API fixtures. No GitHub writes or tokens.
const {readFileSync} = require('node:fs');
const {join} = require('node:path');
const test = require('node:test');
const assert = require('node:assert/strict');
const read = file => readFileSync(join(__dirname, file), 'utf8');
const policy = read('review-models.json');
const source = read('workflows/review-bound.yml').split('          script: |\n')[1];
const evaluate = new (Object.getPrototypeOf(async function () {}).constructor)(
    'context', 'github', 'core', source);
const astra = 'gpt-6.3-astra';
const old = 'gpt-6.2-astra';
const opus = 'claude-opus-5-5';
const sha = 'a'.repeat(40);

async function check(author, reviewer, overrides = {}, base = policy) {
    const context = {repo: {owner: 'fixture', repo: 'local'}, eventName: 'pull_request_target',
                     payload: {pull_request: {number: 1}}};
    const pr = {head: {sha}, base: {ref: 'main'}, body: 'Built-by: ' + author};
    const record = {author_model: author, reviewer_model: reviewer, head_sha: sha,
                    round: 1, verdict: 'APPROVE', ...overrides};
    const statuses = [];
    const github = {
        rest: {
            pulls: {get: async () => ({data: pr})},
            repos: {
                getContent: async ({path, ref}) => {
                    assert.equal(path, '.github/review-models.json');
                    assert.equal(ref, 'main');
                    return {data: {content: Buffer.from(base).toString('base64')}};
                },
                createCommitStatus: async status => statuses.push(status)
            },
            issues: {listComments() {}}
        },
        paginate: async () => [{user: {login: 'fixture'},
            body: '<!-- review-bound v1 -->\n```json\n' + JSON.stringify(record) + '\n```'}]
    };
    await evaluate(context, github, {info() {}});
    assert.equal(statuses.length, 1);
    assert.equal(statuses[0].sha, sha);
    return statuses[0].state;
}

test('exact current model in either role with an independent family', async () => {
    assert.equal(JSON.parse(policy).models[astra], 'openai');
    assert.equal(await check(astra, opus), 'success');
    assert.equal(await check('gemini-4-neon', astra), 'success');
    assert.equal(await check(astra, astra), 'failure');
    assert.equal(await check('gemini-4-neon', 'gemini-4-neon-high'), 'failure');
});

test('no aliases, stale head, mismatched author or retrospective reclassification', async () => {
    for (const id of [old, 'gpt', 'gpt-6.3', 'gpt-6.3-astra-high']) {
        assert.equal(await check(id, opus), 'failure');
        assert.equal(await check(opus, id), 'failure');
    }
    assert.equal(await check(astra, opus, {head_sha: 'b'.repeat(40)}), 'failure');
    assert.equal(await check(astra, opus, {author_model: old}), 'failure');
    const historical = policy.replace(astra, old);
    assert.equal(await check(astra, opus, {}, historical), 'failure');
    assert.equal(await check(old, opus, {}, historical), 'success');
});
