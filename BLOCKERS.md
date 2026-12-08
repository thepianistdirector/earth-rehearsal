# Blockers

Items listed here require owner action or external human/platform gates that automated checks cannot satisfy.

## 2026-12-08 — Tanduna quest-task publication approval
Task/PR: [Tracking issue #10](https://github.com/thepianistdirector/earth-rehearsal/issues/10)   Branch: `main`
Blocked on: The Tanduna project `earth-rehearsal` now carries the 12-month vision, targets G1–G6, delivery arc and quest list, and the 11 open quests (`ER-Q01`–`ER-Q06`, `ER-Q08`–`ER-Q12`) are saved there as tasks with acceptance criteria, allowed paths and required commands. Tanduna lists them as unpublished: making them claimable needs the owner's publication review and approval in the Tanduna web UI, which the MCP tools cannot perform.
Options: Owner approves publication of the 11 saved tasks in the Tanduna web UI / keep contributors on GitHub issues `#13`–`#24` only.   Recommendation: Approve publication; GitHub issues stay live either way.
Evidence: Tanduna task listing reports 11 open, 11 unpublished; `tanduna/quests.json` and GitHub issues `#13`–`#24` match the page.

## 2026-12-08 — Human/qualified domain review and external participant evidence (`ER-B05-05`, `ER-B05-07`, v1.0 gate)
Task/PR: `STATUS.md` / `plan/milestones.json`   Branch: `main`
Blocked on: Real human domain reviewer assessment of released interpretation and an actual external participant completing download, input edit, negative-control diagnosis, reopen, and reproduction. Agent reviews and automated runs never satisfy these gates.
Options: Collect real external reviewer/participant evidence via `docs/V05-REVIEW-KIT.md` and launch contributors / keep these gates explicitly open while advancing implementation milestones.   Recommendation: Keep gates explicitly open and invite launch contributors to submit real reproduction reports.
Evidence: `STATUS.md`, `plan/milestones.json`, `docs/V05-REVIEW-KIT.md`.
