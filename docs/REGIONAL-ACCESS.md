# Does adding the same capacity cover the same demand?

Try this fictional hospital location exercise with Python 3.12+. The callable form is `earth_rehearsal.regional_access.compare(outer_demand, minutes)`. Only synthetic aggregate integers are accepted.

```sh
python3 -I tools/access.py --outer-demand 40 --minutes 30
python3 -I tools/access.py --outer-demand 5 --minutes 30
python3 -I tools/access.py --outer-demand 40 --minutes 42
```

The city requests 80 slots each day and has 65. Expansion adds 35 city slots for 30 fictional budget units. A satellite adds the same 35 slots in the outer region for 50 units. Deferral adds neither. Costs are illustrative increments for the comparison period. All assumptions are authored in [the module](../src/earth_rehearsal/regional_access.py).

Local travel takes 10 minutes in the city and 12 in the outer region. The city-to-outer trip takes 60 minutes, beyond the entire supported range. An outer-to-city trip takes 42 minutes. Allocate locally first, then use remaining city capacity for eligible outer demand. These directional times are assumptions, with no travel-time distribution.

| Outer demand per day | Cutoff in minutes | Covered by deferral | Covered by expansion | Covered by satellite |
| ---: | ---: | ---: | ---: | ---: |
| 40 | 30 | 65 | 80 | 100 |
| 5 | 30 | 65 | 80 | 70 |
| 40 | 42 | 65 | 100 | 100 |

The final row ties on total coverage, yet the regions receive different shares. Compare the two `by_region` entries and the costs before interpreting the aggregate. There is no combined score. Each hypothetical proposal has a prediction date, review trigger and alternative to reconsider. No later observations are supplied.

A slot represents one unit of hypothetical service capacity. This exercise estimates neither health impact nor actual demand, staffing or waiting times. It cannot guide patient routing, individual care, emergency response or capital spending. Keep it separate from water balances and environmental ledgers.
