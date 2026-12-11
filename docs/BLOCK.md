# Follow the water through one fictional block

[Run the experiment](../README.md#rehearse-one-block) with a neighbor. Before opening the table, write down which option you expect to let less mass escape. Then exchange the evidence folder and exact source revision. A hash checks retained bytes. It cannot prove who created them.

## Where does the mass go?

Read the [campaign input](../scenarios/campaign-001.json) under `base_study`. The three boxes are well mixed and their volumes stay fixed. Their positions are schematic. Water enters from outside and moves through **headwater → middle → outlet → outside**. Only the last arrow counts toward escaped mass. The interceptor sits on the middle-to-outlet link.

| Segment | Duration (s) | Flow per link (m³/s) | Upstream load (kg/s) | Input (kg) |
| --- | ---: | ---: | ---: | ---: |
| dry | 3,600 | 0.1 | 0.001 | 3.6 |
| storm | 1,800 | 0.5 | 0.003 | 5.4 |

Multiply duration by rate and sum the rows. The full source adds 9 kg. A factor of 0.50 admits 4.5 kg. The capture arm gets all 9 kg and intercepts 60% of eligible flux until it has taken 0.4 kg. Storage can leak back or release to an unknown destination. In the default capture row, 8.358062 kg in the boxes + 0.342127 kg stored + 0.048228 kg unknown + 0.251584 kg escaped ≈ 9 kg after rounding. Avoid counting cumulative capture twice.

## Check the conclusion

1. Match each factor and capacity in `protocol.json` to its case ID. Check `attempts.json` for failures, invalid inputs and skipped work. Keep all of them in the denominator.
2. Read `summary.csv` for the finest conservative Euler results. Use the child path in each attempt to open `result.json`. Under `evaluation.comparisons`, subtract capture escape from source-reduction escape. A negative difference favors reduction on this metric alone.
3. Compare all three refinements and the independent reference. At factor 0.58 the coarse difference is about +0.003834 kg and the fine difference is about −0.000032 kg. Opposite signs mean **unresolved**. Vary only the remaining fraction with the last two README commands and new output paths. Record the closest supported results on either side and keep unresolved points visible.
4. Check the replay with the same inputs. Compare the two summary tables, then inspect each child if they differ. A discrepancy, a refusal or a budget stop belongs in the record. Preserve both runs.

The [numerical contract](benchmarks/CATCHMENT-001.md) defines tolerance and time support. This tests sensitivity to assumed loading and discretization. It supplies neither a rainfall model nor a confidence interval. The [planned service experiment](benchmarks/TEMPORAL-CUSTODY-001.md) has a different boundary. Neither experiment supports field action.
