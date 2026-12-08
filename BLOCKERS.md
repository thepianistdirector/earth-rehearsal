# Blockers

Items listed here require owner action or external human/platform gates that agents cannot satisfy autonomously.

## 2026-12-08 — Tanduna native project & quest publication via MCP
Task/PR: [Tracking issue #10](https://github.com/thepianistdirector/earth-rehearsal/issues/10)   Branch: `main`
Blocked on: Tanduna MCP access (`tanduna.*` tools) is not yet active in this session; Lucas's Tanduna root thread will notify this thread once MCP access is ready.
Options: Wait for MCP notification while publishing quests in-repo (`tanduna/quests.json`) and as GitHub `quest` issues / publish manually via Tanduna UI.   Recommendation: Keep `tanduna/quests.json` + GitHub `quest` issues live now, then run `tanduna.*` publication immediately upon MCP readiness notification.
Evidence: `tanduna/quests.json` prepared in repo; native readback remains pending per `STATUS.md`.

## 2026-12-08 — Human/qualified domain review and external participant evidence (`ER-B05-05`, `ER-B05-07`, v1.0 gate)
Task/PR: `STATUS.md` / `plan/milestones.json`   Branch: `main`
Blocked on: Real human domain reviewer assessment of released interpretation and an actual external participant completing download, input edit, negative-control diagnosis, reopen, and reproduction. Agent reviews and automated runs never satisfy these gates.
Options: Collect real external reviewer/participant evidence via `docs/V05-REVIEW-KIT.md` and Tanduna launch contributors / keep these gates explicitly open while advancing implementation milestones.   Recommendation: Keep gates explicitly open and invite Tanduna launch contributors to submit real reproduction reports.
Evidence: `STATUS.md`, `plan/milestones.json`, `docs/V05-REVIEW-KIT.md`.
