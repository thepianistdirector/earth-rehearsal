# Evidence for review-bound

Start from the [audit preflight](../AGENTS.md#pr--review-workflow). Before allocating review time or credits, use an existing owner GitHub CLI session from a trusted checkout of deployed main. The check uses GET requests, verifies owner access to the comment path, compares the installed consumer and model policy with the trusted checkout and requires a successfully executed consumer that posted the specific missing-evidence failure for this exact PR, description, head, target and merge base. The workflow run records execution. Its single commit status records the decision. It checks that the PR is open for comments and reserves a private receipt file. Supply the author and both independent reviewers as three exact model IDs with `@high` or `@xhigh` appended to each. Stop on failure and repeat after any change to the description, head or target. A readiness receipt grants no approval.

When the head stays fixed but the description or target changes, an otherwise valid ordinary record is stale. The reader returns the missing-evidence failure bound to the new description, target and merge base. This allows a fresh preflight. Integration stays blocked until new evidence passes.

The status writer uses the default branch on CI completion, unprivileged description edit notifications, PR comments and pushes to main. It reads PR metadata and GitHub comparisons. It never checks out the proposed changes, uses CI artifacts or reads the model map from the candidate. CI runs separately with read-only access. Keep both checks mandatory.

## Owner record

Only the repository owner can attest after inspecting the private originals. Preserve each executed model ID, including historical GPT-6.2 records. Never infer effort from an ID or convert old records to current approvals. Keep private text, identities and provider links out of comments. Only use public-safe finding IDs, summaries, commands and evidence digests.

Use a new, unedited owner comment beginning with `<!-- review-bound v1 -->` followed by one fenced JSON block. The ordinary path uses the latest marked owner record. Keep the exact `Built-by:` and `Built-by-effort:` lines in the description. Both paths require `pr_body_sha256`, the lowercase SHA-256 of the trimmed UTF-8 PR description. Incomplete older formats cannot grant approval. The [local fixtures](review-models.test.cjs) illustrate the fields using synthetic data.

| Field | Requirement |
| --- | --- |
| `repository`, `pr_number` | Full owner/repository name and integer PR number |
| `head_sha`, `base_sha`, `merge_base_sha` | Full head, current main tip and GitHub comparison merge base |
| `author_model`, `verified_effort.author` | Exact executed ID and its execution proof. The single PR attribution line must agree |
| `round`, `verdict` | Integer 1 through 3 and `APPROVE`, or the correction path below |
| `approvals` | Two separate execution proofs, each with `verdict` set to `APPROVE`. Both other families must be present |

Every execution proof contains `model`, `head_sha`, `merge_base_sha`, `effort` (`high` or `xhigh`) and a distinct lowercase `evidence_sha256` of the retained record. The reader checks the owner's attestation. It cannot authenticate the underlying provider session. For an Astra author, Opus 5.5 and Gemini 4 Neon must independently approve. Supplementary Astra results cannot count. Missing approvals keep integration blocked.

## Ordinary final correction

Use `BUILDER_FIXED` only at round 3 after a genuine correction. The same current proofs and independent approvals are required. Without them, retain the correction privately and leave the gate blocked.

- Supply `history` with three ordered entries. Each has `round`, reviewed `head_sha`, `merge_base_sha` and two `reviews` with execution proofs, exact verdicts and `findings` arrays. Preserve the Opus result (`APPROVE`, `CHANGES` or `NEEDS_EVIDENCE`) and supplementary Astra result (`CLEAR`, `FINDINGS` or `UNVERIFIED`). Keep unchanged reviewed heads when a round reused them. The corrected head must descend from the reviewed commits.
- Supply `corrections` covering each `round` and `finding` ID with a concrete `change`. Each `before` and `after` pair must have the same `command`, the appropriate `head_sha`, its own `evidence_sha256` and a `result` of `FAIL` on the reviewed head and `PASS` on the corrected head.
- If a round, proof or independent approval is absent, preserve the gap. Never fill it with a synthetic result.

## Verified historical group

This repository adapts the [Build Commons contract](https://github.com/thepianistdirector/build-commons/blob/83ac4e327a241276479d77bacda5b25272d54f85/.github/review-bound.md) under owner decision `2026-12-12-tanduna-oss-tanduna-bc73-rollout-fc0f36`. The [archive](grouped-reviews.json) only identifies eligible evidence. No service outage, missing vote, description or digest grants approval by itself. PR 45 and external authors cannot use this route.

The owner must verify every original report, execution identity, finding, test and quota receipt privately before attesting. Do not post if any item is unknown. The consumer reads unedited owner comments on one open PR in order. Use the same marker and one JSON block per comment. Keep all objections intact. A malformed, intervening or withdrawn record blocks this sequence. The only permitted continuation is a target renewal as described below.

Deleting an owner record or removing its marker produces a failure even on a closed PR. The reader recovers the highest withdrawal and comment IDs across all pages of prior GitHub Actions statuses for the head. A failed read cannot authorize a pass. If the live PR lookup fails during withdrawal, the pinned candidate can receive a denial only. Without a verified head the workflow fails.

- Bind each row to `author_model` (`gpt-6.3-astra`), `author_effort`, `pr_body_sha256`, `head_sha`, `round` and `base_sha`. In the historical format, `base_sha` is the merge base. The final record separately binds `target_sha` to live main. The ordinary format above retains both of its original base fields.
- Each pair consists of a technical record from `claude-opus-5-5` followed by a supplementary record from `gpt-6.3-astra`. Include `reviewer_model`, exact `effort`, `verdict`, stable `findings` IDs and the corresponding full round receipt hash as `review_id`. Supplementary CLEAR is never a vote.
- In the final owner record omit `reviewer_model`. Include `repo`, integer `pull_number`, `target_sha`, `mode` set to `neon-quota-outage`, full pinned `quota_evidence_sha256` and per-PR `evidence_sha256`. A new target requires fresh verification.

After main advances, recheck the same candidate, original comments, description, merge base and any correction proof. Append one new unedited owner disposition containing the same fields and values as the preceding disposition except for the new `target_sha`. Keep the original comment IDs. Every successive target must descend from its predecessor and retain the pinned merge base. The latest must equal live main. A duplicate target, modified proof, new review pair or intervening objection blocks renewal.

**Unchanged candidates** (#35, #36, #38, #39, #42, #44) require the exact round-three APPROVE and CLEAR pair, both with empty findings and the per-PR evidence digest. The third record has `kind` set to `grouped_review`, `verdict` set to `RECORDED` and the two numeric comment IDs in `technical` and `supplementary`.

**Corrected candidates** (#34, #41, #43) require all three chronological pairs, including the actual final APPROVE and FINDINGS on the reviewed parent. The seventh record has `kind` set to `builder_correction`, `verdict` set to `BUILDER_FIXED`, `reviewed_parent`, `checks` and `check_run_id` (the CI workflow run ID). Include three ordered `rounds` with `round`, `head_sha`, `base_sha`, `technical` and `supplementary`. Include one `fixes` entry per distinct finding with `id`, `finding`, `correction`, regression command `test` and distinct observed `before` and `after` results. The reader verifies ancestry, the single parent and successful CI for this repository, PR and exact corrected head via public GitHub metadata. A failed lookup blocks the route.

The default branch publishes one `review-bound` status per evaluated head. Recheck the integration ref independently. CI, Gauntlet and other protections still apply. Run `node --test .github/review-models.test.cjs` for offline synthetic cases.
