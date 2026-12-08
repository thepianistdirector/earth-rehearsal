# Earth Rehearsal — Agent & Contributor Instructions

Earth Rehearsal (`github.com/thepianistdirector/earth-rehearsal`) is an open-source (AGPL-3.0) environmental rehearsal workbench and multi-domain scientific simulation platform.

## 12-Month Vision & Owner Direction

Recorded owner decisions (`owner: 2026-12-08-earth-rehearsal-earth-rehearsal-north-star-7dfc25, 2026-12-08-earth-rehearsal-earth-rehearsal-first-users-93ea50, 2026-12-08-earth-rehearsal-earth-rehearsal-v1-proof-0bd9e4, 2026-12-08-earth-rehearsal-earth-rehearsal-out-of-scope-cea844, 2026-12-08-earth-rehearsal-earth-rehearsal-ambition-direc-6bc64e`):

- **Purpose & 12-month north star:** Become the open, falsifiable multi-domain scientific platform for rehearsing real-world environmental interventions—combining pinned public observations, conservative synthetic controls, and sandboxed adapters to external simulators (SWMM urban drainage, EPANET pressurized water, urban cooling, and climate forcing) so hydrologists, environmental data scientists, and city engineering teams can audit every kilogram and joule of custody and publish offline-reproducible evidence bundles that any skeptic can re-run and challenge locally.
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
- Agent-authored PRs include `Built-by: <executed-model-id>` in the PR body and require cross-family `<!-- review-bound v1 -->` approval comments verified against `.github/review-models.json` plus green GitHub Actions CI before merge.
- External contributor PRs (including Tanduna quests and simulator adapters) must pass CI, include real tests/falsifiers, and preserve all invariants above.
