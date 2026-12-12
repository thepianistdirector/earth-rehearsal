"""Compare a fictional prediction with a later interval and reconcile like costs."""
from copy import deepcopy
from datetime import date
import hashlib
import json


def _day(value):
    if date.fromisoformat(value).isoformat() != value:
        raise ValueError('expected YYYY-MM-DD')
    return value


def _whole(value):
    if type(value) is not int or not 0 <= value <= 1_000_000:
        raise ValueError('expected a whole number from 0 to 1000000')
    return value


def _label(text):
    if not isinstance(text, str) or not text.strip() or not text.isprintable() or len(text) > 100:
        raise ValueError('expected a short label')
    return text


def _fields(obj, names):
    if not isinstance(obj, dict) or set(obj) != set(names.split()):
        raise ValueError('missing or extra fields')


def audit(case: dict, as_of: str) -> dict:
    """Audit one fictional daily prediction. A missing or incompatible cell stays open."""
    _fields(case, 'schema unit basis proposal prediction observation costs alternative')
    if (case['schema'] != 'fictional-followup/1' or case['unit'] != 'fictional budget units'
            or not isinstance(case['costs'], list) or len(case['costs']) > 100):
        raise ValueError('use a small fictional cost ledger')
    cutoff = _day(as_of)
    p = case['prediction']
    _fields(p, 'source issued day review region measure maximum')
    if not (_day(p['issued']) <= cutoff and p['issued'] < _day(p['day']) <= _day(p['review'])
            and p['measure'] == 'unmet_m3_per_day'):
        raise ValueError('expected an available prediction for a later day and review')
    target = _whole(p['maximum'])
    _label(p['region'])
    sources = {_label(p['source']): p}
    basis = _label(case['basis'])
    proposal = _label(case['proposal'])
    fallback = case['alternative']
    _fields(fallback, 'items option')
    items = fallback['items']
    if (_label(fallback['option']) == proposal or not isinstance(items, list)
            or not 1 <= len(items) <= 20 or len({_label(i['name']) for i in items}) != len(items)):
        raise ValueError('expected a distinct alternative with itemized costs')
    for item in items:
        _fields(item, 'name quantity price')
    estimate = sum(_whole(i['quantity']) * _whole(i['price']) for i in items)

    def include(row):
        source = _label(row['source'])
        if source in sources:
            raise ValueError('repeated source or receipt')
        sources[source] = row

    groups = {k: [] for k in ('planned', 'financing', 'contracted', 'paid')}
    for cost in case['costs']:
        if _day(cost['available']) > cutoff:
            continue
        include(cost)
        stage = cost['stage']
        _fields(cost, 'source available stage basis amount' + (' final' if stage == 'paid' else ''))
        if stage not in groups or (stage != 'paid' and groups[stage]):
            raise ValueError('expected one statement per stage except for distinct payments')
        if stage == 'paid' and type(cost['final']) is not bool:
            raise ValueError('mark the final payment explicitly')
        _whole(cost['amount'])
        groups[stage].append(cost)
    payments = sorted(groups['paid'], key=lambda r: r['available'])
    finals = [p for p in payments if p['final']]
    if len(finals) > 1 or (finals and finals[0]['available'] < payments[-1]['available']):
        raise ValueError('duplicate final receipt or payment after settlement')
    ambiguous = bool(finals and len(payments) > 1
                     and payments[-2]['available'] == payments[-1]['available'])
    complete = bool(finals) and not ambiguous
    gaps, costs = [], {}
    for stage, entries in groups.items():
        costs[stage] = None
        if not entries:
            gaps.append('Missing ' + stage + ' amount.')
        elif any(_label(r['basis']) != basis for r in entries):
            gaps.append('Resolve scope and price basis for ' + stage + '.')
        else:
            costs[stage] = sum(r['amount'] for r in entries)
    if ambiguous:
        gaps.append('Establish the order of same-day payments before comparing final cost.')
    elif payments and not complete:
        gaps.append('Only partial payments available.')
    variance = None
    if complete and costs['planned'] is not None and costs['paid'] is not None:
        variance = costs['paid'] - costs['planned']

    observation = case['observation']
    difference = None
    if observation is None or _day(observation['available']) > cutoff:
        status = 'MISSING' if cutoff >= p['review'] else 'PENDING'
        gaps.append('Obtain a matched interval for the predicted day.')
    else:
        _fields(observation, 'source available day region measure interval')
        _label(observation['region'])
        _label(observation['measure'])
        if not isinstance(observation['interval'], list) or len(observation['interval']) != 2:
            raise ValueError('expected two interval bounds')
        low, high = map(_whole, observation['interval'])
        if low > high:
            raise ValueError('reversed uncertainty bounds')
        include(observation)
        if _day(observation['day']) > observation['available']:
            raise ValueError('observation disclosed before its day')
        if any(observation[k] != p[k] for k in ('day', 'measure', 'region')):
            status = 'UNMATCHED'
            gaps.append('Match region, day and measure before comparing.')
        else:
            difference = [low - target, high - target]
            status = 'REOPEN' if low > target else 'WITHIN_TARGET' if high <= target else 'INDETERMINATE'
    # Keep the evidence behind the digest independent of later caller edits.
    return dict(schema='fictional-audit/1', as_of=cutoff, sources=deepcopy(sources),
                proposal=proposal, basis=basis, unit=case['unit'], costs=costs,
                final_receipt=complete, paid_minus_plan=variance, status=status,
                observed_minus_prediction=difference, gaps=gaps, realized_benefit=None,
                alternative=dict(deepcopy(fallback), estimate=estimate) if status == 'REOPEN' else None,
                inputs_sha256=hashlib.sha256(json.dumps(
                    [sources, proposal, basis, fallback, cutoff], sort_keys=True, allow_nan=False
                ).encode()).hexdigest(),
                limits='Fictional daily volumes in m³. No attribution, funding decision or actual spending.')
