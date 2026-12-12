// Historical receipts only. The immutable default-branch checkout supplies all pins.
const {isDeepStrictEqual} = require('node:util');
const {commit, family, only, string} = require('./review-record.cjs');
const astra = 'gpt-6.3-astra';
const opus = 'claude-opus-5-5';
const digest = value => string(value) && /^[a-f0-9]{64}$/.test(value);
const high = value => ['high', 'xhigh'].includes(value);

// Earlier reviewed commits and literal technical outcomes for the three fixes.
// The supplementary result was FINDINGS in each of these rounds.
const earlier = {
    34: [['fd9a67ecc737adcbfde20497ec3b8610be7a6957', 'NEEDS_EVIDENCE'],
         ['56078c10e93380f9fe9ce5b5883595228b3078aa', 'APPROVE']],
    41: [['86d3f0ee5434030f2744bf1a21968797aa2ee9f7', 'CHANGES'],
         ['c01de4a4590f0b1928dcfcd0c90903b86c5b17e2', 'APPROVE']],
    43: [['059e7f215505daf6ca510ec87a5045f753f2d170', 'APPROVE'],
         ['f76e9d0a19d7f81e1148048a1552e961d88e1708', 'APPROVE']]
};

const shared = ['head_sha', 'base_sha', 'pr_body_sha256', 'author_model', 'author_effort', 'round'];
const receipt = [...shared, 'reviewer_model', 'review_id', 'effort', 'verdict', 'findings', 'evidence_sha256'];
const disposition = [...shared, 'repo', 'pull_number', 'target_sha', 'mode', 'kind', 'verdict',
    'quota_evidence_sha256', 'evidence_sha256'];

function covers(fixes, findings) {
    if (!Array.isArray(fixes) || !fixes.length) return false;
    const fields = ['id', 'finding', 'correction', 'test', 'before', 'after'];
    for (const fix of fixes) {
        if (!only(fix, fields) || !fields.every(key => string(fix[key])) ||
            fix.before.trim() === fix.after.trim() || !findings.delete(fix.id)) return false;
    }
    return findings.size === 0;
}

async function verifiedRun(record, {repository, number, head, getCommit, readRun}) {
    const id = record.check_run_id;
    if (!string(record.checks) || !Number.isSafeInteger(id) || id <= 0) return false;
    const current = await getCommit(head);
    if (current.sha !== head || current.parents?.length !== 1 ||
        current.parents[0].sha !== record.reviewed_parent) return false;
    const run = await readRun(repository, id);
    return run.id === id && run.path === '.github/workflows/ci.yml' && run.name === 'CI' &&
        run.repository?.full_name === repository && run.head_repository?.full_name === repository &&
        run.event === 'pull_request' && run.head_sha === head && run.status === 'completed' &&
        run.conclusion === 'success' && Array.isArray(run.pull_requests) &&
        run.pull_requests.some(pr => pr.number === number && pr.head?.sha === head);
}

async function historicalReview(archive, binding) {
    const {repository, number, head, base, target, body, effort, models, records, mergeBase} = binding;
    const pin = archive?.pulls?.[number];
    if (!pin || number === 45 || archive.repository !== repository || pin.candidate !== head ||
        pin.base !== base || pin.round !== 3 || pin.opus !== 'APPROVE' ||
        !digest(pin.digest) || !digest(archive.quotaEvidence) || !high(effort) ||
        family(astra, models) !== 'openai' || family(opus, models) !== 'anthropic') return false;
    const fixed = pin.reviewed !== head;
    if (pin.astra !== (fixed ? 'FINDINGS' : 'CLEAR') || fixed !== Object.hasOwn(earlier, number)) return false;
    // Keep the original pairs. An append-only renewal may advance just the
    // target of the final disposition. Never discard earlier objections.
    const rows = [...records];
    const dispositions = rows.splice(fixed ? 6 : 2);
    const final = dispositions.at(-1)?.[1];
    const keys = fixed ? ['rounds', 'fixes', 'reviewed_parent', 'checks', 'check_run_id']
        : ['technical', 'supplementary'];
    if (!only(final, [...disposition, ...keys]) || final.mode !== 'neon-quota-outage' ||
        final.repo !== repository || final.pull_number !== number || final.target_sha !== target ||
        final.head_sha !== head || final.base_sha !== base || final.pr_body_sha256 !== body ||
        final.author_model !== astra || final.author_effort !== effort || final.round !== 3 ||
        final.evidence_sha256 !== pin.digest || final.quota_evidence_sha256 !== archive.quotaEvidence ||
        final.kind !== (fixed ? 'builder_correction' : 'grouped_review') ||
        final.verdict !== (fixed ? 'BUILDER_FIXED' : 'RECORDED')) return false;

    let previousTarget;
    for (const [, row] of dispositions) {
        const tip = row?.target_sha;
        if (!commit(tip) || !isDeepStrictEqual(row, {...final, target_sha: tip}) ||
            (previousTarget && (tip === previousTarget || await mergeBase(previousTarget, tip) !== previousTarget)) ||
            (tip !== target && await mergeBase(tip, head) !== base)) return false;
        previousTarget = tip;
    }

    const steps = fixed ? final.rounds : [final];
    if (!Array.isArray(steps) || steps.length * 2 !== rows.length) return false;
    const seen = new Set([pin.digest, archive.quotaEvidence]);
    const findings = new Set();
    let prior;
    for (const [i, step] of steps.entries()) {
        const round = fixed ? i + 1 : 3;
        const [revision, result] = round === 3 ? [pin.reviewed, pin.opus] : earlier[number][i];
        if (fixed && !only(step, ['round', 'head_sha', 'base_sha', 'technical', 'supplementary'])) return false;
        if (step.round !== round || step.head_sha !== revision || !commit(revision) ||
            step.base_sha !== base || (fixed && await mergeBase(target, revision) !== base) ||
            (prior && await mergeBase(prior, revision) !== prior)) return false;
        prior = revision;
        for (const side of ['opus', 'astra']) {
            const technical = side === 'opus';
            const [id, row] = rows.shift();
            const expected = archive.sources?.[round]?.[side];
            if (!only(row, receipt) || id !== (technical ? step.technical : step.supplementary) ||
                row.head_sha !== revision || row.base_sha !== base || row.round !== round ||
                row.author_model !== astra || row.author_effort !== effort || row.pr_body_sha256 !== body ||
                row.reviewer_model !== (technical ? opus : astra) || !high(row.effort) ||
                !digest(expected) || row.review_id !== expected || seen.has(expected) ||
                ((!fixed || Object.hasOwn(row, 'evidence_sha256')) && row.evidence_sha256 !== pin.digest) ||
                row.verdict !== (technical ? result : pin.astra) ||
                !Array.isArray(row.findings) || !row.findings.every(string) ||
                new Set(row.findings).size !== row.findings.length ||
                (['APPROVE', 'CLEAR'].includes(row.verdict) !== (row.findings.length === 0))) return false;
            seen.add(expected);
            for (const key of row.findings) findings.add(key);
        }
    }
    return !fixed || (final.reviewed_parent === pin.reviewed && covers(final.fixes, findings) &&
        await verifiedRun(final, binding));
}

module.exports = {historicalReview};
