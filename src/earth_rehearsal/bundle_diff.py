"""Read-only replay comparison. Verify both manifests before reporting differences."""
import hashlib
import html
import re
import json
import sys

from . import bundle, campaign, network_bundle, observed_bundle, study_archive
from .bundle import BundleError
from .network_bundle import _read


def fingerprint(value):
    raw = json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False)
    return hashlib.sha256(raw.encode()).hexdigest()


def separate(record, names, provenance, path):
    """Separate runtime and lineage fields after verifying the original artifacts."""
    for name in names:
        if name in record:
            provenance[f'{path} / {name}'] = fingerprint(record.pop(name))


def box_html(text):
    """BOX embeds JSON before its keys are sorted for the result file."""
    def normalize(match):
        body = match.group(1)
        if body.lstrip().startswith(('{', '[')):
            return '<pre>' + fingerprint(json.loads(html.unescape(body))) + '</pre>'
        return match.group()
    return re.sub(r'<pre>([^<]*)</pre>', normalize, text)


def synthetic(root, science, provenance, prefix='', *, box=False):
    result = (bundle if box else network_bundle).inspect(root)
    manifest = _read(root / 'manifest.json')
    for name, entry in manifest['files'].items():
        science[prefix + name] = entry['sha256']
    # The two HTML formats embed runtime information. Rebuild from the
    # verified result with fixed runtime labels to compare the scientific view.
    if box:
        from .report import render
        # BOX renders provenance in insertion order but serializes sorted JSON.
        order = ('python_version', 'implementation', 'platform', 'machine',
                 'source_digest', 'threads', 'parent_study_id', 'created_utc', 'elapsed_seconds')
        if set(result['provenance']) != set(order):
            raise BundleError('unsupported BOX provenance')
        result['provenance'] = {k: result['provenance'][k] for k in order}
        if box_html((root / 'report.html').read_text(encoding='utf-8')) != box_html(render(result)):
            raise BundleError('report.html differs from verified BOX results')
    else:
        from .network_report import render
        attempt = _read(root / 'attempt.json')
        separate(attempt, ['id'], provenance, prefix + 'attempt.json')
        science[prefix + 'attempt.json'] = fingerprint(attempt)
    runtime = result['provenance']
    # An override and an explicit copy of its study have different parents.
    # Keep comparing the study, solver, source digest and computed evidence.
    parent = runtime['parent_study_id']
    if parent is not None and (not isinstance(parent, str) or not re.fullmatch('[0-9a-f]{64}', parent)):
        raise BundleError('invalid parent study identity')
    separate(runtime, ('parent_study_id', 'created_utc', 'elapsed_seconds', 'attempt_id', 'machine',
                       'implementation', 'python_version', 'platform'), provenance, prefix + 'result.json')
    science[prefix + 'result.json'] = fingerprint(result)
    runtime.update(python_version='runtime', platform='runtime', machine='runtime')
    science[prefix + 'report.html'] = fingerprint(render(result))
    for name in ('manifest.json', 'complete.json'):
        science.pop(prefix + name, None)


def verified(root):
    if root.is_symlink() or not root.is_dir():
        raise BundleError('expected a local evidence directory')
    science, provenance = {}, {}
    paths = [root / name for name in ('manifest.json', 'archive.json', 'complete.json')]
    if any(p.is_symlink() or (p.exists() and not p.is_file()) for p in paths):
        raise BundleError('expected regular activation and manifest files')
    manifest, archive, complete = paths
    if manifest.exists() == archive.exists() or not complete.exists():
        raise BundleError('expected one manifest and a completion marker')
    if manifest.exists():
        activation = _read(complete)
        if not isinstance(activation, dict) or activation.get('manifest_sha256') != bundle.digest_file(manifest):
            raise BundleError('manifest hash mismatch')
        synthetic(root, science, provenance, box='schema_version' in activation)
        return science, provenance

    header = _read(archive)
    kind = header.get('kind') if isinstance(header, dict) else None
    if kind not in ('campaign', observed_bundle.KIND):
        raise BundleError('supported archives are campaigns and observed daily discharge')
    checked = study_archive.verify(root, kind)
    science.update({k: v['sha256'] for k, v in checked['files'].items()})
    science['archive.json / source_digest'] = checked['source_digest']
    if kind == observed_bundle.KIND:
        observed_bundle.inspect(root)
        for name, fields in [('provenance.json', ('platform', 'machine', 'python', 'parent_study_id')),
                             ('attempt.json', ('id', 'seconds', 'started_utc'))]:
            record = _read(root / name)
            separate(record, fields, provenance, name)
            science[name] = fingerprint(record)
    else:
        campaign.inspect(root)
        attempts = _read(root / 'attempts.json')
        for attempt in attempts:
            if attempt['status'] == 'SUCCEEDED':
                child = attempt['bundle']
                synthetic(root / child, science, provenance, child + '/')
            elif attempt['status'] == 'FAILED':
                # The campaign verifies the child path and hashes. Some failures
                # precede attempt creation. Keep every field except the run UUID.
                # A failed child has no activation marker. Once it has emitted
                # results we cannot independently verify its embedded runtime
                # fields or derived report. Do not compare their raw hashes.
                prefix = attempt['bundle'] + '/'
                if any(prefix + item in science for item in
                       ('result.json', 'trajectories.csv', 'report.html', 'manifest.json')):
                    raise BundleError(f'{prefix}incomplete results after failure; compare fresh runs')
                name = prefix + 'attempt.json'
                if name in science:
                    record = _read(root / name)
                    if (not isinstance(record, dict) or record.get('format') != 'earth-rehearsal-network-attempt-v1'
                            or record.get('study_id') != attempt['study_id']
                            or not re.fullmatch('[0-9a-f]{32}', record.get('id', ''))):
                        raise BundleError('invalid failed attempt identity')
                    separate(record, ['id'], provenance, name)
                    science[name] = fingerprint(record)
            elif attempt['status'] == 'NOT_RUN_BUDGET':
                separate(attempt, ['elapsed_seconds'], provenance, 'attempts.json / ' + attempt['id'])
        science['attempts.json'] = fingerprint(attempts)
    return science, provenance


def differences(left, right):
    for key in sorted(left.keys() | right.keys()):
        if key not in left:
            yield 'right only — ' + key
        elif key not in right:
            yield 'left only — ' + key
        elif left[key] != right[key]:
            yield 'changed — ' + key


def compare(left, right):
    try:
        a, first = verified(left)
        b, second = verified(right)
    except (ValueError, OSError, TypeError, KeyError, OverflowError, RecursionError) as exc:
        print('REFUSED — ' + str(exc), file=sys.stderr)
        return 2
    changes = list(differences(a, b))
    runtime = list(differences(first, second))
    print('Science differs' if changes else 'Science identical')
    for change in changes:
        print('  ' + change)
    print('Provenance differs' if runtime else 'Provenance identical')
    for change in runtime:
        print('  ' + change)
    return int(bool(changes))
