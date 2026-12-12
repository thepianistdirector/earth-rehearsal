"""Bounded local decision queries. No model downloads, network calls or write tools."""
from collections import Counter
from importlib import import_module
import json
import math
import re

LIMIT = 1_000_000


def decode(data):
    def unique(pairs):
        if len(dict(pairs)) != len(pairs):
            raise ValueError('duplicate JSON key')
        return dict(pairs)

    def finite(value):
        result = float(value)
        if not math.isfinite(result):
            raise ValueError('expected finite number')
        return result

    if len(data) > LIMIT:
        raise ValueError('request exceeds one million bytes')
    return json.loads(data.decode('utf-8'), object_pairs_hook=unique,
                      parse_constant=finite, parse_float=finite)


def _terms(text):
    return set(re.findall(r'[^\W_]+', text.casefold())) - {
        'a', 'and', 'an', 'the', 'of', 'for', 'in', 'is', 'to', 'was', 'were', 'it', 'did'}


def ask(question: str, rows: list, suggested_kind: str = '') -> dict:
    """Find a source in selected rows and check a proposed label against that row."""
    if not 1 <= len(rows) <= 100 or not 1 <= len(question) <= 500 or len(suggested_kind) > 60:
        raise ValueError('use 1–100 rows and a short question and label')
    terms = _terms(question)
    documents = []
    seen = set()
    for row in rows:
        fields = ('id', 'case', 'kind', 'unit', 'metric', 'note', 'url', 'available')
        if (not isinstance(row, dict) or any(not isinstance(row.get(k), str) for k in fields)
                or type(row.get('value')) not in (float, int) or row['id'] in seen):
            raise ValueError('expected distinct, typed evidence rows')
        seen.add(row['id'])
        documents.append(_terms(' '.join(row[k] for k in fields if k != 'url')))
    # IDF favors discriminating terms. Return ties rather than silently
    # picking a record by input order. No interpolation between statements.
    frequency = Counter(term for doc in documents for term in doc)
    scores = [math.fsum(math.log1p(len(rows) / frequency[t]) for t in doc & terms)
              for doc in documents]
    best = max(scores)
    if not best:
        return {'status': 'NO_MATCH', 'answer': 'No matching source in the selected rows.'}
    matches = [row for row, score in zip(rows, scores) if score == best]
    if len(matches) != 1:
        return {'status': 'AMBIGUOUS', 'candidates': sorted(r['id'] for r in matches),
                'answer': 'Select one source before proposing a correction.'}
    row = matches[0]
    conflict = bool(suggested_kind and suggested_kind != row['kind'])
    return {'status': 'CONFLICT' if conflict else 'SOURCE_MATCH',
            'answer': f"Selected row {row['id']} records {row['kind']}: {row['value']} {row['unit']}.",
            'source_id': row['id'], 'url': row['url'], 'available': row['available'],
            'proposal': f"Keep the {row['kind']} label and check the original notice." if conflict else None,
            'limits': 'Lexical retrieval from supplied text. No fact authentication or causal inference.'}


def _registry():
    # Only explicit local modules can contribute operations. Each works
    # independently in a checkout where the other domains are absent.
    available = {'evidence.ask': (ask, {'question': 'string', 'rows': 'array',
                                        'suggested_kind?': 'string'})}
    specs = {
        'investment': [
            ('case.reconstruct', 'reconstruct', {'as_of': 'string'}),
            ('options.compare', 'compare', {'inflow_m3': 'integer'}),
            ('outcomes.reconcile', 'reconcile', {'as_of': 'string'}),
            ('case.hearing', 'hearing', {'as_of': 'string', 'inflow_m3': 'integer'}),
            ('evidence.check', 'check_claim', {'as_of': 'string', 'record_id': 'string',
                                              'proposed_kind': 'string'})],
        'regional_access': [('access.compare', 'compare', {'outer_demand': 'integer', 'minutes': 'integer'})],
        'reviewer': [
            ('review.suggest', 'suggest', {'case': 'object', 'question': 'string'}),
            ('review.propose', 'propose', {'case': 'object', 'suggestion': 'object', 'note': 'string'})],
        'followup': [('outcomes.audit', 'audit', {'case': 'object', 'as_of': 'string'})],
        'transfer': [('access.transfer', 'assess', {'original': 'object', 'receiving': 'object'})],
        'packet': [('packet.select', 'select', {'source': 'object', 'ids': 'array'}),
                   ('packet.preview', 'preview', {'case': 'object', 'proposal': 'object'})],
    }
    for name, operations in specs.items():
        path = f'{__package__}.{name}'
        try:
            module = import_module(path)
        except ModuleNotFoundError as exc:
            if exc.name != path:
                raise
            continue
        for key, method, fields in operations:
            available[key] = (getattr(module, method), fields)
    return available


def describe():
    tools = []
    for key, (function, fields) in _registry().items():
        props = {name.rstrip('?'): {'type': kind} for name, kind in fields.items()}
        for name in ('rows', 'ids'):
            if name in props:
                props[name]['items'] = {'type': 'object' if name == 'rows' else 'string'}
        schema = {'type': 'object', 'properties': props, 'additionalProperties': False,
                  'required': [name for name in fields if not name.endswith('?')]}
        tools.append({'name': key, 'description': function.__doc__ or key,
                      'inputSchema': schema, 'annotations': {'readOnlyHint': True,
                      'destructiveHint': False, 'openWorldHint': False}})
    return tools


def call(name, arguments):
    """Run a registered operation with JSON-compatible arguments."""
    registry = _registry()
    if not isinstance(name, str) or name not in registry or not isinstance(arguments, dict):
        raise ValueError('unknown tool or invalid arguments')
    function, fields = registry[name]
    if len(json.dumps(arguments, allow_nan=False).encode()) > LIMIT:
        raise ValueError('argument budget exceeded')
    remaining = set(arguments)
    for key, kind in fields.items():
        field = key.rstrip('?')
        if field not in arguments and key.endswith('?'):
            continue
        if type(arguments.get(field)) is not {'integer': int, 'string': str, 'array': list, 'object': dict}[kind]:
            raise ValueError(f'expected {kind} for {field}')
        remaining.remove(field)
    if remaining:
        raise ValueError('unexpected arguments')
    return function(**arguments)


ERRORS = (ValueError, TypeError, KeyError, AttributeError, OverflowError, RecursionError, OSError)


def application(environ, start_response):
    """WSGI adapter for an explicitly supplied local host. Never binds a port."""
    try:
        path = environ['PATH_INFO']
        if environ['REQUEST_METHOD'] != 'POST' or not path.startswith('/v1/'):
            raise ValueError('POST /v1/OPERATION required')
        length = int(environ['CONTENT_LENGTH'])
        if not 0 < length <= LIMIT:
            raise ValueError('invalid request length')
        raw = environ['wsgi.input'].read(length)
        if len(raw) != length:
            raise ValueError('incomplete request')
        result = call(path[4:], decode(raw))
        status = '200 OK'
    except ERRORS:
        result, status = {'error': 'Request refused. Check operation, fields and bounds.'}, '400 Bad Request'
    body = json.dumps(result, allow_nan=False).encode()
    start_response(status, [('Content-Type', 'application/json'), ('Content-Length', str(len(body)))])
    return [body]


def serve(reader, writer):
    """Serve newline-delimited JSON-RPC over local stdio. No filesystem arguments."""
    ready = False
    initialized = False
    while raw := reader.readline(LIMIT + 1):
        identifier = None
        code = -32700
        try:
            if len(raw) > LIMIT:
                raise ValueError('frame too large')
            req = decode(raw)
            code = -32600
            if not isinstance(req, dict) or req.get('jsonrpc') != '2.0' or not isinstance(req.get('method'), str):
                raise ValueError('invalid request')
            code = -32602
            method = req['method']
            args = req.get('params', {})
            if 'id' not in req:
                if initialized and method == 'notifications/initialized':
                    ready = True
                continue
            if type(req['id']) not in (int, str):
                raise ValueError('invalid request ID')
            identifier = req['id']
            if not isinstance(args, dict):
                raise ValueError('invalid parameters')
            if method == 'initialize' and not initialized:
                versions = ('2025-11-25', '2025-06-18', '2025-03-26', '2024-11-05')
                version = args.get('protocolVersion')
                result = {'protocolVersion': version if version in versions else versions[0],
                          'capabilities': {'tools': {}},
                          'serverInfo': {'name': 'earth-rehearsal-local', 'version': '1.0'}}
                initialized = True
            elif method == 'ping':
                result = {}
            elif ready and method == 'tools/list':
                result = {'tools': [dict(tool, name=tool['name'].replace('.', '_'))
                                    for tool in describe()]}
            elif ready and method == 'tools/call':
                # Advertise portable names while accepting existing dotted clients.
                operations = _registry()
                aliases = {name.replace('.', '_'): name for name in operations}
                name = aliases.get(args.get('name'), args.get('name'))
                if name not in operations:
                    raise ValueError('unknown operation')
                try:
                    value = call(name, args.get('arguments', {}))
                    payload, failed = json.dumps(value, allow_nan=False), False
                except ERRORS:
                    payload, failed = 'Request refused. Check fields and domain limits.', True
                result = {'content': [{'type': 'text', 'text': payload}], 'isError': failed}
            else:
                code = -32601
                raise ValueError('unsupported or uninitialized operation')
            reply = {'result': result}
        except ERRORS:
            reply = {'error': {'code': code, 'message': 'Invalid or unavailable request'}}
        writer.write(json.dumps(dict(reply, id=identifier, jsonrpc='2.0')) + '\n')
        writer.flush()
        if len(raw) > LIMIT:
            return
