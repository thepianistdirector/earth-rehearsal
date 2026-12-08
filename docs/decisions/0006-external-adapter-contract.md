# Decision 0006: one contract for every external simulator adapter

Frozen before any adapter is written, December 8, 2026. It serves 12-month target G2 in [ROADMAP.md](../../ROADMAP.md) and is the base that quests ER-Q08 (SWMM), ER-Q09 (EPANET) and ER-Q10 (climate forcing and urban cooling) build on. Implementation: `src/earth_rehearsal/adapter_contract.py`; falsifiers: `tests/test_adapter_contract.py`.

## Problem

Each external simulator reports its own units, its own continuity figure and its own idea of where material goes. If every adapter invents its own admission rules, the platform loses the property that makes it worth using: that mass, water and energy are accounted for the same way in every domain, and that no adapter can claim more than its domain supports.

## Decision

An adapter is admitted only through an `AdapterSpec` (parsed by `parse_spec`), which declares:

- **Identity and provenance:** adapter id and version, simulator name and version, an `https` source URL, the licence or terms, and the SHA-256 of the artifact it reads (a report fixture or an input file).
- **Boundary (`AdapterBoundary`):** one domain (`URBAN_DRAINAGE`, `PRESSURIZED_WATER_NETWORK`, `URBAN_COOLING`, `CLIMATE_FORCING`); every reported quantity with its kind and its SI unit (non-SI units are converted by the adapter before they reach the contract, never inside it); the conserved quantities; every pathway with a role (`inflow`, `outflow`, `storage`, `terminal_custody`); every pathway the simulator does not represent, each with a reason; spatial support and temporal step and duration.
- **Isolation:** `parse_only` (reads files, runs nothing) or `subprocess` (needs a pinned binary hash, a wall-clock bound, a memory bound and writes confined to the run directory). Network access is `none`; `restricted` needs an explicit admission record and `full` is never admitted. There is no shell mode.
- **Claims:** only labels belonging to the adapter's own domain. Disposal, lifecycle, ecological and health benefit claims are never admitted by any adapter, matching the `NOT_EVALUATED` policy of the core.
- **Ledger tolerance:** at most `1e-3` of inflow. A looser tolerance is refused rather than accepted with a warning.

There is no `destroyed`, `treated` or `disposed` pathway role. Material leaves the boundary through a declared outflow or into terminal custody, so no adapter can earn disposal credit by declaring material gone.

`check_ledger` recomputes the residual (inflow − outflow − terminal custody − storage change) from the adapter's per-pathway amounts, independently of the simulator's own continuity report. It refuses undeclared or missing pathways, unit mismatches, non-finite or negative amounts (storage change alone is signed), and quantities that were not declared conserved. `admit_claim` refuses any claim the adapter did not declare, so a drainage adapter cannot be used to support a pressurized-network statement.

Every admission error is collected and reported in a deterministic order, so a contributor sees every problem at once.

## How each planned adapter plugs in

| Adapter | Domain | First mode | Conserved | Notes |
| --- | --- | --- | --- | --- |
| SWMM report parser (ER-Q08) | `URBAN_DRAINAGE` | `parse_only` over a pinned `.rpt` fixture | runoff and routing volume; pollutant mass | Groundwater return and other unmodelled routes are listed as omitted pathways with reasons. |
| EPANET boundary (ER-Q09) | `PRESSURIZED_WATER_NETWORK` | `parse_only` over a pinned summary | delivered volume; quality constituent mass | Free-surface drainage claims are outside the domain and refused. |
| Urban cooling (ER-Q10) | `URBAN_COOLING` | `parse_only` | energy (J) | Thermal-comfort or health claims are never admitted. |
| Climate forcing (ER-Q10) | `CLIMATE_FORCING` | `parse_only` | none (provider of forcing only) | Missing intervals are reported by the adapter, never interpolated by it. |

Running a real simulator binary (`subprocess`) is a later step. It will add a runner that enforces the declared bounds and is tested adversarially; the contract fields it needs are fixed now so specs do not have to change.

## Consequences

- The core CLI and test suite stay Python 3.12+ standard library only; no simulator binary is needed to run the contract or its tests.
- The contract proves that an adapter's declarations are complete and that a reported ledger closes. It does not prove that the simulator is physically right, that its inputs are representative, or that any intervention works.
- Hashes bind the bytes that were read; they do not establish the authenticity of an author who controls all files.
