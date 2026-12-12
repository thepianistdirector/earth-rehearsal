// Loaded only from the default branch. Never load the candidate tree or CI artifacts.
const {historicalReview} = require('./review-history.cjs');
const archive = require('./grouped-reviews.json');
const {commit, stamp, validate, bodyHash} = require('./review-record.cjs');
const {models} = require('./review-models.json');
const marker = '<!-- review-bound v1 -->';
const marked = body => typeof body === 'string' && body.trimStart().startsWith(marker);

function declaredEffort(body) {
    const lines = (body || '').split(/\r?\n/).filter(line => /^\s*Built-by-effort:/i.test(line));
    return lines.length === 1 && /^Built-by-effort: (high|xhigh)$/.exec(lines[0])?.[1];
}

function attributed(body, author) {
    const lines = (body || '').split(/\r?\n/).filter(line => /^\s*Built-by:/i.test(line));
    return lines.length === 1 && lines[0].trimEnd() === 'Built-by: ' + author;
}

function parse(body) {
    const match = /^\s*```json\s*([\s\S]*?)\s*```\s*$/.exec(body.trimStart().slice(marker.length));
    try { return match && JSON.parse(match[1]); } catch { return null; }
}

// This repository is public. Read CI metadata without adding Actions privileges.
async function publicRun(repository, id) {
    const response = await fetch('https://api.github.com/repos/' + repository + '/actions/runs/' + id,
        {redirect: 'error', signal: AbortSignal.timeout(15000)});
    if (!response.ok) throw new Error('CI evidence unavailable');
    return response.json();
}

// A complete but superseded ordinary record can signal readiness only.
// Validate it against its original binding before issuing a new failure receipt.
function staleOrdinary(data, subject) {
    if (!commit(data?.base_sha) || !commit(data.merge_base_sha) ||
        typeof data.pr_body_sha256 !== 'string' || !/^[0-9a-f]{64}$/.test(data.pr_body_sha256)) return false;
    if (data.base_sha === subject.base_sha && data.merge_base_sha === subject.merge_base_sha &&
        data.pr_body_sha256 === subject.pr_body_sha256) return false;
    return validate(data, {...subject, base_sha: data.base_sha, merge_base_sha: data.merge_base_sha,
        pr_body_sha256: data.pr_body_sha256}, models);
}

async function run({github, context, readRun = publicRun}) {
    const {eventName, payload, repo, sha} = context;
    const {repos, pulls, issues} = github.rest;
    const {repository, workflow_run: ci} = payload;
    const name = repository.full_name;
    if (!Number.isSafeInteger(repository.owner.id) || repository.owner.login !== repo.owner ||
        name !== repo.owner + '/' + repo.repo || repository.default_branch !== 'main' || !commit(sha)) return;
    const main = async () => (await repos.getBranch({...repo, branch: 'main'})).data.commit.sha;
    const mergeBase = async (base, head) => (await repos.compareCommitsWithBasehead({
        ...repo, basehead: base + '...' + head, per_page: 1
    })).data.merge_base_commit.sha;
    const byOwner = c => c?.user?.type === 'User' && c.user.id === repository.owner.id &&
        c.user.login === repo.owner;
    const ownerRecord = c => byOwner(c) && marked(c.body);
    const getPull = async number => (await pulls.get({...repo, pull_number: number})).data;
    const list = async number => (await github.paginate(issues.listComments,
        {...repo, issue_number: number, per_page: 100})).filter(ownerRecord);
    const openPulls = () => github.paginate(pulls.list, {...repo, state: 'open', per_page: 100});
    const current = pr => pr.state === 'open' && !pr.merged && pr.base.ref === 'main' &&
        pr.base.repo.full_name === name && commit(pr.head.sha);
    const related = pr => eventName !== 'workflow_run' ||
        [pr.head.sha, pr.merge_commit_sha].includes(ci.head_sha);

    const post = (head, state, description) => repos.createCommitStatus({
        ...repo, sha: head, state, context: 'review-bound', description,
        target_url: 'https://github.com/' + name + '/actions/runs/' + context.runId
    });

    // Only the authenticated removal event can provide the missing ID.
    // Do not depend on the remaining comments, current branch or an open PR.
    async function rememberRemoval(number, id) {
        if (!Number.isSafeInteger(id) || id <= 0) throw new Error('Invalid owner comment ID');
        let head;
        try {
            const pr = await getPull(number);
            if (pr.number === number && pr.base.repo.full_name === name) head = pr.head.sha;
        } catch {
            // The immutable archive can identify a pinned candidate for denial only.
        }
        if (!commit(head) && archive.repository === name) head = archive.pulls?.[number]?.candidate;
        if (!commit(head)) throw new Error('No verified head for withdrawal');
        await post(head, 'failure', 'Owner record withdrawn !' + id + ' #' + id);
    }

    // A failed read or a concurrent writer may have replaced the latest status.
    // Fold every page of GitHub's append-only history. It can only restrict a pass.
    async function counters(head) {
        const statuses = await github.paginate(repos.listCommitStatusesForRef, {...repo, ref: head, per_page: 100});
        let floor = 0, withdrawn = 0;
        for (const status of statuses) {
            if (status.context !== 'review-bound' || status.creator?.login !== 'github-actions[bot]') continue;
            const match = /(?: !(\d+))? #(\d+)$/.exec(status.description);
            if (!match) continue;
            withdrawn = Math.max(withdrawn, Number(match[1] || 0));
            floor = Math.max(floor, withdrawn, Number(match[2]));
        }
        return {floor, withdrawn};
    }

    async function evaluate(number) {
        const pr = await getPull(number);
        if (pr.number !== number || !current(pr) || !related(pr)) return;
        const head = pr.head.sha;
        // Never restore an older approval after a withdrawal. A prior status
        // can only raise the minimum comment ID, never authorize a verdict.
        let floor = 0, withdrawn = 0;
        async function decide() {
            ({floor, withdrawn} = await counters(head));
            const subject = {repository: name, pr_number: number, head_sha: head, base_sha: sha,
                pr_body_sha256: bodyHash(pr.body || ''), merge_base_sha: await mergeBase(sha, head)};
            if (!commit(subject.merge_base_sha)) throw new Error('No merge base');
            const receipt = stamp(subject);
            const comments = await list(number);
            const last = comments.at(-1);
            if (last && Number.isSafeInteger(last.id)) floor = Math.max(floor, last.id);
            const records = new Map();
            let previous = 0;
            for (const item of comments) {
                if (!Number.isSafeInteger(item.id) || item.id <= previous || !item.created_at ||
                    item.created_at !== item.updated_at) return ['failure', 'Edited or ambiguous record'];
                records.set(item.id, parse(item.body));
                previous = item.id;
            }
            if (!last && !floor) return ['failure', 'Awaiting owner evidence ' + receipt];
            if (!last || last.id !== floor || last.id <= withdrawn) {
                return ['failure', 'Owner record withdrawn or edited'];
            }
            const data = records.get(last.id);
            if (commit(data?.head_sha) && data.head_sha !== head) {
                return ['failure', 'Awaiting owner evidence ' + receipt];
            }
            const effort = declaredEffort(pr.body);
            if (!effort || !attributed(pr.body, data?.author_model)) {
                return ['failure', 'Missing exact attribution or high effort'];
            }
            if (data?.mode === 'neon-quota-outage') {
                const valid = comments[0].id > withdrawn && pr.user?.id === repository.owner.id && pr.user.login === repo.owner &&
                    pr.head.repo?.full_name === name && data.author_model === 'gpt-6.3-astra' &&
                    await historicalReview(archive, {repository: name, number, head, target: sha,
                        base: subject.merge_base_sha, body: subject.pr_body_sha256, models, effort, records,
                        mergeBase, readRun, getCommit: async ref => (await repos.getCommit({...repo, ref})).data});
                if (!valid) return ['failure', 'Incomplete or unverified historical evidence'];
            } else {
                if (staleOrdinary(data, subject)) {
                    return ['failure', 'Awaiting owner evidence ' + receipt];
                }
                if (!validate(data, subject, models) || data.verified_effort.author.effort !== effort) {
                    return ['failure', 'Invalid, incomplete or stale owner evidence'];
                }
                if (data.verdict === 'BUILDER_FIXED') {
                    let next = head;
                    for (const item of [...data.history].reverse()) {
                        if (await mergeBase(sha, item.head_sha) !== item.merge_base_sha ||
                            (next !== item.head_sha && await mergeBase(item.head_sha, next) !== item.head_sha)) {
                            return ['failure', 'Prior commits do not match the correction history'];
                        }
                        next = item.head_sha;
                    }
                }
            }
            const matches = (await openPulls()).filter(p => p.head.sha === head);
            if (matches.length !== 1 || matches[0].number !== number ||
                JSON.stringify(await list(number)) !== JSON.stringify(comments) || await main() !== sha) {
                return ['failure', 'Ambiguous head or changed evidence'];
            }
            return ['success', (data.mode ? 'Verified historical evidence ' : 'Independent evidence verified ') + receipt];
        }
        let result;
        try {
            result = await decide();
        } catch {
            result = ['failure', 'Could not verify trusted evidence'];
        }
        try {
            const fresh = await getPull(number);
            if (fresh.state !== 'open' || fresh.merged || fresh.head.sha !== head) return;
            if (!current(fresh) || fresh.body !== pr.body || fresh.user?.id !== pr.user?.id ||
                fresh.head.repo?.full_name !== pr.head.repo?.full_name) result = ['failure', 'PR changed'];
            if (result[0] === 'success') {
                const latest = await counters(head);
                if (latest.withdrawn > withdrawn || latest.floor > floor) {
                    result = ['failure', 'Withdrawal history changed during verification'];
                }
            }
        } catch {
            result = ['failure', 'Could not confirm current PR'];
        }
        const [state, description] = result;
        await post(head, state, description + (withdrawn ? ' !' + withdrawn : '') + (floor ? ' #' + floor : ''));
    }

    if (eventName === 'issue_comment' && payload.issue?.pull_request) {
        const deleted = payload.action === 'deleted' && ownerRecord(payload.comment);
        const unmarked = payload.action === 'edited' && byOwner(payload.comment) &&
            marked(payload.changes?.body?.from) && !marked(payload.comment.body);
        if (deleted || unmarked) return rememberRemoval(payload.issue.number, payload.comment.id);
        if (await main() === sha) await evaluate(payload.issue.number);
        return;
    }
    if (eventName === 'workflow_run') {
        const paths = ['.github/workflows/ci.yml', '.github/workflows/review-metadata.yml'];
        if (ci?.event !== 'pull_request' || !paths.includes(ci.path) ||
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

module.exports = {run, attributed, declaredEffort};
