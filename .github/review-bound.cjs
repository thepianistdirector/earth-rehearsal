// Loaded only from the default branch. Never load the candidate tree or CI artifacts.
const {commit, stamp, validate} = require('./review-record.cjs');
const {models} = require('./review-models.json');
const marker = '<!-- review-bound v1 -->';
const marked = body => typeof body === 'string' && body.trimStart().startsWith(marker);

function attributed(body, author) {
    const lines = (body || '').split(/\r?\n/).filter(line => /^\s*Built-by:/i.test(line));
    return lines.length === 1 && lines[0].trimEnd() === 'Built-by: ' + author;
}

function parse(body) {
    const match = /^\s*```json\s*([\s\S]*?)\s*```\s*$/.exec(body.trimStart().slice(marker.length));
    try { return match && JSON.parse(match[1]); } catch { return null; }
}

async function run({github, context}) {
    const {eventName, payload, repo, sha} = context;
    const {repos, pulls, issues} = github.rest;
    const {repository, workflow_run: ci} = payload;
    const name = repository.full_name;
    if (name !== repo.owner + '/' + repo.repo || repository.default_branch !== 'main' || !commit(sha)) return;
    const main = async () => (await repos.getBranch({...repo, branch: 'main'})).data.commit.sha;
    const mergeBase = async (base, head) => (await repos.compareCommitsWithBasehead({
        ...repo, basehead: base + '...' + head, per_page: 1
    })).data.merge_base_commit.sha;
    const ownerRecord = c => c?.user?.type === 'User' && c.user.id === repository.owner.id &&
        c.user.login === repo.owner && marked(c.body);
    const getPull = async number => (await pulls.get({...repo, pull_number: number})).data;
    const latest = async number => (await github.paginate(issues.listComments,
        {...repo, issue_number: number, per_page: 100})).filter(ownerRecord).at(-1);
    const current = pr => pr.state === 'open' && pr.base.ref === 'main' && pr.base.sha === sha &&
        pr.base.repo.full_name === name && commit(pr.head.sha);
    const related = pr => eventName !== 'workflow_run' ||
        [pr.head.sha, pr.merge_commit_sha].includes(ci.head_sha);

    async function evaluate(number) {
        const pr = await getPull(number);
        if (!current(pr) || !related(pr)) return;
        const head = pr.head.sha;
        // Never restore an older approval after a withdrawal. A prior status
        // can only raise the minimum comment ID, never authorize a verdict.
        const {data: combined} = await repos.getCombinedStatusForRef({...repo, ref: head});
        const prior = combined.statuses.find(s => s.context === 'review-bound' &&
            s.creator?.login === 'github-actions[bot]');
        let floor = Number(prior?.description?.match(/ #(\d+)$/)?.[1] || 0);
        const post = (state, description) => repos.createCommitStatus({
            ...repo, sha: head, state, context: 'review-bound',
            description: description + (floor ? ' #' + floor : ''),
            target_url: 'https://github.com/' + name + '/actions/runs/' + context.runId
        });
        await post('pending', 'Checking owner evidence');
        const subject = {repository: name, pr_number: number, head_sha: head, base_sha: sha,
            merge_base_sha: await mergeBase(sha, head)};
        if (!commit(subject.merge_base_sha)) return;
        const receipt = stamp(subject);
        const last = await latest(number);
        if (last) floor = Math.max(floor, last.id);
        if (eventName === 'issue_comment' && (payload.action === 'deleted' && ownerRecord(payload.comment) ||
            marked(payload.changes?.body?.from) && !marked(payload.comment?.body) &&
            payload.comment?.user?.id === repository.owner.id)) {
            floor = Math.max(floor, payload.comment.id);
            return post('failure', 'Owner record withdrawn');
        }
        if (!last && !floor) return post('pending', 'Awaiting owner evidence ' + receipt);
        if (!last || last.id !== floor || !last.created_at || last.created_at !== last.updated_at) {
            return post('failure', 'Owner record withdrawn or edited');
        }
        const data = parse(last.body);
        if (commit(data?.head_sha) && data.head_sha !== head) {
            return post('pending', 'Awaiting owner evidence ' + receipt);
        }
        if (!validate(data, subject, models) || !attributed(pr.body, data.author_model)) {
            return post('failure', 'Invalid, incomplete or stale owner evidence');
        }
        if (data.verdict === 'BUILDER_FIXED') {
            let next = head;
            for (const item of [...data.history].reverse()) {
                if (await mergeBase(sha, item.head_sha) !== item.merge_base_sha ||
                    (next !== item.head_sha && await mergeBase(item.head_sha, next) !== item.head_sha)) {
                    return post('failure', 'Prior commits do not match the correction history');
                }
                next = item.head_sha;
            }
        }
        const fresh = await getPull(number);
        const check = await latest(number);
        if (!current(fresh) || fresh.head.sha !== head || !attributed(fresh.body, data.author_model) ||
            check?.id !== last.id || check.body !== last.body || check.updated_at !== last.updated_at ||
            await main() !== sha) return;
        await post('success', 'Independent evidence verified ' + receipt);
    }

    if (eventName === 'issue_comment' && payload.issue?.pull_request) {
        if (await main() === sha) await evaluate(payload.issue.number);
        return;
    }
    if (eventName === 'workflow_run') {
        if (ci?.event !== 'pull_request' || ci.path !== '.github/workflows/ci.yml' ||
            ci.repository?.full_name !== name || !commit(ci.head_sha)) return;
    } else if (eventName !== 'push' || payload.ref !== 'refs/heads/main') return;
    if (await main() !== sha) return;
    const open = await github.paginate(pulls.list, {...repo, state: 'open', base: 'main', per_page: 100});
    const errors = [];
    for (const pr of open.filter(related)) {
        try { await evaluate(pr.number); } catch (err) { errors.push(err); }
    }
    if (errors.length) throw new Error('Review lookup or status update failed for ' + errors.length + ' PR(s)');
}

module.exports = {run, attributed};
