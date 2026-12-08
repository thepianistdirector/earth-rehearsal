# Contributing to Earth Rehearsal

Welcome! Earth Rehearsal is an open-source (**AGPL-3.0-only**) environmental rehearsal workbench and multi-domain scientific simulation platform. Read [README.md](README.md), [ROADMAP.md](ROADMAP.md), [AGENTS.md](AGENTS.md), [PROGRESS.md](PROGRESS.md), and [ARCHITECTURE.md](ARCHITECTURE.md) before starting.

## Where to start

- **Quest catalog & GitHub issues:** Pick a well-scoped quest from [`tanduna/quests.json`](tanduna/quests.json) and the matching GitHub issues labeled `quest` (`#13`–`#24`, with `good first issue` on `#13`, `#15`, `#16` and `#24`); each quest lists the 12-month targets (G1–G6 in `ROADMAP.md`) it moves. The [Tanduna project `earth-rehearsal`](https://tanduna.com/projects/earth-rehearsal) shows the same roadmap and quest list; its 11 quest tasks become claimable there once their publication is approved (`BLOCKERS.md`).
- **External simulator adapters:** PRs introducing or advancing adapters for **SWMM**, **EPANET**, climate/meteorology provenance, or urban cooling are welcome! Adapters must declare explicit domain boundaries, SI units, spatial/temporal support, conservation/custody hooks, and verified isolation so the core workbench remains pure Python 3.12+ standard library and runnable offline.

## Workflow & verification

1. Fork or branch from `main`, keeping one bounded outcome per pull request.
2. Write a failing acceptance test or falsifier first and keep it in the PR.
3. Run the exact CI verification suite using Python 3.12+ in isolated mode:

```sh
python3 -I -m unittest discover -s tests -v
python3 tools/validate_plan.py --self-test
python3 tools/render_plan.py --check
python3 tools/manufacture_calibration.py --check
python3 tools/verify_observed_notebook.py
```

4. Try an end-to-end local study if your change touches runtime workflows:

```sh
python3 earth.py observations run --out runs/contribution-obs
python3 earth.py observations inspect runs/contribution-obs
python3 earth.py catchment run --out runs/contribution-catchment
python3 earth.py catchment inspect runs/contribution-catchment
```

## Scientific & repository invariants

- **Real assertions and falsifiers:** Numerical and evaluator tests must falsify representative defects, including conservation-preserving wrong physics and custody omissions. Never relax tolerances to make a failing check pass, hide invalid/failed attempts from denominators, or edit a frozen study in place.
- **Canonical plan & immutable lineage:** `plan/tasks.json` is the canonical 221-row task ledger; after changes to `plan/tasks.json` or `tools/render_plan.py`, run `python3 tools/render_plan.py` and verify `--check` and `validate_plan.py --self-test`. Never alter files under `plan/lineage/`.
- **Core dependency discipline:** Keep `src/earth_rehearsal/` core runnable with the Python 3.12+ standard library. Optional external simulator adapters stay cleanly isolated behind explicit contracts. Any new production dependency requires exact source/version/license, transitive, security, network/resource, and replacement review plus maintainer approval before installation.
- **No secrets or local paths:** Never commit credentials, tokens, or local user home paths; `tools/package_release.py` rejects any packaged file containing them.
- **Scope boundaries:** Physical hardware control, field intervention, and unverified real-world cleanup, disposal, ecological, or health efficacy claims remain permanently out of scope. Qualified human review is required before promoting any real environmental interpretation.
- **License & provenance:** Original contributions must be compatible with [AGPL-3.0-only](LICENSE). Preserve external dataset attributions and terms ([NOTICE](NOTICE), [SOURCES.md](SOURCES.md)); public data are not automatically licensed for redistribution.

## Coordination

Use [GitHub](https://github.com/thepianistdirector/earth-rehearsal) for pull requests and issue tracking; the publication status of the 11 open quest tasks on [Tanduna](https://tanduna.com/projects/earth-rehearsal) is tracked in [BLOCKERS.md](BLOCKERS.md).
