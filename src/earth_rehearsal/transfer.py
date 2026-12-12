"""Audit two fictional regional access reports before comparing their rankings."""
from datetime import date
import hashlib
import json

UNITS = 'Demand and capacity in slots/day. Incremental cost in fictional budget units.'
ASSIGNMENT = 'Local first. Outer demand may use spare central slots within the cutoff.'
TRAVEL = {'city_to_city': 10, 'outer_to_outer': 12, 'outer_to_city': 42, 'city_to_outer': 60}
SCOPE = 'Fictional daily slot coverage only. No patient, clinical or facility decisions.'
# Independent synthetic-access/1 invariants. Matching two edited reports is insufficient.
FIXED = {'defer': (65, 0, 0, 'expand'), 'expand': (100, 0, 30, 'satellite'),
         'satellite': (65, 35, 50, 'expand')}
OPTIONS = set(FIXED)
TRIGGER = 'Reopen if observed aggregate coverage falls below this prediction.'


def _quantity(n):
    if type(n) is not int or not 0 <= n <= 10000:
        raise ValueError('expected a small integer count')
    return n


def _check(report):
    city, outer = (_quantity(report['demand'][k]) for k in ('city', 'outer'))
    if city != 80 or outer > 120:
        raise ValueError('demand outside synthetic-access/1 support')
    checks, fixed = {}, {}
    for name, row in report['options'].items():
        start, review = row['prediction_date'], row['review_date']
        alternative = row['corrective_alternative']
        if (date.fromisoformat(start) >= date.fromisoformat(review)
                or alternative not in OPTIONS - {name} or not row['review_if']):
            raise ValueError('expected dated predictions and distinct alternatives')
        checks[name] = dict(prediction=start, review=review, trigger=row['review_if'],
                            alternative=alternative)
        central, local = _quantity(row['central_slots']), _quantity(row['outer_slots'])
        fixed[name] = (central, local, _quantity(row['cost_units']), checks[name])
        served = row.get('by_region')
        if not isinstance(served, dict) or set(served) != {'city', 'outer'}:
            raise ValueError('coverage must specify exactly the city and outer regions')
        a, b = _quantity(served['city']), _quantity(served['outer'])
        overflow = _quantity(row['outer_to_city'])
        spare = central - a
        if (a != min(city, central) or b - overflow != min(outer, local)
                or overflow != (min(outer - min(outer, local), spare) if report['minutes'] >= 42 else 0)
                or a + b != _quantity(row['covered'])
                or _quantity(row['uncovered']) + a + b != city + outer
                or _quantity(row['slots']) != central + local
                or _quantity(row['unused_slots']) + a + b != central + local):
            raise ValueError('inconsistent assignment or totals')
    maximum = max(row['covered'] for row in report['options'].values())
    leaders = sorted(k for k, r in report['options'].items() if r['covered'] == maximum)
    ranking = report.get('most_covered')
    if (not isinstance(ranking, list) or len(ranking) != len(leaders)
            or any(not isinstance(name, str) for name in ranking)
            or sorted(ranking) != leaders):
        raise ValueError('incorrect coverage ranking')
    return leaders, checks, fixed


def assess(original: dict, receiving: dict) -> dict:
    """Change outer demand only. Withhold both rankings if shared support is absent."""
    result = dict(schema='access-transfer/1', status='WITHHELD', first=None, second=None,
                  difference_in_second=None, requests=[], changed_inputs=[], checks={},
                  limits='Fictional slots/day and incremental budget units. No clinical or site decision.')
    result['input_sha256'] = [hashlib.sha256(json.dumps(item, sort_keys=True, allow_nan=False).encode()).hexdigest()
                              for item in (original, receiving)]
    requests = result['requests']
    for label, item in [('first', original), ('second', receiving)]:
        for field, expected in [('schema', 'synthetic-access/1'), ('scope', SCOPE),
                                ('outcome_evidence', None),
                                ('units', UNITS), ('assumptions', ASSIGNMENT), ('travel_minutes', TRAVEL)]:
            if field not in item or item[field] != expected:
                requests.append(f'Check {label} {field} against the fictional access contract.')
        if set(item.get('options', {})) != OPTIONS:
            requests.append(f'Supply the full {label} option set.')
        if set(item.get('demand', {})) != {'city', 'outer'}:
            requests.append(f'Supply both daily demands for the {label} region.')
        if type(item.get('minutes')) is not int or not 12 <= item['minutes'] <= 50:
            requests.append(f'Supply the {label} travel cutoff in minutes (12–50).')
    if original.get('minutes') != receiving.get('minutes'):
        requests.append('Use a common travel cutoff to isolate demand.')
    if requests:
        return result

    first, left, inputs = _check(original)
    second, right, local_inputs = _check(receiving)
    expected = {name: (central, outer, cost, dict(prediction='2026-12-11', review='2027-03-11',
                                                 trigger=TRIGGER, alternative=alternative))
                for name, (central, outer, cost, alternative) in FIXED.items()}
    if inputs != expected or local_inputs != expected:
        requests.append('Check capacities, costs and review conditions against synthetic-access/1.')
        return result
    if original['demand'] != receiving['demand']:
        result['changed_inputs'].append('outer demand')
    result.update(first=first, second=second, checks=dict(first=left, second=right))
    if len(first) != 1 or len(second) != 1:
        result['status'] = 'TIED'
        return result
    result['status'] = 'RETAINED' if first == second else 'REVERSED'
    old, new = (receiving['options'][k] for k in (first[0], second[0]))
    change = {k: new['by_region'][k] - old['by_region'][k] for k in ('city', 'outer')}
    result['difference_in_second'] = dict(change, total=new['covered'] - old['covered'],
                                          cost_units=new['cost_units'] - old['cost_units'])
    return result
