# When did the evidence change?

Try two cutoffs from the repository root with Python 3.12+. Everything after checkout runs offline.

```sh
python3 -I earth.py decision --as-of 2016-07-04 --inflow-m3 40
python3 -I earth.py decision --as-of 2026-12-11 --inflow-m3 40
python3 -I earth.py decision --as-of 2026-12-11 --inflow-m3 120
```

Read **evidence** by publication date. Use each row ID to check **reconciliation**. No earlier publication is inferred for the undated index. The 2016 view contains a works estimate near USD 100 million. In 2025 a USD 130 million financing approval appears. Their difference cannot measure a cost overrun. The study contract, proposed works, signed construction contract and paid invoices must stay separate. Missing entries are null. Neither approval-time dossier is complete.

The later view preserves two Casupá design statements, approximately 100 hm³ in the environmental index and 118 hm³ in a financing announcement. Establish the design version, reference level and usable volume before comparing them. The source table includes the ministry’s comparison with Arazatí and its loss-reduction alternative. No environmental performance is inferred.

Paso Severino is an existing reservoir. A 2015 reported reserve level precedes the 2016 report of 110 km of perimeter fencing. The latter documents a physical output. It cannot establish effects on water quality or a return on investment. The cases have different interventions and no matched counterfactual.

## Challenge a classification

```sh
python3 -I earth.py decision --as-of 2025-12-08 --check caf-loan paid
python3 -I earth.py decision --as-of 2025-12-08 --check caf-loan financing
```

Expect exit 1 with the reason and source, then exit 0. Invalid dates, unavailable records and a changed source table exit 2. The checker tests the label against the curated record. It cannot establish the truth of an agency statement.

## Change one assumption

The separate one-day exercise uses fictional integer volumes in m³ and its own prediction and review dates. It never uses a reservoir’s parameters. The only ordering metric is unmet demand. With 40 m³ entering, repair leaves 45 m³ unmet and expansion leaves 60. At 75 both leave 25. At 120 expansion leaves zero. These are conditional comparisons. No likelihood is assigned. Check opening plus inflow against spill, loss, supply and closing stock for each arm. The review trigger calls for a new comparison, never automatic spending.

## Provenance

[Eight original fact annotations](../scenarios/uruguay-decisions.json) cite official Uruguayan Presidency, Ministry of Environment and National Environmental Observatory pages. The public notices use their stated dates. The undated project index uses the 11 December 2026 retrieval cutoff. Each digest identifies the fetched HTML bytes, which may include changing page elements. No external page, image or model is redistributed. The normalized annotation pin is checked offline. Verifying the publisher or reproducing an earlier web page requires independent source evidence. Edited annotations need a new reviewed version.
