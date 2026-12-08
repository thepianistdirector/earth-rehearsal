# Blockers

Items listed here require owner action or external human/platform gates that automated checks cannot satisfy.

## 2026-12-08 — Tanduna native project & quest publication
Task/PR: [Tracking issue #10](https://github.com/thepianistdirector/earth-rehearsal/issues/10)   Branch: `main`
Blocked on: Native Tanduna publication (`tanduna.*` MCP tooling) is pending platform readiness; the public project URL is not yet live.
Options: Keep quests published in-repo (`tanduna/quests.json`) and as GitHub `quest` issues (`#13`–`#24`) until native publication is enabled / publish manually via the Tanduna web UI.   Recommendation: Keep `tanduna/quests.json` and GitHub issues `#13`–`#24` live now, then publish natively as soon as Tanduna MCP access is ready.
Evidence: `tanduna/quests.json` and GitHub issues `#13`–`#24` live; native readback remains pending per `STATUS.md`.

## 2026-12-08 — Human/qualified domain review and external participant evidence (`ER-B05-05`, `ER-B05-07`, v1.0 gate)
Task/PR: `STATUS.md` / `plan/milestones.json`   Branch: `main`
Blocked on: Real human domain reviewer assessment of released interpretation and an actual external participant completing download, input edit, negative-control diagnosis, reopen, and reproduction. Agent reviews and automated runs never satisfy these gates.
Options: Collect real external reviewer/participant evidence via `docs/V05-REVIEW-KIT.md` and launch contributors / keep these gates explicitly open while advancing implementation milestones.   Recommendation: Keep gates explicitly open and invite launch contributors to submit real reproduction reports.
Evidence: `STATUS.md`, `plan/milestones.json`, `docs/V05-REVIEW-KIT.md`.
