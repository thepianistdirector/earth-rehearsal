# Earth Rehearsal — Agent & Contributor Instructions

Earth Rehearsal (`github.com/thepianistdirector/earth-rehearsal`) is an open-source (AGPL-3.0) environmental rehearsal workbench and multi-domain scientific simulation platform.

## 12-Month Vision & Owner Direction

Recorded owner decisions (`owner: 2026-12-08-earth-rehearsal-earth-rehearsal-north-star-7dfc25, 2026-12-08-earth-rehearsal-earth-rehearsal-first-users-93ea50, 2026-12-08-earth-rehearsal-earth-rehearsal-v1-proof-0bd9e4, 2026-12-08-earth-rehearsal-earth-rehearsal-out-of-scope-cea844, 2026-12-08-earth-rehearsal-earth-rehearsal-ambition-direc-6bc64e`):

- **Purpose:** Let anyone rehearse a water or heat decision in the open before it is funded or built: every kilogram and joule accounted for across tools, every data gap disclosed, every ranking tested against the conditions that could flip it, and the whole study reproducible offline by any skeptic.
- **12-month north star (December 2027):** The open, falsifiable multi-domain platform for rehearsing environmental interventions, with sandboxed adapters to SWMM, EPANET, urban cooling and climate forcing. Measurable targets G1–G6 live in `ROADMAP.md` (generated from `tools/render_plan.py`): ≥50 pinned public records from ≥3 agencies; 4 adapters each reproducing at least one named in-domain reference example (refusals reported separately); no-code guided study in a median ≤60 minutes for real first-time users; ≥3 public rehearsal cases of real decisions reviewed by ≥2 qualified independent reviewers; ≥100 outside reproductions on Linux, macOS and Windows; ≥25 external contributors. Targets are aggressive on purpose; a miss is reported with its denominator, never redefined.
- **First users & contributors:** Environmental data scientists, hydrologists/researchers, and Python developers interested in rigorous reproducibility.
- **v1.0 proof bar:** Deliver the full `v0.7` -> `v1.0` arc: real USGS observed-flow study, controlled temporal-coupling and finite-capacity custody experiment with independent falsifiers, and a guided offline workflow usable without editing Python.
- **Out of scope:** Only physical hardware control / field intervention and unverified real-world efficacy, disposal, ecological, or health claims are permanently out of scope. External simulator adapters (SWMM, EPANET, climate, urban cooling) are welcome via PRs when they preserve explicit domain boundaries, units/support contracts, conservation/custody ledgers, provenance, and real isolation checks.

## Repository Map

- `earth.py` — CLI entry point (`run`, `catchment`, `campaign`, `resolution`, `calibration`, `observations`).
- `src/earth_rehearsal/` — Standard-library-only Python 3.12+ core (analytic/numerical solvers, evaluators, custody ledgers, observed-data ingestion/reference arithmetic, offline HTML/CSV/JSON reports, archive/export/reproduce).
- `scenarios/` — Pinned synthetic fixtures and lawful public observation snapshots (USGS Potomac 2021–2024).
- `plan/` — Canonical task ledger (`plan/tasks.json`), milestones (`plan/milestones.json`), and immutable historical lineage (`plan/lineage/architecture-foundation-2026-09-07/`).
- `tools/` — Plan renderer (`render_plan.py`), plan/lineage validator (`validate_plan.py`), calibration fixture check (`manufacture_calibration.py`), notebook verifier (`verify_observed_notebook.py`), release packager/verifier (`package_release.py`, `verify_package.py`).
- `tests/` — Standard-library `unittest` suite including physics controls, conservation/custody falsifiers, interruption/process-death recovery, and forgery rejection.
- `docs/` — Contracts (`V1-CONTRACT.md`, `OBSERVED-STUDIES.md`, `STUDIES.md`, `LIMITATIONS.md`), benchmarks, decisions, and verification records.

## Verification Commands

Use Python 3.12+ with isolated mode (`-I`) and no third-party dependencies for core checks:

```sh
python3 -I -m unittest discover -s tests -v
python3 tools/validate_plan.py --self-test
python3 tools/render_plan.py --check
python3 tools/manufacture_calibration.py --check
python3 tools/verify_observed_notebook.py
```

## Non-Negotiable Invariants

1. **Immutable lineage & canonical plan:** Never modify `plan/lineage/architecture-foundation-2026-09-07/`. `plan/tasks.json` is the canonical task ledger; after any change to `plan/tasks.json` or `tools/render_plan.py`, run `python3 tools/render_plan.py` and verify `python3 tools/validate_plan.py --self-test` and `python3 tools/render_plan.py --check`.
2. **Scientific honesty & falsifiers:** Never relax numerical tolerances to make a failing check pass, fabricate observations or parameters, hide invalid/failed attempts from denominators, or infer real-world cleanup/health/disposal efficacy from synthetic or discharge-only evidence.
3. **Zero secret or local-path leakage:** Never commit credentials, tokens, or local home-directory paths; `tools/package_release.py` rejects any packaged file containing them.
4. **Core dependency discipline:** Keep the core workbench runnable offline with the Python 3.12+ standard library. Optional external simulator adapters (SWMM, EPANET, climate, urban cooling) must stay cleanly isolated behind explicit contracts so the core CLI and test suite never require external binaries or pip installs.
5. **License:** All original contributions are **AGPL-3.0-only** (`LICENSE`). Preserve external data attributions and terms (`NOTICE`, `SOURCES.md`).

## PR & Review Workflow

- One bounded task per branch, worktree, and PR; write a failing acceptance test first and keep it in the branch.
- For current OpenAI work use exactly `gpt-6.3-astra` at high effort or higher. Preserve the executed model on historical records. The owner must check private execution evidence for the exact role, model and revision. Withhold approval if that evidence is unavailable.
- Before commissioning any audit, run `node .github/review-preflight.cjs PR_NUMBER AUTHOR@EFFORT REVIEWER_1@EFFORT REVIEWER_2@EFFORT PRIVATE_RECEIPT_PATH` from a trusted checkout against the open PR. Use a new private file outside the repository. Stop on failure, missing execution evidence or any revision change. Keep the receipt with the private records. This command never dispatches a review.
- Agent-authored PRs must include `Built-by: <executed-model-id>` and `Built-by-effort: high` or `Built-by-effort: xhigh` as executed. Integration requires green CI and [owner-authenticated review evidence](.github/REVIEW.md) on the actual head and merge base from both other model families. The owner checks retained records for all roles. A summary or correction alone cannot grant approval. Only the nine pinned historical candidates may use the documented owner receipt path. Run `node --test .github/review-models.test.cjs` for the offline fixtures.
- External contributor PRs (including Tanduna quests and simulator adapters) must pass CI, include real tests/falsifiers, and preserve all invariants above.
- Every quest in `tanduna/quests.json` names the targets it ladders to (`ladders_to`); `tests/test_quests.py` fails if a quest points at an undeclared target or a target has no quest.
- CI runs on GitHub-hosted `ubuntu-latest` runners (public repository); do not route it to self-hosted runners.
