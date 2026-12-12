"""Fictional regional hospital access. No personal inputs or clinical outcomes."""

# Each option specifies central slots, outer slots, one-period incremental
# budget units and the alternative to re-examine if the forecast falls short.
OPTIONS = {
    'defer': (65, 0, 0, 'expand'),
    'expand': (100, 0, 30, 'satellite'),
    'satellite': (65, 35, 50, 'expand'),
}


def compare(outer_demand: int, minutes: int) -> dict:
    """Compare capacity under a declared local-first catchment assignment."""
    if type(outer_demand) is not int or not 0 <= outer_demand <= 120:
        raise ValueError('use a synthetic outer demand of 0 to 120 slots per day')
    if type(minutes) is not int or not 12 <= minutes <= 50:
        raise ValueError('use an inclusive travel cutoff of 12 to 50 minutes')
    city_demand = 80
    options = {}
    for name, (central, outer, cost, fallback) in OPTIONS.items():
        city_local = min(city_demand, central)
        outer_local = min(outer_demand, outer)
        overflow = min(outer_demand - outer_local, central - city_local) if minutes >= 42 else 0
        covered = city_local + outer_local + overflow
        options[name] = {
            'prediction_date': '2026-12-11', 'review_date': '2027-03-11',
            'review_if': 'Reopen if observed aggregate coverage falls below this prediction.',
            'corrective_alternative': fallback, 'cost_units': cost,
            'slots': central + outer, 'central_slots': central, 'outer_slots': outer,
            'by_region': {'city': city_local, 'outer': outer_local + overflow},
            'outer_to_city': overflow, 'covered': covered,
            'uncovered': city_demand + outer_demand - covered,
            'unused_slots': central + outer - covered,
        }
    maximum = max(row['covered'] for row in options.values())
    return {
        'schema': 'synthetic-access/1',
        'scope': 'Fictional daily slot coverage only. No patient, clinical or facility decisions.',
        'assumptions': 'Local first. Outer demand may use spare central slots within the cutoff.',
        'units': 'Demand and capacity in slots/day. Incremental cost in fictional budget units.',
        'travel_minutes': {'city_to_city': 10, 'outer_to_outer': 12,
                           'outer_to_city': 42, 'city_to_outer': 60},
        'demand': {'city': city_demand, 'outer': outer_demand}, 'minutes': minutes,
        'options': options, 'most_covered': [k for k, row in options.items() if row['covered'] == maximum],
        'outcome_evidence': None,
    }
