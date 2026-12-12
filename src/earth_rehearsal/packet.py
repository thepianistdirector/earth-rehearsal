"""Versioned, selective decision evidence. Only review notes are editable."""
import copy
from datetime import date
import hashlib
import json
from pathlib import Path
import re

from . import bundle

LIMIT = 1_000_000
FIELDS = {'id', 'case', 'available', 'kind', 'metric', 'value', 'unit', 'note',
          'url', 'snapshot_sha256'}


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, allow_nan=False).encode()).hexdigest()


def load(path):
    def unique(pairs):
        if len(dict(pairs)) != len(pairs):
            raise ValueError('duplicate field')
        return dict(pairs)
    with Path(path).open('rb') as stream:
        data = stream.read(LIMIT + 1)
    if len(data) > LIMIT:
        raise ValueError('review file exceeds byte limit')
    return json.loads(data.decode('utf-8'), object_pairs_hook=unique)


def _text(value):
    if not isinstance(value, str) or (value != "" and not value.isprintable()) or len(value) > 1000:
        raise ValueError('expected one plain text line of at most 1000 characters')
    return value


def _rows(as_of, rows):
    if not isinstance(rows, list) or not 1 <= len(rows) <= 100:
        raise ValueError('select 1 to 100 records')
    cutoff = date.fromisoformat(as_of)
    keys = []
    for row in rows:
        if not isinstance(row, dict) or set(row) != FIELDS:
            raise ValueError('unexpected or missing source fields')
        for field in FIELDS - {'value'}:
            _text(row[field])
        if (not re.fullmatch('[a-z0-9_-]{1,64}', row['id']) or row['id'] in keys
                or type(row['value']) not in (float, int)
                or date.fromisoformat(row['available']) > cutoff
                or not re.fullmatch('[0-9a-f]{64}', row['snapshot_sha256'])):
            raise ValueError('invalid identity, value, date or source hash')
        keys.append(row['id'])
    return keys


def _seal(content):
    return dict(content, revision=digest(content))


def select(source: dict, ids: list) -> dict:
    """Create a new selection without copying unrelated rows, notes or local paths."""
    if (not isinstance(source, dict) or source.get('schema') != 'decision-sources/1'
            or digest(source['records']) != source['records_sha256']):
        raise ValueError('unverified source table')
    keys = _rows(source['as_of'], source['records'])
    if (not isinstance(ids, list) or not ids or not all(i in keys for i in ids)
            or len(set(ids)) != len(ids)):
        raise ValueError('choose distinct available IDs')
    records = [copy.deepcopy(row) for row in source['records'] if row['id'] in ids]
    return _seal(dict(schema='decision-review/1', as_of=source['as_of'], records=records,
                      notes={i: '' for i in ids}, history=[]))


def _validate(case):
    if not isinstance(case, dict) or case.get('schema') != 'decision-review/1':
        raise ValueError('expected decision-review/1')
    keys = _rows(case['as_of'], case['records'])
    if not isinstance(case['history'], list) or len(case['history']) > 64:
        raise ValueError('invalid review length')
    state = _seal(dict(schema=case['schema'], as_of=case['as_of'], records=case['records'],
                       notes={k: '' for k in keys}, history=[]))
    for change in case['history']:
        _check(state, change)
        state = _append(state, change)
    if state != case:
        raise ValueError('review differs from its reconstructed history')


def _check(case, proposal):
    if not isinstance(proposal, dict) or set(proposal) != {'id', 'before', 'after', 'base'}:
        raise ValueError('only a single review note can change')
    key = proposal['id']
    if proposal['base'] != case['revision'] or key not in case['notes']:
        raise ValueError('stale or unknown review target')
    if proposal['before'] != case['notes'][key] or _text(proposal['after']) == proposal['before']:
        raise ValueError('expected current text and a genuine edit')


def preview(case: dict, proposal: dict) -> dict:
    """Show a proposed note and the digest required for explicit local approval."""
    _validate(case)
    _check(case, proposal)
    return dict(proposal, digest=digest(proposal))


def _append(case, proposal):
    return _seal(dict(schema=case['schema'], as_of=case['as_of'], records=case['records'],
                      notes={**case['notes'], proposal['id']: proposal['after']},
                      history=case['history'] + [proposal]))


def accept(case, proposal, approved):
    if preview(case, proposal)['digest'] != approved:
        raise ValueError('approval does not match this preview')
    if len(case['history']) >= 64:
        raise ValueError('review limit reached')
    return copy.deepcopy(_append(case, proposal))


def undo(case, revision):
    _validate(case)
    if not case['history'] or revision != case['revision']:
        raise ValueError('empty history or stale undo')
    prior = case['history'][-1]
    reverse = dict(base=revision, id=prior['id'], before=prior['after'], after=prior['before'])
    return accept(case, reverse, digest(reverse))


def _brief(case):
    lines = ['# Evidence review', '', 'Source statements and human notes are separate.',
             'Verify the source independently before relying on a returned proposal.', '',
             '    As of ' + case['as_of'], '    Revision ' + case['revision']]
    for row in case['records']:
        # Indented code blocks keep untrusted source and reviewer text inert.
        lines.extend(['', '    ' + row['id'] + ' · ' + row['case'] + ' · ' + row['available'],
                      f"    {row['kind']} · {row['metric']} · {row['value']} {row['unit']}",
                      '    ' + row['note'], '    ' + row['url'],
                      '    Review note — ' + case['notes'][row['id']]])
    return '\n'.join(lines) + '\n'


def read(folder):
    folder = Path(folder)
    case = load(folder / 'case.json')
    _validate(case)
    if (folder / 'brief.md').read_bytes() != _brief(case).encode():
        raise ValueError('brief differs from the decision record')
    return case


def write(folder, case, *, source=None):
    _validate(case)
    folder = Path(folder)
    if folder.is_symlink():
        raise ValueError('choose a fresh output directory')
    folder = folder.resolve()
    if source is not None:
        bundle.require_distinct_output(source, folder)
        # Resolve case aliases on the actual filesystem, including ancestors
        # of a destination whose last few components do not yet exist.
        for ancestor in folder.parents:
            if ancestor.exists() and ancestor.samefile(source):
                raise ValueError('output must be outside the source directory')
    key = case['records'][0]['id']
    template = dict(base=case['revision'], id=key, before=case['notes'][key], after=case['notes'][key])
    files = {'case.json': json.dumps(case, indent=2, ensure_ascii=False) + '\n',
             'brief.md': _brief(case), 'proposal.json': json.dumps(template, indent=2) + '\n'}
    if any(len(text.encode()) > LIMIT for text in files.values()):
        raise ValueError('selection too large')
    folder.mkdir(parents=True, exist_ok=False)
    # Publish the read entry point last. Interrupted folders stay unreadable.
    for name in ('brief.md', 'proposal.json', 'case.json'):
        bundle.atomic_write(folder / name, files[name])
