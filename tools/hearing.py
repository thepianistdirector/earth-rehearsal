"""Render a bounded grid of hearing/1 snapshots as one portable offline file."""
import argparse
from datetime import date
import hashlib
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))


def iso(value):
    result = date.fromisoformat(value)
    if result.isoformat() != value:
        raise ValueError('expected YYYY-MM-DD')
    return result


def checked_volume(n):
    if type(n) is not int or not 0 <= n <= 1_000_000:
        raise ValueError('expected a bounded nonnegative integer volume')
    return n


def restrict(record, fields):
    if not isinstance(record, dict) or set(record) - set(fields.split()):
        raise ValueError('unexpected fields in portable hearing')


def check_balance(study):
    restrict(study, 'scope assumptions inflow_m3 opening_m3 demand_m3 options least_unmet')
    if not isinstance(study.get('assumptions', ''), str):
        raise ValueError('invalid assumptions')
    if not study['scope'].startswith('SYNTHETIC_ONLY') or not 1 <= len(study['options']) <= 10:
        raise ValueError('only bounded synthetic comparisons are supported')
    total = checked_volume(study['inflow_m3']) + checked_volume(study['opening_m3'])
    demand = checked_volume(study['demand_m3'])
    options = {}
    for row in study['options']:
        restrict(row, 'id prediction_date review_date review_if corrective_alternative capacity_m3 '
                      'loss_limit_m3 spill_m3 loss_m3 supplied_m3 closing_m3 unmet_m3')
        if not isinstance(row.get('review_if', ''), str):
            raise ValueError('invalid review condition')
        for key in ('capacity_m3', 'loss_limit_m3'):
            if key in row:
                checked_volume(row[key])
        if (not re.fullmatch('[a-z0-9_-]{1,64}', row['id']) or row['id'] in options
                or iso(row['prediction_date']) >= iso(row['review_date'])):
            raise ValueError('expected distinct proposals and later reviews')
        if not isinstance(row['corrective_alternative'], str) or not row['corrective_alternative'] or row['corrective_alternative'] == row['id']:
            raise ValueError('missing corrective alternative')
        if sum(checked_volume(row[k]) for k in ('spill_m3', 'loss_m3', 'supplied_m3', 'closing_m3')) != total:
            raise ValueError('water balance failed')
        if row['supplied_m3'] + checked_volume(row['unmet_m3']) != demand:
            raise ValueError('demand balance failed')
        # A closed balance alone allows water to bypass the storage limit.
        # Replay the declared stages of the one-day exercise in physical order.
        retained = total - row['spill_m3']
        if 'capacity_m3' in row and retained != min(total, row['capacity_m3']):
            raise ValueError('spill differs from declared capacity')
        if 'loss_limit_m3' in row and row['loss_m3'] != min(retained, row['loss_limit_m3']):
            raise ValueError('loss differs from declared daily limit')
        if 'capacity_m3' in row or 'loss_limit_m3' in row:
            if row['supplied_m3'] != min(demand, retained - row['loss_m3']):
                raise ValueError('supply differs from available water and demand')
        options[row['id']] = row['unmet_m3']
    if [k for k, v in options.items() if v == min(options.values())] != study['least_unmet']:
        raise ValueError('ranking differs from supplied rows')


def render(items):
    if not 1 <= len(items) <= 32:
        raise ValueError('use one to 32 snapshots')
    days, trials, seen = {}, {}, set()
    controls = None
    for item in items:
        evidence, study = item['evidence'], item['separate_exercise']
        if item['schema'] != 'hearing/1' or evidence['schema'] != 'decision-sources/1':
            raise ValueError('expected hearing/1')
        restrict(evidence, 'schema as_of records records_sha256 scope')
        if not isinstance(evidence.get('scope', ''), str):
            raise ValueError('invalid source scope')
        check_balance(study)
        fixed = (study['scope'], study.get('assumptions'), study['opening_m3'], study['demand_m3'],
                 [{key: val for key, val in option.items()
                   if key not in ('spill_m3', 'loss_m3', 'supplied_m3', 'closing_m3', 'unmet_m3')}
                  for option in study['options']])
        if controls is not None and fixed != controls:
            raise ValueError('only inflow may vary in this exercise')
        controls = fixed
        day, flow = evidence['as_of'], study['inflow_m3']
        records = evidence['records']
        if not isinstance(records, list) or len(records) > 100:
            raise ValueError('expected up to 100 dated records')
        if hashlib.sha256(json.dumps(records, sort_keys=True, allow_nan=False).encode()).hexdigest() != evidence['records_sha256']:
            raise ValueError('source table digest mismatch')
        cutoff = iso(day)
        ids = set()
        for row in records:
            restrict(row, 'id case available kind metric value unit note url snapshot_sha256')
            if iso(row['available']) > cutoff:
                raise ValueError('future record at cutoff')
            if not all(isinstance(row[k], str) for k in ('case', 'id', 'metric', 'unit', 'kind', 'note', 'url', 'snapshot_sha256')):
                raise ValueError('invalid source metadata')
            if (not re.fullmatch('[a-z0-9_-]{1,64}', row['id']) or row['id'] in ids
                    or not re.fullmatch('[a-f0-9]{64}', row['snapshot_sha256'])):
                raise ValueError('invalid record ID or snapshot hash')
            ids.add(row['id'])
            if type(row['value']) not in (int, float):
                raise ValueError('expected numeric value')
        if ((day, flow) in seen or days.setdefault(day, evidence) != evidence
                or trials.setdefault(flow, study) != study):
            raise ValueError('duplicate or inconsistent snapshot')
        seen.add((day, flow))
    if len(seen) != len(days) * len(trials):
        raise ValueError('missing comparison at one or more cutoffs')
    # Each cutoff must be exactly the subset visible at that date. A later
    # correction needs a distinct ID and its own date, never an in-place edit.
    latest = days[max(days)]['records']
    for day, evidence in days.items():
        expected = {r['id']: r for r in latest if r['available'] <= day}
        if {r['id']: r for r in evidence['records']} != expected:
            raise ValueError('inconsistent source history across cutoffs')
    payload = json.dumps(dict(days=days, trials=trials), sort_keys=True, allow_nan=False)
    if len(payload) > 2_000_000:
        raise ValueError('report budget exceeded')
    template = Path(__file__).with_name('hearing.html').read_text(encoding='utf-8')
    return template.replace('@@DATA@@', payload.replace('<', r'\u003c'))


def unique(pairs):
    if len(dict(pairs)) != len(pairs):
        raise ValueError('duplicate JSON key')
    return dict(pairs)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('snapshots', type=Path, nargs='*')
    parser.add_argument('--uruguay', action='store_true', help='use the local investment module')
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    try:
        if args.uruguay:
            if args.snapshots:
                raise ValueError('choose local data or explicit input files')
            from earth_rehearsal.investment import hearing
            items = [hearing(day, flow) for day in ('2016-07-04', '2025-12-08', '2026-12-11')
                     for flow in (40, 75, 120)]
        else:
            if len(args.snapshots) > 32:
                raise ValueError('at most 32 snapshots')
            items = []
            for path in args.snapshots:
                with path.open('rb') as stream:
                    raw = stream.read(1_000_001)
                if len(raw) > 1_000_000:
                    raise ValueError('oversize input')
                items.append(json.loads(raw, object_pairs_hook=unique))
        page = render(items)
        with args.out.open('x', encoding='utf-8', newline='\n') as stream:
            stream.write(page)
        print(args.out)
    except ModuleNotFoundError:
        parser.error('use hearing/1 files or a checkout with the investment module')
    except (ValueError, OSError, KeyError, TypeError, AttributeError, OverflowError, RecursionError) as exc:
        parser.error(str(exc))


if __name__ == '__main__':
    main()
