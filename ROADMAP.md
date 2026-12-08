# Earth Rehearsal roadmap

Generated from `plan/tasks.json`; edit the canonical ledger, then run `python3 tools/render_plan.py`. Historical acceptance is preserved in [lineage](plan/lineage/architecture-foundation-2026-09-07/manifest.json). A mapped BOX-001 portion does not complete a broader original contract.

## Earth Rehearsal in one minute

Before a city spends millions on a stormwater tunnel, a sewer upgrade or street trees to cool hot neighbourhoods, someone runs a computer model to predict what it will do. Almost nobody outside that team can check the model: whether it quietly lost water along the way, filled in missing measurements, or would rank the options differently in a wetter year. **Earth Rehearsal is free, open software that lets anyone rehearse such a decision in the open first:** every kilogram of water and pollutant is accounted for, every gap in the data is shown, and the whole study can be re-run on an ordinary laptop without an internet connection.

**Who it is for.** Hydrologists and environmental scientists who want results others can check; engineers at cities and water utilities who want to know whether their models hold up; and reviewers, journalists and residents who would rather verify a claim than trust it.

**What works today.** You can run a study of four years of real daily river flow on the Potomac, with every missing or estimated day disclosed instead of filled in. You can also run synthetic test catchments in which the software reports water and pollutant mass-balance residuals and checks them against declared tolerances, compares interventions side by side, and compares the answers on coarser and finer grids. Every result comes as a sealed folder that anyone can re-open, check and re-run.

**What does not exist yet.** Capture devices that fill up and get emptied over time, a guided workflow for people who do not write Python, records from more rivers and agencies, connections to the standard drainage and water-network simulators, heat and climate studies, and published case studies of real decisions. This roadmap is how we get there.

**How you can help.** Pick a small, clearly described quest on [Tanduna](https://tanduna.com/projects/earth-rehearsal) or GitHub, write the failing test first, and open a pull request. You can also try the software and tell us how long your first study took, reproduce a published result on your own computer, or review a study in your field.

## The next 3 months (8 December 2026 to 1 March 2027)

The quarter runs as six two-week waves. Each one ends with something a user can do that they could not do before. The full list of quests per wave is below, in [`tanduna/quarter-2026-12.json`](tanduna/quarter-2026-12.json) and on [Tanduna](https://tanduna.com/projects/earth-rehearsal/roadmap).

**Month 1 (8 December to 4 January): it runs everywhere, and every captured kilogram has a destination.** A newcomer on Linux, macOS or Windows can check their setup, run the real-river study and report whether their results matched. The frozen time-varying custody experiment becomes working code: flows move between hourly and daily grids without losing a kilogram, every moment a capture device fills up or is emptied is handled exactly and checked by a second, independent calculation (wave 1, *Runs on every laptop, and flows over time keep their books*). Then material taken out of a capture device is followed through transport and sorting to four honest end states, including "destination unknown", and doing nothing, reducing the source and capturing at the outlet run side by side, with hundreds of random storms thrown at the ledger (wave 2, *Captured material is followed to its last stop*).

**Month 2 (5 January to 1 February): evidence you can attack, and a study without Python.** Custody results land in a sealed evidence folder with an offline report that anyone can inspect, attack with forged records, compare with another run and reproduce, even after an interrupted run (wave 3, *Custody evidence you can open, attack and rerun*). A first-time user can then create, check, read and reproduce a study using only commands and offline pages, every error says how to fix it, and the time a first study takes can be measured honestly (wave 4, *A full study without writing Python*).

**Month 3 (2 February to 1 March): more rivers, safe batches, and a v1.0 candidate.** At least four real river records sit in one catalogue and can be compared side by side without pooling, and long batches can be cancelled, bounded and resumed without losing count (wave 5, *More rivers, and long batches that stop safely*). The quarter ends with a v1.0 release candidate, a public reproduction ledger, a corrections process, a citation file and a reviewer checklist that matches what ships (wave 6, *A v1.0 candidate anyone can verify*).

## Where this is going

Before a city or utility spends public money on a stormwater tunnel, a sewer upgrade, a water-network change or street trees to cool hot neighbourhoods, anyone can rehearse that decision in the open. The model behind it runs on an ordinary laptop, offline and for free; every kilogram of water and pollutant and every unit of heat is accounted for; every gap in the measurements is shown instead of filled; and every ranking of the options is tested against the wetter year, the finer grid or the missing data that could flip it. Residents, journalists and council members ask "show me the rehearsal" as a normal question, independent experts re-run and challenge the answer, and every correction that holds up is published. Years later, the archive compares what each rehearsal expected with what was actually measured, so the whole field learns which predictions deserve trust.

Generated from [`tanduna/roadmap.json`](tanduna/roadmap.json), the same text Tanduna shows.

## The next 12 months

Within 12 months an engineer can run their own drainage or water-network model through Earth Rehearsal and get an independent check of whether it conserves water and where captured pollution goes; studies can include heat and climate; and anyone can browse, download and re-run at least three rehearsals of real public decisions, each reviewed by two independent experts.

- At least 50 pinned public records from at least 3 agencies, each with raw bytes, quality flags and independent arithmetic.
- SWMM, EPANET, urban-cooling and climate-forcing adapters, each reproducing at least one named reference example of its simulator.
- A first-time user finishes a guided study without editing Python in a median of 60 minutes or less, measured on at least 10 real people.
- At least 3 public rehearsals of real decisions, each reviewed by at least 2 qualified independent experts.
- At least 100 logged outside reproductions on Linux, macOS and Windows, with every disagreement published.
- At least 25 outside contributors with merged pull requests and at least 5 domain experts maintaining an adapter or benchmark.

### Q1 · Dec 2026–Feb 2027 (now): An auditable rehearsal anyone can run without writing Python

Today you need to read code to set up anything beyond the bundled examples. By the end of February you can check your setup, pick a real river record, run a study from the command line, follow captured material to its last stop, open an offline report on any laptop, and hand the folder to someone else who gets the same results, checked file by file, on Linux, macOS or Windows.

- Time-varying storms with capture devices that fill up and are emptied, with every kilogram followed to an honest end state.
- A sealed custody evidence folder that anyone can inspect, attack with forged records, compare and reproduce.
- A complete study made, checked and reproduced with commands and offline pages only.
- At least four pinned public river records in one catalogue, compared side by side without pooling.
- A v1.0 release candidate with a reproduction ledger, a corrections process and a reviewer checklist.

### Q2 · Mar–May 2027 (next): Check your own drainage or water-network model

Today the workbench only runs its own models. By the end of May an engineer can run an existing SWMM stormwater model or EPANET water-network model through Earth Rehearsal in a locked-down sandbox and get an independent check of whether it conserves water, where captured pollution ends up, and whether the ranking of options survives a wetter storm or a finer time step.

- SWMM and EPANET adapters that each reproduce a named reference example of the simulator.
- Mass-balance and custody ledgers checked independently of each simulator's own continuity report.
- Claims outside an adapter's declared domain are refused and reported, never counted.
- At least 20 pinned records from at least 2 agencies.
- The guided workflow timed with real first-time participants, and the first public rehearsal case in review.

### Q3 · Jun–Aug 2027 (later): Heat and climate join water

Today nothing in the workbench handles heat. By the end of August a study can use versioned public climate data with no hidden gap-filling, compare cooling options such as street trees and cool roofs with an energy ledger, and show water, pollution and heat trade-offs side by side instead of one blended score.

- Climate-forcing and urban-cooling adapters with provenance and energy-boundary checks.
- Coupled water, pollutant and energy results shown side by side, with ranking reversals visible.
- Second and third public rehearsal cases in review.
- At least 50 logged outside reproductions.

### Q4 · Sep–Nov 2027 (later): A public archive of rehearsed decisions

Today there are no published case studies. By the end of November anyone can browse, download and re-run at least three rehearsals of real public decisions, each reviewed by two independent experts, challenge a ranking against locked holdout data, and file a correction that is tracked to its resolution in public.

- At least three reviewed public rehearsal cases, each reproducible offline on three operating systems.
- Registered, falsifiable hypotheses with budget-matched search and holdout confirmation.
- A public corrections log with every accepted correction linked to the affected release.
- All 12-month targets measured and published, misses included with their denominators.

## In 3 years (end of 2029)

Earth Rehearsal becomes the place where environmental models are checked before money is spent. Dozens of reviewed rehearsals cover stormwater, water supply, river quality and urban heat in cities on several continents. The main open simulators connect through adapters maintained by the experts who use them, real records from many agencies sit in one catalogue with their terms and gaps visible, and universities teach with it.

- At least 30 reviewed public rehearsals of real decisions in cities on at least three continents.
- Anyone can submit a published agency study and have it rehearsed independently in the open.
- At least 500 pinned public records from at least 10 agencies, each with terms, quality flags and gaps shown.
- Every major open drainage, water-network, river-quality and urban-heat simulator runs behind an audited adapter.
- At least 1,000 logged outside reproductions and a public corrections log with every resolution linked.
- Used in university courses with ready teaching studies and exercises.

## In 5 years (end of 2031)

Earth Rehearsal is the open, shared layer for testing environmental decisions before they are built. Large public water and heat investments are routinely rehearsed and reproduced by independent groups before funding is approved, and the archive checks old rehearsals against what was measured after construction. A community of contributors and domain experts governs the project, and checking a model is as ordinary as checking a budget.

- Hundreds of public rehearsals of real water and heat decisions, each reproducible offline and reviewed by independent experts.
- An outcome archive that compares, for every built project with public monitoring data, what its rehearsal expected with what was later measured.
- Water quantity, water quality, urban heat and climate futures coupled in one study with separate, audited ledgers for each.
- Runs offline on any laptop, in several languages, with guided studies for people who never write code.
- Governed by an open community with domain-expert maintainers for every simulator adapter and data source.

## Measurable 12-month targets (December 2027)

These are deliberately aggressive planning targets, not promises. Each one is measured in public, and a missed target is reported as missed, with its denominator.

| Target | What is true | Measured by | Quarter |
| --- | --- | --- | --- |
| **G1** | Real observations at scale: pinned public records from open-data agencies whose terms permit redistribution, each with raw bytes, quality flags and independent reference arithmetic | ≥50 admitted records from ≥3 agencies | Q1 → Q4 |
| **G2** | External simulators behind one contract: SWMM, EPANET, urban cooling and climate forcing adapters, each verified against the simulator's own reference examples and an independent conservation and custody ledger | 4 adapters, each reproducing ≥1 named in-domain reference example within its declared tolerance; refused examples reported separately with reasons, never counted as reproduced | Q2 → Q3 |
| **G3** | No-code guided rehearsal: a first-time user goes from a public gauge or model file to an inspected, exported, reproducible study without editing Python | median ≤60 minutes over ≥10 real first-time participants | Q1 → Q2 |
| **G4** | Public rehearsal cases of real decision questions (for example combined-sewer-overflow options, pressure management, street trees versus cool roofs), built only from public data, each with a stated evidence tier and no claim beyond it | ≥3 cases, each reviewed by ≥2 qualified independent domain reviewers | Q2 → Q4 |
| **G5** | Independent reproduction: published bundles re-run by people outside the maintainers, on every supported operating system, with every disagreement published | ≥100 logged reproductions on 3 operating systems | Q1 → Q4 |
| **G6** | An open scientific community that owns the platform | ≥25 external contributors with merged PRs, ≥5 domain experts maintaining an adapter or benchmark | Q1 → Q4 |

**What would have to be true.** The conservation, custody and falsifier core never bends: every new domain ships its own ledger and negative controls before its first ranking. External simulators run behind real isolation, so the core stays Python 3.12+ standard library only. Every admitted record has redistribution terms that allow it. Qualified human reviewers and real first-time participants show up; agent reviews never count toward G3, G4 or G5. The core is verified on Windows as well as Linux and macOS (today CI runs only on Linux; macOS was verified by hand for the v0.5 release and Windows has never been verified).

**Permanently out of scope:** physical hardware control, field deployment or execution of interventions, and unverified real-world cleanup, disposal, ecological or health efficacy claims. External simulator adapters are explicitly **in scope** via PRs when they satisfy typed domain, provenance, custody and isolation gates. Hashes bind retained bytes; they do not prove the authenticity of an author who controls all files.

## This quarter, wave by wave

Generated from [`tanduna/quarter-2026-12.json`](tanduna/quarter-2026-12.json) by `python3 tools/render_plan.py`. Each quest is sized so one focused pull request can finish it; later quests name the earlier ones they build on.

### Wave 1: Runs on every laptop, and flows over time keep their books (2026-12-08 to 2026-12-21)

A newcomer on Linux, macOS or Windows can check their setup and run the real-river study, and time-varying studies move flows between time steps and handle every fill-up and emptying without losing a kilogram.

- `ER-101` Add a setup check command that tells newcomers exactly what to fix (size S; targets G3, G5)
- `ER-102` Write text files the same way on every operating system (size S; targets G5)
- `ER-103` Reject bundle paths that would behave differently on Windows (size S; targets G5)
- `ER-104` Write a one-page first-run guide for Linux, macOS and Windows that is tested (size S; targets G3, G5, G6) — after `ER-101`
- `ER-105` Give outside reproductions a standard report form (size S; targets G5, G6)
- `ER-201` Validate temporal-custody study files against the frozen contract (size M; targets G4)
- `ER-202` Move flow rates between time grids without creating or losing material (size M; targets G4)
- `ER-203` Split time exactly at every capture, saturation and service moment (size M; targets G4) — after `ER-201`
- `ER-204` Check every total with an independent decimal calculation (size M; targets G4) — after `ER-201`, `ER-203`
- Also in this wave, published earlier: `ER-Q11` (see `tanduna/quests.json`)

### Wave 2: Captured material is followed to its last stop (2026-12-22 to 2027-01-04)

Material taken out of a capture device is followed through transport and sorting to an honest end state, and doing nothing, reducing the source and capturing at the outlet run side by side.

- `ER-301` Follow serviced material through transport, sorting and four honest end states (size M; targets G4) — after `ER-203`
- `ER-302` Record handling energy separately from mass, with no hidden credits (size S; targets G4) — after `ER-301`
- `ER-303` Run the three compared options side by side from one study file (size M; targets G4) — after `ER-203`, `ER-302`, `ER-204`
- `ER-304` Attack the custody model with the edge cases the contract lists (size M; targets G4) — after `ER-303`
- `ER-305` Prove that a finer time step cannot change any total (size S; targets G4) — after `ER-303`, `ER-202`
- `ER-306` Throw hundreds of random storms at the custody ledger (size M; targets G4, G5) — after `ER-301`
- `ER-307` Explain the custody study with a worked example a newcomer can check by hand (size S; targets G3, G4) — after `ER-303`
- `ER-308` Add a plain-language glossary for every term the reports use (size S; targets G3, G6)
- Also in this wave, published earlier: `ER-Q01`, `ER-Q02` (see `tanduna/quests.json`)

### Wave 3: Custody evidence you can open, attack and rerun (2027-01-05 to 2027-01-18)

A temporal-custody study runs from one command into a sealed evidence folder that anyone can inspect offline, attack with forged records, compare with another run and reproduce, even after an interruption.

- `ER-401` Write temporal-custody results into a sealed evidence folder (size M; targets G4, G5) — after `ER-303`, `ER-204`, `ER-305`
- `ER-402` Rebuild every balance from raw records and catch forged ledgers (size M; targets G4, G5) — after `ER-401`
- `ER-403` Show custody results in an offline report that keeps trade-offs apart (size M; targets G3, G4) — after `ER-401`
- `ER-404` Run, inspect, reproduce and export custody studies from the command line (size M; targets G3, G4) — after `ER-402`, `ER-403`
- `ER-405` Leave nothing half-written when a run is interrupted (size S; targets G5) — after `ER-404`
- `ER-406` Compare two evidence folders and show exactly which results differ (size M; targets G5)
- `ER-407` Check that every CSV table says exactly what its JSON says (size S; targets G5)
- `ER-408` List every forged-record check and what it proves (size S; targets G4, G6) — after `ER-404`

### Wave 4: A full study without writing Python (2027-01-19 to 2027-02-01)

A first-time user can create, check, read and reproduce a study using only commands and offline pages, every error tells them how to fix it, and the time it takes them can be measured honestly.

- `ER-501` List the pinned river records and save a study file from command-line options (size M; targets G3)
- `ER-502` Give every error a code and a one-sentence fix (size M; targets G3) — after `ER-201`
- `ER-503` Add a start page to every evidence folder (size S; targets G3, G5) — after `ER-401`
- `ER-504` Make reports usable with a keyboard and a screen reader (size S; targets G3)
- `ER-505` Keep reports readable on a phone-width screen (size S; targets G3) — after `ER-504`
- `ER-506` Measure honestly how long a first study takes (size S; targets G3)
- `ER-507` Write the facilitator kit for real first-time user sessions (size S; targets G3, G6) — after `ER-506`
- `ER-508` Keep the quickstart page runnable by testing every command on it (size M; targets G3) — after `ER-501`, `ER-101`
- Also in this wave, published earlier: `ER-Q03`, `ER-Q04` (see `tanduna/quests.json`)

### Wave 5: More rivers, and long batches that stop safely (2027-02-02 to 2027-02-15)

At least four pinned public river records sit in one catalogue and can be compared side by side without pooling, and long batches can be cancelled, bounded and resumed with every unrun case still counted.

- `ER-601` Keep one catalogue of every pinned river record (size S; targets G1)
- `ER-602` Pin a public USGS daily-discharge record from a dry western river (size M; targets G1) — after `ER-601`
- `ER-603` Pin a public USGS daily-discharge record from a snowmelt river (size M; targets G1) — after `ER-601`
- `ER-604` Compare several river stations side by side without pooling them (size M; targets G1, G3) — after `ER-601`
- `ER-605` Refuse a silently replaced river record (size S; targets G1) — after `ER-601`
- `ER-606` Publish a generated table of admitted records for target G1 (size S; targets G1) — after `ER-601`
- `ER-701` Cancel a running batch and keep every unrun case counted (size M; targets G5)
- `ER-702` Resume a stopped batch without repeating finished work (size M; targets G5) — after `ER-701`
- `ER-703` Stop a study or batch before it fills the disk (size M; targets G5)
- `ER-704` Bound steps and time for a single catchment study (size S; targets G5)
- `ER-705` Keep a budget-stopped catchment study as inspectable evidence (size M; targets G5) — after `ER-704`
- Also in this wave, published earlier: `ER-Q05`, `ER-Q12`, `ER-Q06` (see `tanduna/quests.json`)

### Wave 6: A v1.0 candidate anyone can verify (2027-02-16 to 2027-03-01)

A v1.0 release candidate bundles the real-river and custody studies, reproductions and corrections have a public place to land, and reviewers and citing researchers have what they need.

- `ER-801` Package a v1.0 release candidate with the real-river and custody studies (size M; targets G5) — after `ER-404`, `ER-101`
- `ER-802` Check submitted reproduction reports and keep a public ledger (size M; targets G5) — after `ER-105`
- `ER-803` Update the reviewer checklist for what v1.0 ships (size S; targets G4, G6) — after `ER-403`
- `ER-804` Bring the limitations page up to date for v1.0 (size S; targets G4, G5)
- `ER-805` Give corrections a public home and a clear process (size S; targets G5, G6)
- `ER-806` Let researchers cite the workbench correctly (size S; targets G6)
- `ER-807` Show the v1.0 contract gates as a live checklist (size M; targets G4, G5) — after `ER-803`
- `ER-808` Give first-time contributors a short path from quest to merged pull request (size S; targets G6)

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
