"""Local example-based question classification. A proposal has no write authority."""
from datetime import date
import hashlib
import json
import re

# Short, authored English training examples, independent of the selected evidence.
# Equal lengths give single-word cues equal weight across classes.
EXAMPLES = {
    'paid': ('paid invoice', 'payment made', 'spent money'),
    'financing': ('financing approved', 'credit approved', 'loan authorized'),
    'planned': ('planned cost', 'estimated budget', 'estimate announced'),
    'forecast': ('forecast value', 'projected capacity', 'predicted supply'),
    'reported_output': ('work completed', 'installed equipment', 'built length'),
    'reported_observation': ('observed level', 'measured reserve', 'recorded flow'),
}
CONTEXT = {'loan', 'cost', 'value', 'length', 'capacity', 'reserve', 'supply', 'flow',
           'level', 'money', 'equipment', 'work', 'budget', 'made', 'announced'}
NEGATION = {'neither', 'no', 'not', 'never', 'without', 'unpaid', 't', 'unless', 'except'}


def _hash(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, allow_nan=False).encode()).hexdigest()


def _target(case):
    if (not isinstance(case, dict) or case.get('schema') != 'decision-review/1'
            or case['revision'] != _hash({k: v for k, v in case.items() if k != 'revision'})
            or not isinstance(case['records'], list) or len(case['records']) != 1):
        raise ValueError('select one record with a current revision')
    row = case['records'][0]
    if (not re.fullmatch('[a-z0-9_-]{1,64}', row['id'])
            or not re.fullmatch('[a-f0-9]{64}', row['snapshot_sha256'])
            or set(case['notes']) != {row['id']} or not isinstance(case['notes'][row['id']], str)
            or not re.fullmatch('[a-z_]{1,64}', row['kind'])
            or date.fromisoformat(row['available']) > date.fromisoformat(case['as_of'])):
        raise ValueError('invalid selected record')
    return row


def suggest(case: dict, question: str) -> dict:
    """Compare a proposed interpretation with one selected row. No fact authentication."""
    row = _target(case)
    if not isinstance(question, str) or not 1 <= len(question) <= 500 or not question.isprintable():
        raise ValueError('use a short single-line question')
    terms = set(re.findall('[a-z]+', question.lower()))
    result = dict(schema='suggestion/1', method='nearest-example-v1', base=case['revision'],
                  id=row['id'], question=question, recorded=row['kind'], status='ABSTAIN',
                  suggested=None, matched_terms=[], example=None,
                  limits='Review the original. A label match cannot verify a fact or effect.')
    # Binary word features. Maximize overlap with a two-word example. Equal
    # feature lengths make this equivalent to cosine ranking for one question.
    candidates = []
    for kind, examples in EXAMPLES.items():
        for example in examples:
            overlap = set(example.split()) & terms
            if overlap - CONTEXT:
                candidates.append((len(overlap), kind, example, sorted(overlap)))
    if not candidates or terms & NEGATION:
        return result
    best, kind, example, matched = max(candidates)
    if any(other != kind and count == best for count, other, _, _ in candidates):
        return result
    result.update(suggested=kind, example=example, matched_terms=matched,
                  status='MATCH' if kind == row['kind'] else 'CONFLICT')
    return result


def propose(case: dict, suggestion: dict, note: str = '', receipt=None, source=None) -> dict:
    """Return one review-note proposal for explicit preview. Never accept or write it."""
    row = _target(case)
    if (suggestion != suggest(case, suggestion['question']) or suggestion['status'] == 'ABSTAIN'):
        raise ValueError('repeat the question on this revision or edit the note manually')
    if receipt is not None or source is not None:
        if (note or not isinstance(receipt, dict) or not isinstance(source, dict)
                or source['schema'] != 'decision-sources/1' or source['as_of'] != case['as_of']
                or source['records_sha256'] != _hash(source['records'])
                or [r for r in source['records'] if r['id'] == row['id']] != [row]):
            raise ValueError('check the original dated source and select one correction')
        # A hearing-note/1 binds the source but carries no packet revision.
        # Even a restored packet may have edits made after that note was saved.
        if case['history'] or case['notes'][row['id']]:
            raise ValueError('review prior edits and supply a manual note for this revision')
        note = receipt['review_note']
        if receipt != dict(schema='hearing-note/1', source_id=row['id'], as_of=case['as_of'],
                           snapshot_sha256=row['snapshot_sha256'], kind=row['kind'],
                           records_sha256=source['records_sha256'], review_note=note):
            raise ValueError('review note belongs to a different source or date')
    before = case['notes'][row['id']]
    if (not isinstance(note, str) or not note.strip() or not note.isprintable()
            or len(note) > 500 or note == before):
        raise ValueError('supply a new plain-text correction of at most 500 characters')
    return dict(base=case['revision'], id=row['id'], before=before, after=note)
