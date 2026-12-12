#!/usr/bin/env python3
"""Explore a bounded slice of the synthetic campaign without changing its evidence."""
import argparse
from html import escape
import hashlib
import json
import math
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))

from earth_rehearsal import bundle, campaign, study_archive
from earth_rehearsal.network_bundle import _read

FIXTURE = ROOT / 'scenarios/campaign-001.json'
KIND = 'block-comparison-v1'
DEFAULT = '0.50,0.55,0.58,0.60,0.90'


def protocol(factors, capacity):
    if not 2 <= len(factors) <= 8 or any(type(x) not in (int, float)
                                         or not math.isfinite(x) for x in factors):
        raise ValueError('use 2 to 8 finite source factors')
    if any(a >= b for a, b in zip(factors, factors[1:])):
        raise ValueError('put distinct factors in increasing order')
    if not any(0 <= x <= 1 for x in factors):
        raise ValueError('include at least one factor in [0, 1]')
    if type(capacity) not in (int, float) or not (capacity == 0 or 1e-9 <= capacity <= 1e6):
        raise ValueError('capacity must be 0 or 1e-9 to 1e6 kg')
    p = _read(FIXTURE)
    # The narrative, units and numerical scale below describe this fixture only.
    if hashlib.sha256(json.dumps(p, sort_keys=True).encode()).hexdigest() != (
            '637a00f5b74679c1510df5e53da9baa24d899256e8f259a84d6d8dbd62ea6809'):
        raise ValueError('use the matching campaign-001 fixture for this block')
    p['id'] = 'block-comparison'
    p['dependence'] = {'kind': 'SCENARIO_SET',
                       'description': 'Vary source fraction at one fixed capture capacity. No weights.'}
    p['cases'] = [{'id': f'factor_{i}', 'values': {'prevention': x, 'capacity': capacity}}
                  for i, x in enumerate(factors)]
    return campaign.validate_protocol(p)


def classify(comparison):
    # The evaluator includes three Euler resolutions followed by the reference.
    differences = comparison['differences']
    if comparison['status'] != 'ORDER_STABLE_IN_TESTED_GRIDS':
        return 'Unresolved'
    # The fixture starts empty and supplies 9 kg. Respect the evaluator floor.
    if min(differences) > 9e-9:
        return 'Capture'
    if max(differences) < -9e-9:
        return 'Reduction'
    return 'Unresolved'


def conclusion(points):
    stable = [(x, label) for x, label in points if label in ('Capture', 'Reduction')]
    spans = [f'{a} to {b}' for (a, x), (b, y) in zip(stable, stable[1:]) if x != y]
    if spans:
        return 'Reversal bracket · ' + ', '.join(spans)
    extent = f'{points[0][0]} to {points[-1][0]}'
    if len(stable) < len(points):
        return 'Incomplete comparison · ' + extent
    return 'No reversal at tested points · ' + extent


STYLE = """
*{box-sizing:border-box}body{margin:0;background:#f6f5ee;color:#142f31;font:1rem/1.55 system-ui}
main{max-width:1060px;margin:auto;padding:clamp(16px,4vw,48px)}h1,h2,p{margin:0 0 1rem}
h1{font:normal clamp(2.4rem,6vw,4.8rem)/1.04 Georgia,serif;max-width:18ch}
h2{font:normal 1.65rem Georgia,serif}a{color:#075d61;text-underline-offset:.2em}
header{border-top:5px solid #00675d;padding-top:1rem}small{letter-spacing:.08em;font-weight:bold}
section{border-top:1px solid #99aca5;padding:1.4rem 0}p{max-width:76ch}
aside{background:#133d3e;color:white;padding:1.25rem;margin:1.4rem 0}
aside p{margin:0;color:#dcf4ed}.route{display:flex;gap:.6rem;flex-wrap:wrap;align-items:center}
.route b{background:#d8eae2;padding:.45rem .7rem}.scroll{overflow:auto}
table{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums}
th,td{padding:.65rem;text-align:left;border-bottom:1px solid #c8d2ca}
th{font-size:.91rem}td{white-space:nowrap}td:last-child{white-space:normal}
.warn{background:#ffedc6}summary{cursor:pointer;font-weight:600;padding:.6rem 0}
details{border-bottom:1px solid #c8d2ca}code{overflow-wrap:anywhere}*:focus-visible{outline:3px solid #ae5223}
@media print{body{background:white;font-size:10pt}.scroll{overflow:visible}aside{color:black}aside p{color:black}}
"""


def page(root, p, verified):
    rows, details, points = [], [], []
    records = _read(root / 'attempts.json')
    data = {(r['case'], r['arm']): r for r in verified['rows']}
    for case, record in zip(p['cases'], records, strict=True):
        factor = case['values']['prevention']
        if record['status'] != 'SUCCEEDED':
            status = escape(record['status'])
            rows.append(f'<tr class="warn"><th>{factor}</th><td colspan="4">{status} · '
                        f'{escape(record["reason"])}</td></tr>')
            points.append((factor, status))
            continue
        child = record['bundle']
        result = _read(root / child / 'result.json')
        check = next(c for c in result['evaluation']['comparisons']
                     if c['arms'] == ['SOURCE_REDUCTION', 'OUTLET_CAPTURE'])
        label = classify(check)
        points.append((factor, label))
        values = [data[case['id'], arm] for arm in ('BASELINE', 'SOURCE_REDUCTION', 'OUTLET_CAPTURE')]
        cells = ''.join(f'<td>{v["escaped_kg"]:.6f}</td>' for v in values)
        style = ' class="warn"' if label == 'Unresolved' else ''
        rows.append(f'<tr{style}><th scope="row">{factor}</th>{cells}<td>{label}</td></tr>')
        differences = ', '.join(f'{d:+.9f}' for d in check['differences'])
        capture = values[-1]
        details.append(f'''<details><summary>Factor {factor} · {label}</summary>
<p>Reduction minus capture, in kg, for the coarse, middle, fine and reference calculations in order
<code>{differences}</code>. Negative means less escaped with reduction.</p>
<p>Capture arm at the end of the fine run · {capture["mass_kg"]:.6f} kg in the block,
{capture["stored_kg"]:.6f} kg stored and {capture["unknown_kg"]:.6f} kg at an unknown destination.
Add the escaped quantity above to check the full 9 kg input, allowing for rounding.</p>
<p><a href="evidence/{child}/report.html">Ledgers and methods</a> ·
<a href="evidence/{child}/result.json">Exact result and comparison</a> ·
<a href="evidence/{child}/study.json">Inputs and units</a></p></details>''')
    capacity = p['cases'][0]['values']['capacity']
    title = conclusion(points)
    count = verified['counts']['SUCCEEDED']
    return f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>One block · Earth Rehearsal</title><style>{STYLE}</style>
<main><header><small>EARTH REHEARSAL / SYNTHETIC STUDY</small>
<h1>Which option lets less mass escape?</h1>
<p>Keep the same storm. Reduce the upstream load or capture material just before the outlet.
Only the last arrow counts as escape. These are mixed volumes in a fictional neighborhood.</p>
<div class="route"><b>Headwater</b> → <b>Middle</b> → <b>Outlet</b> → Outside</div></header>
<aside><h2>{title}</h2><p>{count} of {len(records)} attempts succeeded · capacity {capacity} kg.
A bracket joins tested points with opposite, stable results. It gives no exact cutoff or probability.
Unresolved points and missing runs cannot establish an ordering.</p></aside>
<section><h2>Mass leaving the block in 5,400 seconds</h2>
<p>The factor is the fraction of the original load still entering under reduction.
A smaller value means stronger prevention. Read across each row in kilograms.</p>
<div class="scroll" tabindex="0" role="region" aria-label="Comparison by source factor">
<table><thead><tr><th>Factor</th><th>Baseline (kg)</th><th>Reduction (kg)</th>
<th>Capture (kg)</th><th>Less escaped</th></tr></thead><tbody>{''.join(rows)}</tbody></table></div>
<p>Values use the finest Euler grid. The label also checks two coarser grids and an independent reference.
A tie within numerical resolution or disagreement stays unresolved. Other impacts remain separate.</p>
{''.join(details)}</section>
<section><h2>Check the assumptions</h2>
<p>Prescribed flow is 0.1 m³/s for 3,600 s then 0.5 m³/s for 1,800 s. Upstream loading is
0.001 then 0.003 kg/s. The interceptor takes 60% of eligible flux until capacity runs out.
Storage can leak back or transfer to an unknown destination.</p>
<p><a href="evidence/protocol.json">Forcing, parameters and sources</a> ·
<a href="evidence/attempts.json">All attempts</a> · <a href="evidence/summary.csv">Fine grid CSV</a> ·
<a href="evidence/report.html">Campaign</a></p>
<p>Try a different set of remaining fractions in a fresh directory with the matching source.</p>
<code>python3 -I tools/block.py run --factors 0.54,0.56,0.58,0.60,0.62 --capacity {capacity} --out runs/another</code>
</section><footer>A0_KNOWN_ANSWER · Research only. No prediction of flooding, removal, disposal or health effects.
Never use this exercise for infrastructure or emergency decisions.</footer></main></html>'''


def inspect(path):
    header = study_archive.verify(path, KIND)
    if 'block.py.sha256' not in header['files']:
        raise ValueError('missing tool fingerprint')
    source = (path / 'block.py.sha256').read_text().strip()
    if source != bundle.digest_file(Path(__file__)):
        raise ValueError('use the original block tool revision')
    root = path / 'evidence'
    if study_archive.verify(root, 'campaign')['source_digest'] != header['source_digest']:
        raise ValueError('campaign and block source identities differ')
    summary = campaign.inspect(root)
    p = _read(root / 'protocol.json')
    factors = [c['values']['prevention'] for c in p['cases']]
    if len(p['cases']) > 8 or p != protocol(factors, p['cases'][0]['values']['capacity']):
        raise ValueError('inputs differ from the synthetic block protocol')
    for case, attempt in zip(p['cases'], _read(root / 'attempts.json'), strict=True):
        if attempt['status'] == 'INVALID':
            try:
                campaign.case_study(p, case)
            except ValueError as exc:
                if str(exc) != attempt['reason']:
                    raise ValueError('invalid case reason differs from validation') from exc
            else:
                raise ValueError('admitted case reported as invalid')
    if (path / 'index.html').read_bytes() != page(root, p, summary).encode():
        raise ValueError('index.html differs from reconstructed evidence')
    return p


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    run = commands.add_parser('run')
    run.add_argument('--factors', default=DEFAULT, help='2–8 increasing remaining source fractions')
    run.add_argument('--capacity', type=float, default=0.4, help='fixed capture capacity in kg')
    run.add_argument('--out', required=True, type=Path)
    for name in ('inspect', 'reproduce'):
        sub = commands.add_parser(name)
        sub.add_argument('source', type=Path)
        if name == 'reproduce':
            sub.add_argument('--out', required=True, type=Path)
    args = parser.parse_args()
    try:
        if args.command == 'run':
            p = protocol([float(v) for v in args.factors.split(',', 8)], args.capacity)
        else:
            p = inspect(args.source)
            if args.command == 'inspect':
                print('VERIFIED · block report and underlying campaign')
                return 0
            # Use the checked path for creation too. Otherwise mkdir(parents=True)
            # can create a directory inside the evidence before traversing '..'.
            if args.out.is_symlink():
                raise ValueError('choose a fresh output directory')
            args.out = args.out.resolve()
            bundle.require_distinct_output(args.source, args.out)
            for parent in args.out.parents:
                if parent.exists() and parent.samefile(args.source):
                    raise ValueError('output must be outside the source directory')
            study_archive.require_matching_source(study_archive.verify(args.source, KIND))
        target = study_archive.fresh(args.out)
        root = target / 'evidence'
        campaign.run(p, root)
        checked = campaign.inspect(root)
        bundle.atomic_write(target / 'block.py.sha256', bundle.digest_file(Path(__file__)))
        bundle.atomic_write(target / 'index.html', page(root, p, checked))
        study_archive.seal(target, KIND)
        print(f"{checked['counts']} · {target / 'index.html'}")
        return 0
    except (ValueError, OSError, KeyError, TypeError, OverflowError, RecursionError) as exc:
        print(f'REFUSED · {exc}', file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
