"""Dated public evidence and an independent, fictional one-day storage experiment."""
import argparse
from datetime import date
import hashlib
import json
from pathlib import Path
import sys

SOURCE = Path(__file__).resolve().parents[2] / 'scenarios' / 'uruguay-decisions.json'
PIN = '58889723c0fa85e5ee8a4c24e3874164bf5b2b79dd51f39537379e48aa86927b'
CUTOFF = '2026-12-11'


def _digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()


def reconstruct(as_of: str) -> dict:
    """List only public records available by the inclusive ISO date."""
    if not isinstance(as_of, str) or date.fromisoformat(as_of).isoformat() != as_of:
        raise ValueError('use YYYY-MM-DD')
    if as_of > CUTOFF:
        raise ValueError('requested date is beyond the evidence snapshot')
    data = json.loads(SOURCE.read_text(encoding='utf-8'))
    if _digest(data) != PIN:
        raise ValueError('decision source table differs from its reviewed version')
    records = [r for r in data if r['available'] <= as_of]
    return {'schema': 'decision-sources/1', 'as_of': as_of, 'records': records,
            'records_sha256': _digest(records),
            'scope': 'Selected public statements by publication date. Missing evidence remains unknown.'}


def check_claim(as_of: str, record_id: str, proposed_kind: str) -> dict:
    """Check a proposed evidence label against the dated source table, without writing."""
    for row in reconstruct(as_of)['records']:
        if row['id'] == record_id:
            return {'id': record_id, 'accepted': proposed_kind == row['kind'],
                    'supported': row['kind'], 'reason': row['note'], 'source': row['url']}
    raise ValueError('no such record at this cutoff')


def reconcile(as_of: str) -> dict:
    """Separate monetary stages, reported outputs, assumptions and unmeasured effects."""
    result = {}
    evidence = reconstruct(as_of)
    for case in ('casupa', 'paso_severino'):
        rows = [r for r in evidence['records'] if r['case'] == case]
        costs = {stage: None for stage in ('planned', 'financing', 'contracted', 'paid')}
        for r in rows:
            if r['kind'] in costs:
                if costs[r['kind']] is not None:
                    raise ValueError(f"multiple {r['kind']} records for {case}: reconcile their scope first")
                costs[r['kind']] = {k: r[k] for k in ('value', 'unit', 'id', 'available')}
        capacity = [r for r in rows if r['metric'] == 'storage_capacity']
        result[case] = {
            'finance': costs,
            'reported_outputs': [r['id'] for r in rows if r['kind'] == 'reported_output'],
            'observations': [r['id'] for r in rows if r['kind'] == 'reported_observation'],
            'forecasts': [r['id'] for r in rows if r['kind'] == 'forecast'],
            'capacity_status': ('REVIEW_REQUIRED' if len({r['value'] for r in capacity}) > 1
                                else 'FORECAST_ONLY' if capacity else 'UNKNOWN'),
            'approval_file': None, 'realized_benefit': None, 'cost_variance': None,
            'next_check': 'Obtain approval, comparable accounts and matched outcome observations.'}
        if {'reserve', 'perimeter'} <= {r['id'] for r in rows}:
            result[case]['chronology'] = (
                'The reserve report predates the perimeter work report and cannot measure its effect.')
    return result


def compare(inflow_m3: int) -> dict:
    """Test a single uncertain inflow on a fictional block over one day."""
    if type(inflow_m3) is not int or not 0 <= inflow_m3 <= 1000:
        raise ValueError('use a whole daily inflow volume from 0 to 1000 m³')
    options = []
    # Synthetic hypotheses. Each tuple gives capacity, daily loss ceiling and review alternative.
    for name, capacity, loss_limit, alternative in (
            ('defer', 80, 20, 'repair'), ('repair', 80, 5, 'expand'), ('expand', 130, 20, 'repair')):
        incoming = 20 + inflow_m3
        spill = max(0, incoming - capacity)
        loss = min(loss_limit, incoming - spill)
        supplied = min(100, incoming - spill - loss)
        closing = incoming - spill - loss - supplied
        options.append(dict(id=name, capacity_m3=capacity, loss_limit_m3=loss_limit,
                            spill_m3=spill, loss_m3=loss, supplied_m3=supplied,
                            closing_m3=closing, unmet_m3=100 - supplied,
                            prediction_date='2026-12-11', review_date='2026-12-12',
                            review_if='Reopen if observed unmet demand exceeds the predicted m³.',
                            corrective_alternative=alternative))
    best = min(r['unmet_m3'] for r in options)
    return {'scope': 'SYNTHETIC_ONLY. No infrastructure, budget or emergency guidance.',
            'assumptions': 'One day. Fill, spill, lose water, supply demand, retain the remainder.',
            'inflow_m3': inflow_m3, 'opening_m3': 20, 'demand_m3': 100,
            'options': options, 'least_unmet': [r['id'] for r in options if r['unmet_m3'] == best]}


def hearing(as_of: str, inflow_m3: int) -> dict:
    """Keep historical evidence and the synthetic counterfactual in separate sections."""
    return {'schema': 'hearing/1', 'evidence': reconstruct(as_of),
            'reconciliation': reconcile(as_of), 'separate_exercise': compare(inflow_m3)}


def main(argv):
    parser = argparse.ArgumentParser(prog='earth.py decision', description=__doc__)
    parser.add_argument('--as-of', default=CUTOFF, help='inclusive public evidence cutoff')
    parser.add_argument('--inflow-m3', type=int, default=40, help='synthetic exercise only')
    parser.add_argument('--check', nargs=2, metavar=('RECORD', 'KIND'))
    args = parser.parse_args(argv)
    try:
        if args.check:
            result = check_claim(args.as_of, *args.check)
        else:
            result = hearing(args.as_of, args.inflow_m3)
        print(json.dumps(result, ensure_ascii=True, indent=2))
        return 0 if result.get('accepted', True) else 1
    except (ValueError, OSError) as exc:
        print(f'REFUSED: {exc}', file=sys.stderr)
        return 2
