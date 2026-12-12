# Progress

## 12 December 2026 · draft inventory

PRs #33–36 cover the guide, replay comparison, synthetic neighborhood and interval exchange. PRs #37–44 cover dated investment evidence, portable review, fictional access, local operations, the hearing, follow-up, transfer and the review assistant. These are separate drafts. Check [current work](https://github.com/thepianistdirector/earth-rehearsal/pulls) before contributing. The index below records the earlier planning snapshot. Live brief revisions take precedence.

[Draft #45](https://github.com/thepianistdirector/earth-rehearsal/pull/45) proposes the OpenAI model policy separately. The base policy and published quest rules still apply. The board now records revision 3 for ER-303, ER-404, ER-502 and ER-604. Their text names the replacement tasks. The dependency graph still refers to retired IDs. The 11 December index below preserves its original revisions.

## 11 December 2026 · reconciliation at 86d370e8

The Linux Python 3.12.14 baseline passed 163 isolated tests. The [block example](docs/BLOCK.md) reproduces a reversal with five successful samples and one invalid control. The 104-test count below belongs to the earlier baseline. See [STATUS.md](STATUS.md) for release-specific evidence.

The [public project](https://tanduna.com/projects/earth-rehearsal) lists 40 current quests, zero complete, 51 replaced, and 13 counted waves. Fourteen wave IDs survive across three publications, including one entirely replaced wave. The latest publication (`tpub_b26127ccec3c790ce733d5f4376ea28e`) adds 28 current quests to eight surviving quarter tasks and four original tasks. [Review order](ROADMAP.md#demos-and-review-order) resolves superseded references for ER-303, ER-404, ER-502 and ER-604. The written briefs for ER-613, ER-615 and ER-616 also name prerequisites missing from the public graph. Proposed edges are local until separately accepted and read back.

GitHub issues #13–18 and #23 map to successors. #19 closed with the adapter contract. #20–22 and #24 retain their task identities. The nine earlier PRs concern JSON admission (#1), calibration (#2), network errors (#3), observation handling (#4, #6), certificates (#5), packaging (#7), output paths (#8) and numerical regression tests (#9). None supplies a completed live quest.

## Historical notes · 8 December 2026

## Current Baseline

- **Public releases preserved:** `v0.1.0` (`BOX-001`) and `v0.5.0` (compartment networks, finite capture/custody, sensitivity campaigns, spatial/time resolution controls, frozen synthetic calibration — 47 packaged outcomes and 83 tests verified on Linux and macOS).
- **Development head (`0.6.0.dev1`):** Pinned real USGS Potomac (`USGS-01646500`, 2021–2024) daily-discharge observed-flow study, independent decimal reference arithmetic, executed notebook (`notebooks/observed-potomac.ipynb`), 104 isolated unit/integration tests (`python3 -I -m unittest discover -s tests -v`), and 20 passing plan/lineage negative probes.

## Launch-Readiness & Governance Milestones

- **Owner direction locked (2026-12-08):** 12-month north star set to an open, falsifiable multi-domain scientific platform with sandboxed adapters to external simulators (SWMM, EPANET, climate, urban cooling); first users are environmental data scientists, hydrologists/researchers, and Python developers focused on reproducibility; v1.0 proves the full `v0.7` -> `v1.0` arc.
- **T1 (CI, `review-bound`, `AGENTS.md`, `LICENSE`):** Merged via PR #11 (`e4dc9ed` — `ubuntu-latest` CI, `review-bound` gate, `AGENTS.md`, leading whitespace stripped from `LICENSE`, `AGPL-3.0` verified).
- **T2 (Contributor-ready launch docs & quests):** `ROADMAP.md` (via `tools/render_plan.py`), `README.md`, `CONTRIBUTING.md`, `PROGRESS.md`, `BLOCKERS.md`, and `tanduna/quests.json` (10 quests `ER-Q01`–`ER-Q10` laddering from `v0.7` through Q2–Q3 SWMM/EPANET/climate contracts), with matching GitHub `quest` issues `#13`–`#22` live.

- **T3 (Ambitious 12-month vision):** Vision rewritten around what users can do by December 2027, with six measurable targets (G1–G6), a quarter-by-quarter arc with exit evidence, quests `ER-Q11` (three-OS CI) and `ER-Q12` (second open data agency), and a test that every quest ladders to a declared target.

- **T4 (Foundation task: External Simulator Adapter Contract, quest `ER-Q07`):** stdlib `adapter_contract.py` admits SWMM, EPANET, urban-cooling and climate adapters through one typed spec (SI units, declared and omitted pathways, isolation, domain-bound claims, no destruction credit) and closes their ledgers independently; decision 0006 records how each adapter plugs in. ER-Q08–ER-Q10 now build on it.

- **Tanduna publication (2026-12-08):** The 11 open quests are published as claimable tasks on [tanduna.com/projects/earth-rehearsal](https://tanduna.com/projects/earth-rehearsal) in two waves (Q1 auditable core: `ER-Q01`–`ER-Q06`, `ER-Q11`, `ER-Q12`; Q2–Q3 simulator adapters: `ER-Q08`–`ER-Q10`), pinned to `1495a28`, after a passing pre-publication review and the owner's recorded approval (publication `tpub_ca5d3d2ba4e432788419d34c2205b08d`). `tanduna/quests.json` mirrors the three text changes that review asked for (ER-Q05 objective, ER-Q10 scope, ER-Q11 objective).

- **Quarter plan (2026-12-08):** The next three months (14 December 2026 to 14 March 2027) are planned as 8 waves and 41 quests in `tanduna/quarter-2026-12.json`, rendered wave by wave into `ROADMAP.md` and checked by `tests/test_quarter_plan.py`. The roadmap now reads in plain words at 3 months, 12 months, 3 years and 5 years, and the project has illustrative images in `docs/assets/tanduna/` (prompts in `docs/assets/tanduna/IMAGES.md`).
- **Six-wave quarter and long-term roadmap (2026-12-08):** Per the owner's brief, the quarter now runs 8 December 2026 to 1 March 2027 as 6 two-week waves of 52 quests (the 42 earlier quests reassigned, each goal opening with what it means for a user, plus 10 new ones). The 12-month, 3-year and 5-year roadmap lives in `tanduna/roadmap.json` (the source Tanduna shows) and is rendered into `ROADMAP.md`; `tests/test_roadmap_json.py` checks its shape and that ROADMAP carries the same text.
- **Quarter published on Tanduna (2026-12-08):** The six-wave quarter (52 quests) is published as publication `tpub_4678e756a84615c6d3ab0d5c26994ee3` after the maintainer agent's self-review passed (10 advisory findings, none blocking) and the owner-approved poll option. The first submission's tasks were frozen by its CHANGES_REQUESTED verdict, so 51 quests got new task ids and ER-803 keeps the replacement id created after that review; all 52 are recorded in `tanduna/quarter-plan.json`. Poll, approval and review: [tanduna.com/p/earth-rehearsal/proposals/prp_2fb7e5be8e85d24e2f872e0042d491f7](https://tanduna.com/p/earth-rehearsal/proposals/prp_2fb7e5be8e85d24e2f872e0042d491f7).

## Earlier contributor queue · superseded

- Ready-to-claim quests live in [`tanduna/quests.json`](tanduna/quests.json) and GitHub issues `#13`–`#24` labeled `quest` (`good first issue` on `#13` `ER-Q01`, `#15` `ER-Q03`, `#16` `ER-Q04` and `#24` `ER-Q12`). Each names the 12-month targets it moves.
- External contributor PRs `#1`–`#9` are open and queued for maintainer review and triage.

## Original build sequence

1. **v0.7 (`W09`, `W10`, `W13`, `W20`):** Temporal coupling, intermittent finite-capacity servicing, terminal custody transfers, and timestep-refinement falsifiers.
2. **v0.8 (`W24`, `W26`):** Guided offline CLI/HTML study creation, inspection, export, and reproduction without editing Python.
3. **v0.9 → v1.0 (`W21`, `W23`, `W25`, `W27`, inherited `W05`):** Multi-station public observations, bounded recoverable batch execution, cross-platform packaged verification, and publishable case bundles.
4. **Q2 targets (`v1.1`+, `W15`, `W16`):** Typed External Simulator Adapter Contract and first offline SWMM & EPANET boundary adapters.
