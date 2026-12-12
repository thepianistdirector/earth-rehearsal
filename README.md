# Earth Rehearsal

**What should we fund next?** We want anyone to reconstruct a public investment using only the evidence available at the time, check the outcome later and challenge the next decision. Start with one question that you can already test offline.

**Which keeps more pollutant from leaving a fictional neighborhood during a storm?** Reduce the load upstream or intercept it near the outlet. A resident can see why the answer changes. A researcher can check every transfer and rerun the same experiment offline.

[Try the study](#rehearse-one-block) · [Trace the numbers](docs/BLOCK.md) · [Demo roadmap](ROADMAP.md) · [Project on Tanduna](https://tanduna.com/projects/earth-rehearsal)

**First contribution** — reproduce the comparison below. Try 0.58 and check whether every time step gives the same ordering. Include your revision, Python version, OS, disagreement and command in a [reproduction report or focused test](CONTRIBUTING.md).

## Rehearse one block

From the source root with Python 3.12+ and fresh output names, run these commands offline. No installation, account or data download is needed after checkout. This campaign requires POSIX file locking (`fcntl`). Use Linux or macOS. Native Windows cannot run this walkthrough yet. CI runs on Linux.

```sh
python3 earth.py campaign run --out runs/block
python3 earth.py campaign inspect runs/block
python3 earth.py campaign reproduce runs/block --out runs/replay
python3 earth.py campaign inspect runs/replay
```

Open **runs/block/report.html** locally. Read the six attempts first. Five succeeded. One deliberately invalid factor (1.1) remains in the denominator. Compare the following rows in **summary.csv**. Each number is mass that crossed the outer boundary in 5,400 seconds, rounded to six decimals.

| Case | Source remaining | No change (kg) | Reduce upstream (kg) | Capture near outlet (kg) |
| --- | ---: | ---: | ---: | ---: |
| default | 50% | 0.433710 | 0.216855 | 0.251584 |
| prevention_weak | 90% | 0.433710 | 0.390339 | 0.251584 |

**Less escapes with source reduction at 50% and with capture at 90%.** Capacity stays at 0.4 kg. This brackets a reversal. The sampled cases give no probability or exact tipping point.

```sh
python3 earth.py catchment run --source-factor 0.58 --out runs/near
python3 earth.py catchment inspect runs/near
```

Open **runs/near/result.json** and find the comparison between SOURCE_REDUCTION and OUTLET_CAPTURE. At 58% the methods disagree. Keep the result unresolved even if the printed numbers look decisive. Repeat with 0.55 and 0.60 in fresh folders. Keep the original evidence and matching code together.

### Challenge a conclusion

At 0.4 kg capacity, change only the remaining fraction from 0.55 to 0.60. Compare escaped kg under each option, then check 0.58. If a draft names a winner at 0.58 from the finest grid alone, preserve that row and link a correction to “unresolved” with the grid and reference differences.

Ask a second operator to replay both versions offline from the same source revision. Keep their input hashes, results and any disagreement. Separately check how resampling shifts the time when half the load has passed, even when mass is conserved. A local rerun cannot establish independent reproduction.

## From a storm to an investment hearing

The [investment plan](docs/INVESTMENTS.md) starts with Uruguay’s [Casupá dossier](https://www.ambiente.gub.uy/oan/proyectos/presa-del-arroyo-casupa/) and the existing Paso Severino reservoir. An announced budget, a financing agreement and a paid invoice answer different questions. A first contribution can be as small as a dated source that resolves one missing entry. Keep the disputed row and explain why it changed.

The six [proposed two-week trials](ROADMAP.md#demos-and-review-order) accompany the existing scientific quests. Tools under review are separate from the commands above.

## What the experiment can tell you

This is a **synthetic research exercise** with prescribed flows. It tracks stored mass and unknown destinations separately. It cannot predict local flooding, disposal, health effects or heat exposure. Never use it for infrastructure or emergency decisions. The separate [Potomac record](docs/OBSERVED-STUDIES.md) describes river discharge only. It does not validate the interventions.

- [Study formats and controls](docs/STUDIES.md) · [Limits](docs/LIMITATIONS.md) · [Architecture](ARCHITECTURE.md)
- [Development evidence](PROGRESS.md) · [Published v0.5.0](https://github.com/thepianistdirector/earth-rehearsal/releases/tag/v0.5.0) · [Open gates](BLOCKERS.md) · [v1 contract](docs/V1-CONTRACT.md)
- [Contributor guide](CONTRIBUTING.md) · [Agent rules](AGENTS.md) · [Research ledger](plan/tasks.json) · [Check current claims](https://tanduna.com/projects/earth-rehearsal/quests)

Created and maintained by [Lucas Santana](https://github.com/thepianistdirector). Original code and synthetic fixtures are [AGPL-3.0-only](LICENSE). See [NOTICE](NOTICE) and [source terms](SOURCES.md) for external materials.
