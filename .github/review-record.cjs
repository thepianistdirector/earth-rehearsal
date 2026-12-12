// The repository owner checks the private evidence. A digest identifies the
// retained evidence and cannot establish what a provider actually executed.
const {createHash} = require('node:crypto');
const astra = 'gpt-6.3-astra';
const opus = 'claude-opus-5-5';
const identities = {
    [astra]: 'openai', 'gpt-6.2-astra': 'openai', [opus]: 'anthropic',
    'gemini-4-neon': 'google', 'gemini-4-neon-high': 'google'
};
function family(id, models) {
    if (typeof id === 'string' && Object.hasOwn(identities, id) &&
        Object.hasOwn(models, id) && models[id] === identities[id]) return models[id];
}

const string = x => typeof x === 'string' && x.trim().length > 0;
const commit = x => string(x) && /^[0-9a-f]{40}$/.test(x);
const fields = ['repository', 'pr_number', 'head_sha', 'base_sha', 'merge_base_sha', 'pr_body_sha256'];
const stamp = subject => createHash('sha256').update(
    JSON.stringify(fields.map(key => subject[key]))).digest('hex').slice(0, 24);

const only = (obj, keys) => obj !== null && typeof obj === 'object' && !Array.isArray(obj) &&
    Object.keys(obj).every(key => keys.includes(key));
const proofKeys = ['model', 'head_sha', 'merge_base_sha', 'effort', 'evidence_sha256'];

function historyValid(data, proof, retain) {
    if (data.round !== 3 || !Array.isArray(data.history) || data.history.length !== 3 ||
        !Array.isArray(data.corrections) || !data.corrections.length) return false;
    const open = new Map();
    for (const [index, round] of data.history.entries()) {
        if (!only(round, ['round', 'head_sha', 'merge_base_sha', 'reviews']) ||
            round.round !== index + 1 || !commit(round.head_sha) || round.head_sha === data.head_sha ||
            !commit(round.merge_base_sha) || !Array.isArray(round.reviews) || round.reviews.length !== 2) return false;
        // Preserve the actual grouped pair. Supplementary evidence cannot count as approval.
        const [primary, supplement] = round.reviews;
        if (!proof(primary, opus, round) || !proof(supplement, astra, round) ||
            !['APPROVE', 'CHANGES', 'NEEDS_EVIDENCE'].includes(primary.verdict) ||
            !['CLEAR', 'FINDINGS', 'UNVERIFIED'].includes(supplement.verdict)) return false;
        for (const review of round.reviews) {
            if (!only(review, [...proofKeys, 'verdict', 'findings']) || !Array.isArray(review.findings) ||
                (['CHANGES', 'FINDINGS'].includes(review.verdict) && !review.findings.length)) return false;
            for (const finding of review.findings) {
                if (!string(finding)) return false;
                open.set(round.round + '/' + finding, round.head_sha);
            }
        }
    }
    const resultKeys = ['head_sha', 'result', 'command', 'evidence_sha256'];
    for (const item of data.corrections) {
        if (!only(item, ['round', 'finding', 'change', 'before', 'after']) ||
            !only(item.before, resultKeys) || !only(item.after, resultKeys)) return false;
        if (!Number.isInteger(item?.round) || !string(item.finding) || !string(item.change)) return false;
        const key = item.round + '/' + item.finding;
        const {before, after} = item;
        if (!open.has(key) || before?.head_sha !== open.get(key) || after?.head_sha !== data.head_sha ||
            before.result !== 'FAIL' || after.result !== 'PASS' ||
            !string(before.command) || before.command !== after.command ||
            !retain(before.evidence_sha256) || !retain(after.evidence_sha256)) return false;
        open.delete(key);
    }
    return open.size === 0;
}

function validate(data, subject, models) {
    if (!only(data, [...fields, 'author_model', 'verified_effort', 'verdict', 'round', 'approvals',
                     'history', 'corrections']) || fields.some(key => data[key] !== subject[key]) ||
        ![1, 2, 3].includes(data.round) || !['APPROVE', 'BUILDER_FIXED'].includes(data.verdict)) return false;
    const seen = new Set();
    function retain(hash) {
        if (!string(hash) || !/^[0-9a-f]{64}$/.test(hash) || seen.has(hash)) return false;
        seen.add(hash);
        return true;
    }
    function proof(entry, model, revision) {
        return entry?.model === model && family(model, models) && model !== 'gpt-6.2-astra' &&
            entry.head_sha === revision.head_sha && entry.merge_base_sha === revision.merge_base_sha &&
            ['high', 'xhigh'].includes(entry.effort) && retain(entry.evidence_sha256);
    }
    if (!only(data.verified_effort, ['author']) || !only(data.verified_effort.author, proofKeys) ||
        !proof(data.verified_effort.author, data.author_model, subject) ||
        !Array.isArray(data.approvals) || data.approvals.length !== 2) return false;
    const families = new Set([family(data.author_model, models)]);
    for (const review of data.approvals) {
        if (!only(review, [...proofKeys, 'verdict']) ||
            review.verdict !== 'APPROVE' || !proof(review, review.model, subject)) return false;
        families.add(family(review.model, models));
    }
    if (families.size !== 3) return false;
    if (data.verdict === 'BUILDER_FIXED') return historyValid(data, proof, retain);
    return !Object.hasOwn(data, 'history') && !Object.hasOwn(data, 'corrections');
}

const bodyHash = body => createHash('sha256').update(body.trim()).digest('hex');
module.exports = {commit, family, stamp, validate, bodyHash, only, string};
