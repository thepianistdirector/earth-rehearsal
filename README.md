# Earth Rehearsal

**An open, falsifiable environmental rehearsal workbench—runnable offline today with pinned USGS Potomac river-flow observations and conservative synthetic catchment, custody, sensitivity, and holdout-calibration controls, and building toward a 12-month multi-domain scientific platform with sandboxed external simulator adapters (SWMM, EPANET, urban cooling, and climate forcing) so hydrologists, environmental data scientists, and engineering teams can audit every kilogram and joule of custody and share hash-verified, offline-reproducible evidence bundles.**

Created and maintained by **Lucas Santana** ([thepianistdirector](https://github.com/thepianistdirector)). [Public source](https://github.com/thepianistdirector/earth-rehearsal) · [Contributor quests (`#13`–`#22`)](https://github.com/thepianistdirector/earth-rehearsal/issues?q=is%3Aissue+is%3Aopen+label%3Aquest) · [12-Month Roadmap](ROADMAP.md) · [Current Progress](PROGRESS.md) · [Tanduna](https://tanduna.com) (native project publication pending).

## Status

- **Public releases verified:** [v0.5.0](https://github.com/thepianistdirector/earth-rehearsal/releases/tag/v0.5.0) (prescribed-flow compartment networks, finite capture and storage custody, sensitivity campaigns with reversal guards, spatial/time resolution controls, and frozen synthetic calibration) passes 47 packaged command outcomes and 83 tests on both Linux and macOS. The historical [v0.1.0](https://github.com/thepianistdirector/earth-rehearsal/releases/tag/v0.1.0) BOX-001 release is preserved.
- **Active development (`0.6.0.dev1` → `v1.0`):** Adds a pinned, real USGS Potomac daily-discharge observed-flow study (`2021–2024`, 1,461 calendar days) under the [v1.0 delivery contract](docs/V1-CONTRACT.md), with 104 isolated unit/integration tests and zero third-party core dependencies.
- **12-Month Direction (`Q1–Q4` targets):** Deliver `v0.7` (temporal coupling & intermittent-servicing custody) → `v0.8` (guided offline workflow without editing Python) → `v0.9` (multi-station observed data & bounded batches) → `v1.0`, then expand into the **External Simulator Adapter SDK** (**SWMM**, **EPANET**), **climate provenance & urban cooling**, and **multi-domain search, confirmation & public case archive**. See [ROADMAP.md](ROADMAP.md) and [STATUS.md](STATUS.md).
- **Evidence boundary:** Bundled v0.5 scenarios are `A0_KNOWN_ANSWER` synthetic controls; the USGS Potomac study is `OBSERVED_DESCRIPTIVE`. No real-world cleanup, disposal, lifecycle, ecological, or health benefit is claimed. Hashes bind retained bytes, not the authenticity of an author who controls all files. Human domain review and native Tanduna publication gates are tracked separately in [STATUS.md](STATUS.md) and [BLOCKERS.md](BLOCKERS.md).

## How to run

Use **Python 3.12+** on Linux or macOS. The core workbench runs completely offline with the Python standard library—no `pip install`, account, or network connection is needed for bundled studies.

### 1. Real observed river-flow study (`0.6.0.dev1`)

```sh
python3 earth.py observations run --out runs/potomac
python3 earth.py observations inspect runs/potomac
python3 earth.py observations reproduce runs/potomac --out runs/potomac-reproduced
```

Open `runs/potomac/report.html` for the pinned 2021–2024 USGS-01646500 daily-discharge record, explicit quality/estimate flags (30 approved estimates reported in a separate sensitivity), raw source bytes, and CSV/JSON exports. [Observed-study guide](docs/OBSERVED-STUDIES.md) · [Executed notebook](notebooks/observed-potomac.ipynb).

### 2. Synthetic catchment network, custody, sensitivity, resolution & calibration

```sh
python3 earth.py catchment run --out runs/catchment
python3 earth.py catchment inspect runs/catchment
python3 earth.py catchment run --source-factor 0.25 --out runs/quarter-source
python3 earth.py catchment run --capture-capacity 0.1 --out runs/small-capture
python3 earth.py catchment negative-control --kind custody --out runs/broken-custody.json
python3 earth.py catchment reproduce runs/catchment --out runs/reproduced
python3 earth.py catchment export runs/catchment --out runs/exported
```

Explore sensitivity campaigns, grid/timestep resolution, frozen holdout calibration, and the original `BOX-001` reservoir benchmark:

```sh
python3 earth.py campaign run --out runs/campaign
python3 earth.py resolution run --out runs/resolution
python3 earth.py calibration freeze --out runs/cohort
python3 earth.py calibration fit runs/cohort --out runs/fit
python3 earth.py calibration confirm runs/cohort --fit runs/fit --out runs/confirmation
python3 earth.py run --out runs/box
```

`inspect` verifies content hashes, independently reconstructs physics and conclusions without calling the trajectory generator, and checks CSV/HTML agreement. Successful negative controls print `EXPECTED_REJECTION`. Detailed schemas and budgets are in [docs/STUDIES.md](docs/STUDIES.md) and [docs/benchmarks/CATCHMENT-001.md](docs/benchmarks/CATCHMENT-001.md).

### 3. Run the verification suite

```sh
python3 -I -m unittest discover -s tests -v
python3 tools/validate_plan.py --self-test
python3 tools/render_plan.py --check
python3 tools/manufacture_calibration.py --check
python3 tools/verify_observed_notebook.py
```

## How to contribute (GitHub PR or Tanduna)

We welcome **environmental data scientists, hydrologists/researchers, and Python developers** who care about rigorous, falsifiable reproducibility:

1. **Pick a quest right now:** Browse the 10 ready-to-claim quests in [`tanduna/quests.json`](tanduna/quests.json) and the live GitHub issues labeled [`quest`](https://github.com/thepianistdirector/earth-rehearsal/issues?q=is%3Aissue+is%3Aopen+label%3Aquest) (including [`good first issue`](https://github.com/thepianistdirector/earth-rehearsal/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22) on `#13`, `#15`, `#16`). Once native project publication on [Tanduna](https://tanduna.com) completes (`BLOCKERS.md`), the same quests will also be claimable there.
2. **External simulator adapters welcome via PR:** Have expertise in **SWMM**, **EPANET**, public hydrology/climate datasets, or urban energy modeling? Adapter PRs are explicitly in scope when they preserve typed domain boundaries, SI units, provenance, conservation/custody ledgers, and clean isolation so the core workbench remains stdlib-only.
3. **Open a focused PR:** Write a failing test or falsifier first, keep changes bounded, run the verification commands above, and follow [CONTRIBUTING.md](CONTRIBUTING.md) and [AGENTS.md](AGENTS.md).

## Documentation & Governance

- [12-Month Roadmap & 28-Wave Programme](ROADMAP.md) · [Progress](PROGRESS.md) · [Blockers](BLOCKERS.md) · [Detailed Status](STATUS.md)
- [Architecture](ARCHITECTURE.md) · [v1.0 Delivery Contract](docs/V1-CONTRACT.md) · [Limitations](docs/LIMITATIONS.md) · [v0.5 Human Review Kit](docs/V05-REVIEW-KIT.md)
- [Contributing Guide](CONTRIBUTING.md) · [Agent & Contributor Rules](AGENTS.md) · [Canonical Task Ledger](plan/tasks.json)

## License

Original source, manufactured fixtures, and project-generated artifacts are **AGPL-3.0-only**; see [LICENSE](LICENSE), [NOTICE](NOTICE), and [SOURCES.md](SOURCES.md). External references retain their own terms. The admitted USGS observation snapshot is US Government work in the public domain, with original attribution and terms retained. No third-party solver, font, model weights, or production library is bundled in the core workbench.
