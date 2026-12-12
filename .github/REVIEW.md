# Evidence for review-bound

Start from the [audit preflight](../AGENTS.md#pr--review-workflow). The check reads public GitHub metadata, compares the installed consumer and model policy with the trusted checkout and requires a completed consumer run that posted a pending status for this exact PR, head, base and merge base. It checks that the PR is open for comments and reserves a private receipt file. The owner must separately confirm the authority to post and the availability of both independent reviewers. A readiness receipt grants no approval.

The status writer uses the default branch on CI completion, PR comments and pushes to main. It reads PR metadata and GitHub comparisons. It never checks out the proposed changes, uses CI artifacts or reads the model map from the candidate. CI runs separately with read-only access. Keep both checks mandatory.

## Owner record

Only the repository owner can attest after inspecting the private originals. Preserve each executed model ID, including historical GPT-6.2 records. Never infer effort from an ID or convert old records to current approvals. Keep private text, identities and provider links out of comments. Only use public-safe finding IDs, summaries, commands and evidence digests.

Use a new, unedited owner comment beginning with `<!-- review-bound v1 -->` followed by one fenced JSON block. Only the latest marked owner record is considered. Incomplete older formats cannot grant approval. The [local fixtures](review-models.test.cjs) illustrate the fields using synthetic data.

| Field | Requirement |
| --- | --- |
| `repository`, `pr_number` | Full owner/repository name and integer PR number |
| `head_sha`, `base_sha`, `merge_base_sha` | Full head, current main tip and GitHub comparison merge base |
| `author_model`, `verified_effort.author` | Exact executed ID and its execution proof. The single PR attribution line must agree |
| `round`, `verdict` | Integer 1 through 3 and `APPROVE`, or the correction path below |
| `approvals` | Two separate execution proofs, each with `verdict` set to `APPROVE`. Both other families must be present |

Every execution proof contains `model`, `head_sha`, `merge_base_sha`, `effort` (`high` or `xhigh`) and a distinct lowercase `evidence_sha256` of the retained record. The reader checks the owner's attestation. It cannot authenticate the underlying provider session. For an Astra author, Opus 5.5 and Gemini 4 Neon must independently approve. Supplementary Astra results cannot count. Missing approvals keep integration blocked.

## Final correction

Use `BUILDER_FIXED` only at round 3 after a genuine correction. The same current proofs and independent approvals are required. Without them, retain the correction privately and leave the gate blocked.

- Supply `history` with three ordered entries. Each has `round`, reviewed `head_sha`, `merge_base_sha` and two `reviews` with execution proofs, exact verdicts and `findings` arrays. Preserve the Opus result (`APPROVE`, `CHANGES` or `NEEDS_EVIDENCE`) and supplementary Astra result (`CLEAR`, `FINDINGS` or `UNVERIFIED`). Keep unchanged reviewed heads when a round reused them. The corrected head must descend from the reviewed commits.
- Supply `corrections` covering each `round` and `finding` ID with a concrete `change`. Each `before` and `after` pair must have the same `command`, the appropriate `head_sha`, its own `evidence_sha256` and a `result` of `FAIL` on the reviewed head and `PASS` on the corrected head.
- If a round, proof or independent approval is absent, preserve the gap. Never fill it with a synthetic result.
