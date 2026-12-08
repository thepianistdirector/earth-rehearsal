# Earth Rehearsal roadmap

Generated from `plan/tasks.json`; edit the canonical ledger, then run `python3 tools/render_plan.py`. Historical acceptance is preserved in [lineage](plan/lineage/architecture-foundation-2026-09-07/manifest.json). A mapped BOX-001 portion does not complete a broader original contract.

## 12-Month Vision: An Open, Falsifiable Rehearsal Engine for Environmental Decisions

Environmental intervention studies span separate tools—catchment transport models, urban drainage solvers (SWMM), pressurized water models (EPANET), urban energy models, and climate datasets. Without shared accounting and reproducible evidence bundles, it is difficult for an independent reviewer to test whether captured waste retains terminal custody, whether missing observations were silently filled, or whether intervention rankings reverse under grid refinement or storm-regime changes.

Over the next 12 months, **Earth Rehearsal** aims to become the open, AGPL-3.0 multi-domain scientific platform where hydrologists, environmental data scientists, and engineering teams can test those questions directly: ingesting pinned public observations, pairing conservative synthetic controls with sandboxed adapters to external simulators (**SWMM** urban drainage, **EPANET** pressurized water, **urban cooling**, and **climate forcing**), auditing mass and energy custody across domain boundaries, and publishing hash-verified, offline-reproducible evidence bundles that any skeptic can re-run and challenge locally—with zero proprietary licenses or cloud lock-in. Hashes bind retained bytes and do not prove author authenticity.

- **First users & contributors:** Environmental data scientists, hydrologists/researchers, and Python developers focused on rigorous reproducibility.
- **What must be true to hit this:** Conservation, custody, and falsifier invariants stay non-negotiable across every new domain; external simulator adapters execute behind verified isolation contracts (never ad-hoc shell wrappers) while the core workbench stays pure Python 3.12+ stdlib; and external contributors pick up Tanduna/GitHub quests to contribute real basin benchmarks, adapters, and qualified domain reviews.
- **Permanently out of scope:** Physical hardware control, field deployment/intervention execution, and unverified real-world cleanup, disposal, ecological, or health efficacy claims. External simulator adapters are explicitly **in scope** via PRs when they satisfy typed domain, provenance, custody, and isolation gates.

## 12-Month Target Delivery Arc (Q1–Q4 — Planning Targets, Not Promised Dates)

| Target Quarter | Versions | Target Milestone | Observable Outcomes (What a User Can Do) |
| --- | --- | --- | --- |
| **Quarter 1** (Dec 2026 – Mar 2027) | `v0.6` → `v1.0` | **Auditable Rehearsal Core** (`W07`, `W09`, `W10`, `W13`, `W20`, `W21`, `W23`–`W27`, inherited `W05`) | Run the pinned real USGS Potomac observed-flow study (`v0.6`), rehearse temporal coupling & intermittent finite-capacity servicing/custody with independent falsifiers (`v0.7`), create/inspect/export/reproduce studies through a guided offline CLI/HTML workflow without editing Python (`v0.8`), run bounded recoverable multi-station batches (`v0.9`), and ship `v1.0` with publishable artifacts and verified external reproduction. |
| **Quarter 2** (Apr – Jun 2027) | `v1.1` → `v1.3` | **External Simulator Adapter SDK: SWMM & EPANET** (`W15`, `W16`) | Plug external simulators into Earth Rehearsal through a typed, sandboxed Adapter Contract (units, spatial/temporal support, conservation/custody ledger, adversarial isolation tests); run paired dry/storm urban drainage cases via a **SWMM adapter** (`W15`) and pressurized distribution cases via an **EPANET adapter** (`W16`) over 5+ pinned public multi-basin benchmarks without losing mass or conflating hydraulic claims. |
| **Quarter 3** (Jul – Sep 2027) | `v1.4` → `v1.6` | **Climate Provenance, Urban Cooling & Coupled Lifecycle Custody** (`W17`, `W18`, `W19`, multi-domain `W20` follow-on) | Ingest versioned public climate/meteorology records with zero hidden interpolation (`W19`), couple urban cooling energy-boundary models (`W18`) and ecological restoration domain cards (`W17`) with catchment transport, and inspect multidimensional coupled lifecycle & terminal waste-custody tradeoffs that expose energy burdens and ranking reversals instead of collapsing tradeoffs into a single misleading score. |
| **Quarter 4** (Oct – Dec 2027) | `v1.7` → `v2.0` | **Multi-Domain Search, Confirmation & Public Case Archive** (`W22` and multi-domain `W21`/`W23`–`W27` follow-on) | Register falsifiable multi-domain hypotheses across coupled adapters, run budget-matched search and sensitivity sweeps (`W22`), challenge intervention rankings against locked holdout confirmations, and publish peer-reviewable, correctable, offline-verifiable watershed & urban rehearsal bundles that independent contributors can download, attack with falsifiers, and reproduce locally. |

See [`tanduna/quests.json`](tanduna/quests.json) and GitHub issues labeled `quest` (`#13`–`#22`) for small, well-scoped contributor tasks that ladder directly into Q1–Q4 above, and [`docs/V1-CONTRACT.md`](docs/V1-CONTRACT.md) for the frozen v1.0 evidence contract.

## Canonical 28-Wave Research Programme

Reproduce and challenge the fictional BOX-001 water, pollutant and custody calculation; no cleanup efficacy claim.

The 0.1 route is W01 → W02 → W03 → W04 → W05. It depends only on the accepted foundation, not on unfinished catchment or lifecycle contracts. Later 0.x and long-term waves are proposed research outcomes, not promised dates or allocated reviewer/compute capacity. The original nine waves remain intact in lineage.

Cut maps, adapters, scenario breadth and optimization before independent numerics, conservation, custody or reproduction. Stop ranking on failed conservation, unsupported fate parameters, unresolved rights, or refinement reversal. Qualified review is required before real environmental interpretation.

| Order | Wave | Horizon | Rows | Outcome |
| --- | --- | --- | ---: | --- |
| 0 | L0 | historical | 3 | Preserve the original accepted outcome contract: Architecture and research-programme foundation |
| 1 | W01 | 0.1 | 8 | BOX-001 is an executable accounting contract |
| 2 | W02 | 0.1 | 8 | Analytic and numerical paths expose real trajectories |
| 3 | W03 | 0.1 | 8 | Captured material retains a destination |
| 4 | W04 | 0.1 | 8 | Invalid claims and failed runs stay visible |
| 5 | W05 | 0.1 | 8 | External users reproduce and inspect the study |
| 6 | W06 | 0.x | 8 | Catchment scenarios have explicit boundaries |
| 7 | W07 | 0.x | 8 | Environmental sources have usable rights |
| 8 | W08 | 0.x | 9 | Flow and transport kernels meet references |
| 9 | W09 | 0.x | 8 | Intervention policies conserve material |
| 10 | W10 | 0.x | 8 | Waste custody survives the whole lifecycle |
| 11 | W11 | 0.x | 10 | Dry and storm comparisons use paired conditions |
| 12 | W12 | 0.x | 8 | Uncertainty reveals ranking reversals |
| 13 | W13 | 0.x | 8 | Resolution and remapping are evidence-backed |
| 14 | W14 | 0.x | 8 | Calibration does not consume confirmation |
| 15 | W15 | long-term | 8 | Drainage adapters preserve their own physics |
| 16 | W16 | long-term | 7 | Pressurized water models retain distinct claims |
| 17 | W17 | long-term | 8 | Restoration response has a declared domain |
| 18 | W18 | long-term | 7 | Urban cooling respects energy boundaries |
| 19 | W19 | long-term | 8 | Climate inputs retain their provenance |
| 20 | W20 | long-term | 7 | Lifecycle tradeoffs remain multidimensional |
| 21 | W21 | long-term | 8 | Hypotheses declare evidence and falsifiers |
| 22 | W22 | long-term | 8 | Search methods share constraints and budgets |
| 23 | W23 | long-term | 8 | Confirmation challenges intervention rankings |
| 24 | W24 | long-term | 8 | Study views communicate uncertainty accessibly |
| 25 | W25 | long-term | 8 | Batch execution is bounded and recoverable |
| 26 | W26 | long-term | 10 | Independent contributors reproduce new cases |
| 27 | W27 | long-term | 8 | Research publication remains correctable |

## L0 — Architecture and research-programme foundation

Outcome: Preserve the original accepted outcome contract: Architecture and research-programme foundation.

Entry dependencies: none. Original umbrella prerequisites remain separately binding in the task graph.

Assigned tasks: ER-F01, ER-F02, ER-F03.

Exit evidence: Define domain-specific solver and applicability boundaries; units and spatial/temporal/scale coupling; mass, energy, capture, disposal and lifecycle ledgers; uncertainty, identifiability, calibration and validation; versioned study/run/result contracts; negative outcomes; evaluator authority; scheduler recovery; plugin isolation; and evidence-based local-to-distributed scale triggers. Prepend Wave 0 without replacing Waves 1–8; connect the first analytic case to the original 24 tasks; state scientific gates, external reviewer/data/resource dependencies, scope cuts, stop conditions and evidence-driven replanning triggers. Specify BOX-001 with sufficient equations, synthetic values, intervention arms, invalid cases, artifacts and gates to begin ER-001 without inventing science; add a standard-library validator for unique IDs, status/wave constraints, dependencies, acyclicity, Wave 0 ordering, roadmap/task navigation and local Markdown links.

Release horizon: historical.

## W01 — BOX-001 is an executable accounting contract

Outcome: BOX-001 is an executable accounting contract.

Entry dependencies: ER-F03. Original umbrella prerequisites remain separately binding in the task graph.

Assigned tasks: ER-B01-01, ER-B01-02, ER-B01-03, ER-B01-04, ER-B01-05, ER-B01-06, ER-B01-07, ER-B01-08.

Exit evidence: Study and report label A0_KNOWN_ANSWER and exclude settling, reaction, fragmentation and environmental efficacy. All assigned outcomes have their own acceptance evidence; planning rows are not completion.

Release horizon: 0.1.

## W02 — Analytic and numerical paths expose real trajectories

Outcome: Analytic and numerical paths expose real trajectories.

Entry dependencies: ER-B01-01, ER-B01-02, ER-B01-03, ER-B01-04, ER-B01-05, ER-B01-06, ER-B01-07, ER-B01-08. Original umbrella prerequisites remain separately binding in the task graph.

Assigned tasks: ER-B02-01, ER-B02-02, ER-B02-03, ER-B02-04, ER-B02-05, ER-B02-06, ER-B02-07, ER-B02-08.

Exit evidence: A supported source or flow change produces reproducibly different raw trajectories and balances. All assigned outcomes have their own acceptance evidence; planning rows are not completion.

Release horizon: 0.1.

## W03 — Captured material retains a destination

Outcome: Captured material retains a destination.

Entry dependencies: ER-B02-01, ER-B02-02, ER-B02-03, ER-B02-04, ER-B02-05, ER-B02-06, ER-B02-07, ER-B02-08. Original umbrella prerequisites remain separately binding in the task graph.

Assigned tasks: ER-B03-01, ER-B03-02, ER-B03-03, ER-B03-04, ER-B03-05, ER-B03-06, ER-B03-07, ER-B03-08.

Exit evidence: Segment totals sum to final stocks and terminal custody without a duplicated boundary event. All assigned outcomes have their own acceptance evidence; planning rows are not completion.

Release horizon: 0.1.

## W04 — Invalid claims and failed runs stay visible

Outcome: Invalid claims and failed runs stay visible.

Entry dependencies: ER-B03-01, ER-B03-02, ER-B03-03, ER-B03-04, ER-B03-05, ER-B03-06, ER-B03-07, ER-B03-08. Original umbrella prerequisites remain separately binding in the task graph.

Assigned tasks: ER-B04-01, ER-B04-02, ER-B04-03, ER-B04-04, ER-B04-05, ER-B04-06, ER-B04-07, ER-B04-08.

Exit evidence: Report labels fictional inputs and never infers environmental, disposal or health benefit from lower escaped mass. All assigned outcomes have their own acceptance evidence; planning rows are not completion.

Release horizon: 0.1.

## W05 — External users reproduce and inspect the study

Outcome: External users reproduce and inspect the study.

Entry dependencies: ER-B04-01, ER-B04-02, ER-B04-03, ER-B04-04, ER-B04-05, ER-B04-06, ER-B04-07, ER-B04-08. Original umbrella prerequisites remain separately binding in the task graph.

Assigned tasks: ER-B05-01, ER-B05-02, ER-B05-03, ER-B05-04, ER-B05-08, ER-B05-06, ER-B05-05, ER-B05-07.

Exit evidence: Atomic activation, inspection and rerun pass; exact package and interpretation review precede authorized release; real external participant evidence and native public plan readback are both recorded. No public-release completion is inferred from local checks or draft submission.

Release horizon: 0.1.

## W06 — Catchment scenarios have explicit boundaries

Outcome: Catchment scenarios have explicit boundaries.

Entry dependencies: ER-F03. Original umbrella prerequisites remain separately binding in the task graph.

Assigned tasks: ER-001, ER-P06-01, ER-P06-02, ER-P06-03, ER-P06-04, ER-P06-05, ER-P06-06, ER-P06-07.

Exit evidence: Qualified review checks source/particle/support assumptions before any real catchment interpretation is promoted. All assigned outcomes have their own acceptance evidence; planning rows are not completion.

Release horizon: 0.x.

## W07 — Environmental sources have usable rights

Outcome: Environmental sources have usable rights.

Entry dependencies: ER-P06-07. Original umbrella prerequisites remain separately binding in the task graph.

Assigned tasks: ER-002, ER-P07-01, ER-P07-02, ER-P07-03, ER-P07-04, ER-P07-05, ER-P07-06, ER-P07-07.

Exit evidence: A changed dataset version triggers support/unit/rights checks and a new scenario identity. All assigned outcomes have their own acceptance evidence; planning rows are not completion.

Release horizon: 0.x.

## W08 — Flow and transport kernels meet references

Outcome: Flow and transport kernels meet references.

Entry dependencies: ER-P06-07, ER-P07-07. Original umbrella prerequisites remain separately binding in the task graph.

Assigned tasks: ER-003, ER-P08-01, ER-004, ER-P08-02, ER-P08-03, ER-P08-04, ER-P08-05, ER-P08-06, ER-P08-07.

Exit evidence: Duplicating or dropping an exchange is caught by an independently reconstructed domain ledger. All assigned outcomes have their own acceptance evidence; planning rows are not completion.

Release horizon: 0.x.

## W09 — Intervention policies conserve material

Outcome: Intervention policies conserve material.

Entry dependencies: ER-P08-07. Original umbrella prerequisites remain separately binding in the task graph.

Assigned tasks: ER-005, ER-P09-01, ER-P09-02, ER-P09-03, ER-P09-04, ER-P09-05, ER-P09-06, ER-P09-07.

Exit evidence: Combined policies declare order and a noncommuting test demonstrates the reported difference. All assigned outcomes have their own acceptance evidence; planning rows are not completion.

Release horizon: 0.x.

## W10 — Waste custody survives the whole lifecycle

Outcome: Waste custody survives the whole lifecycle.

Entry dependencies: ER-P09-07. Original umbrella prerequisites remain separately binding in the task graph.

Assigned tasks: ER-006, ER-P10-01, ER-P10-02, ER-P10-03, ER-P10-04, ER-P10-05, ER-P10-06, ER-P10-07.

Exit evidence: Each modeled handling activity cites energy assumptions and uncertainty independently of pollutant reduction. All assigned outcomes have their own acceptance evidence; planning rows are not completion.

Release horizon: 0.x.

## W11 — Dry and storm comparisons use paired conditions

Outcome: Dry and storm comparisons use paired conditions.

Entry dependencies: ER-P08-07, ER-P09-07, ER-P10-07. Original umbrella prerequisites remain separately binding in the task graph.

Assigned tasks: ER-007, ER-P11-01, ER-008, ER-P11-02, ER-P11-03, ER-P11-04, ER-P11-05, ER-P11-06, ER-009, ER-P11-07.

Exit evidence: Integrated dry/storm baseline/prevention/capture evidence passes conservation and limitation review. All assigned outcomes have their own acceptance evidence; planning rows are not completion.

Release horizon: 0.x.

## W12 — Uncertainty reveals ranking reversals

Outcome: Uncertainty reveals ranking reversals.

Entry dependencies: ER-P11-07. Original umbrella prerequisites remain separately binding in the task graph.

Assigned tasks: ER-010, ER-P12-01, ER-P12-02, ER-P12-03, ER-P12-04, ER-P12-05, ER-P12-06, ER-P12-07.

Exit evidence: Unmodeled pathways remain unknown instead of receiving invented probability distributions. All assigned outcomes have their own acceptance evidence; planning rows are not completion.

Release horizon: 0.x.

## W13 — Resolution and remapping are evidence-backed

Outcome: Resolution and remapping are evidence-backed.

Entry dependencies: ER-P08-07, ER-P11-07. Original umbrella prerequisites remain separately binding in the task graph.

Assigned tasks: ER-011, ER-P13-01, ER-P13-02, ER-P13-03, ER-P13-04, ER-P13-05, ER-P13-06, ER-P13-07.

Exit evidence: A reversal across admitted grids blocks an unqualified intervention ranking. All assigned outcomes have their own acceptance evidence; planning rows are not completion.

Release horizon: 0.x.

## W14 — Calibration does not consume confirmation

Outcome: Calibration does not consume confirmation.

Entry dependencies: ER-P11-07, ER-P12-07, ER-P13-07. Original umbrella prerequisites remain separately binding in the task graph.

Assigned tasks: ER-012, ER-P14-01, ER-P14-02, ER-P14-03, ER-P14-04, ER-P14-05, ER-P14-06, ER-P14-07.

Exit evidence: Claims state which validation class the evidence supports and reject upgrades without observations/review. All assigned outcomes have their own acceptance evidence; planning rows are not completion.

Release horizon: 0.x.

## W15 — Drainage adapters preserve their own physics

Outcome: Drainage adapters preserve their own physics.

Entry dependencies: ER-P14-07. Original umbrella prerequisites remain separately binding in the task graph.

Assigned tasks: ER-013, ER-P15-01, ER-P15-02, ER-P15-03, ER-P15-04, ER-P15-05, ER-P15-06, ER-P15-07.

Exit evidence: Untrusted executable access is gated on demonstrated isolation; a subprocess alone cannot pass the gate. All assigned outcomes have their own acceptance evidence; planning rows are not completion.

Release horizon: long-term.

## W16 — Pressurized water models retain distinct claims

Outcome: Pressurized water models retain distinct claims.

Entry dependencies: ER-P14-07. Original umbrella prerequisites remain separately binding in the task graph.

Assigned tasks: ER-P16-01, ER-P16-02, ER-P16-03, ER-P16-04, ER-P16-05, ER-P16-06, ER-P16-07.

Exit evidence: Cross-domain transfers conserve admitted quantities and reject mismatched spatial/temporal supports. All assigned outcomes have their own acceptance evidence; planning rows are not completion.

Release horizon: long-term.

## W17 — Restoration response has a declared domain

Outcome: Restoration response has a declared domain.

Entry dependencies: ER-P14-07. Original umbrella prerequisites remain separately binding in the task graph.

Assigned tasks: ER-014, ER-P17-01, ER-P17-02, ER-P17-03, ER-P17-04, ER-P17-05, ER-P17-06, ER-P17-07.

Exit evidence: A domain reviewer assesses applicability and contradictions before promoting ecological claims. All assigned outcomes have their own acceptance evidence; planning rows are not completion.

Release horizon: long-term.

## W18 — Urban cooling respects energy boundaries

Outcome: Urban cooling respects energy boundaries.

Entry dependencies: ER-P14-07. Original umbrella prerequisites remain separately binding in the task graph.

Assigned tasks: ER-P18-01, ER-P18-02, ER-P18-03, ER-P18-04, ER-P18-05, ER-P18-06, ER-P18-07.

Exit evidence: Reports withhold health-effect claims absent the independently reviewed exposure/health model. All assigned outcomes have their own acceptance evidence; planning rows are not completion.

Release horizon: long-term.

## W19 — Climate inputs retain their provenance

Outcome: Climate inputs retain their provenance.

Entry dependencies: ER-P14-07. Original umbrella prerequisites remain separately binding in the task graph.

Assigned tasks: ER-015, ER-P19-01, ER-P19-02, ER-P19-03, ER-P19-04, ER-P19-05, ER-P19-06, ER-P19-07.

Exit evidence: Configuration and adapters have no hardware or geoengineering control path. All assigned outcomes have their own acceptance evidence; planning rows are not completion.

Release horizon: long-term.

## W20 — Lifecycle tradeoffs remain multidimensional

Outcome: Lifecycle tradeoffs remain multidimensional.

Entry dependencies: ER-P10-07, ER-P19-07. Original umbrella prerequisites remain separately binding in the task graph.

Assigned tasks: ER-P20-01, ER-P20-02, ER-P20-03, ER-P20-04, ER-P20-05, ER-P20-06, ER-P20-07.

Exit evidence: A gain driven by excluded lifecycle burdens is labeled incomplete and cannot support whole-system benefit. All assigned outcomes have their own acceptance evidence; planning rows are not completion.

Release horizon: long-term.

## W21 — Hypotheses declare evidence and falsifiers

Outcome: Hypotheses declare evidence and falsifiers.

Entry dependencies: ER-P15-07, ER-P16-07, ER-P17-07, ER-P18-07, ER-P19-07, ER-P20-07. Original umbrella prerequisites remain separately binding in the task graph.

Assigned tasks: ER-016, ER-P21-01, ER-P21-02, ER-P21-03, ER-P21-04, ER-P21-05, ER-P21-06, ER-P21-07.

Exit evidence: Generated text cannot promote a hypothesis or simulation to verified environmental benefit. All assigned outcomes have their own acceptance evidence; planning rows are not completion.

Release horizon: long-term.

## W22 — Search methods share constraints and budgets

Outcome: Search methods share constraints and budgets.

Entry dependencies: ER-P21-07. Original umbrella prerequisites remain separately binding in the task graph.

Assigned tasks: ER-017, ER-P22-01, ER-P22-02, ER-P22-03, ER-P22-04, ER-P22-05, ER-P22-06, ER-P22-07.

Exit evidence: Matched repetitions expose variability and no superiority claim is made from an unreplicated run. All assigned outcomes have their own acceptance evidence; planning rows are not completion.

Release horizon: long-term.

## W23 — Confirmation challenges intervention rankings

Outcome: Confirmation challenges intervention rankings.

Entry dependencies: ER-P14-07, ER-P22-07. Original umbrella prerequisites remain separately binding in the task graph.

Assigned tasks: ER-018, ER-P23-01, ER-P23-02, ER-P23-03, ER-P23-04, ER-P23-05, ER-P23-06, ER-P23-07.

Exit evidence: Only supported domains and holdout conditions appear in confirmed claims; failures narrow scope. All assigned outcomes have their own acceptance evidence; planning rows are not completion.

Release horizon: long-term.

## W24 — Study views communicate uncertainty accessibly

Outcome: Study views communicate uncertainty accessibly.

Entry dependencies: ER-P23-07. Original umbrella prerequisites remain separately binding in the task graph.

Assigned tasks: ER-019, ER-P24-01, ER-P24-02, ER-P24-03, ER-P24-04, ER-P24-05, ER-P24-06, ER-P24-07.

Exit evidence: Zoom and narrow viewport checks retain data labels, warnings and usable controls. All assigned outcomes have their own acceptance evidence; planning rows are not completion.

Release horizon: long-term.

## W25 — Batch execution is bounded and recoverable

Outcome: Batch execution is bounded and recoverable.

Entry dependencies: ER-P23-07. Original umbrella prerequisites remain separately binding in the task graph.

Assigned tasks: ER-020, ER-P25-01, ER-P25-02, ER-P25-03, ER-P25-04, ER-P25-05, ER-P25-06, ER-P25-07.

Exit evidence: Adversarial adapter access tests establish actual filesystem/network authority boundaries before untrusted execution. All assigned outcomes have their own acceptance evidence; planning rows are not completion.

Release horizon: long-term.

## W26 — Independent contributors reproduce new cases

Outcome: Independent contributors reproduce new cases.

Entry dependencies: ER-P24-07, ER-P25-07. Original umbrella prerequisites remain separately binding in the task graph.

Assigned tasks: ER-021, ER-P26-01, ER-022, ER-023, ER-P26-02, ER-P26-03, ER-P26-04, ER-P26-05, ER-P26-06, ER-P26-07.

Exit evidence: A real user completes the workflow and recorded friction drives bounded fixes. All assigned outcomes have their own acceptance evidence; planning rows are not completion.

Release horizon: long-term.

## W27 — Research publication remains correctable

Outcome: Research publication remains correctable.

Entry dependencies: ER-P26-07. Original umbrella prerequisites remain separately binding in the task graph.

Assigned tasks: ER-024, ER-P27-01, ER-P27-02, ER-P27-03, ER-P27-04, ER-P27-05, ER-P27-06, ER-P27-07.

Exit evidence: Release materials and interfaces exclude physical deployment and unsupported real-world efficacy promises. All assigned outcomes have their own acceptance evidence; planning rows are not completion.

Release horizon: long-term.

## Publication gate

Corrected native draft is saved, not published. Complete task-specific preparation and resolve explicit no-fallback/no-required-skills validation, then obtain actual review and supported approval/publication. Human observations remain pending.

Public v0.1.0: https://github.com/thepianistdirector/earth-rehearsal/releases/tag/v0.1.0. Download earth-rehearsal-0.1.0.tar.gz and SHA256SUMS, verify and extract. With Python 3.12 run python3 earth.py run --out runs/first; inspect with python3 earth.py inspect runs/first; change --source-factor 0.25 into a fresh directory; reproduce with python3 earth.py reproduce runs/first --out runs/reproduced. Public download and isolated Linux execution verified. An independent Mac helper reports 15 workflow steps and 8 recovery tests passed on macOS 26.6.2 arm64 with Python 3.12.13; human participant evidence remains pending.
