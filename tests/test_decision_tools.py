"""Use the same grounded, read-only operation over three interfaces."""
import io
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from earth_rehearsal import decision_tools as api


class ToolTests(unittest.TestCase):
    def setUp(self):
        self.row = {'id': 'notice', 'case': 'demo', 'kind': 'financing', 'value': 130,
                    'unit': 'USD', 'metric': 'approved_loan', 'note': 'Payment unknown.',
                    'url': 'https://example.org', 'available': '2025-10-11'}
        self.args = {'question': 'Was the loan paid?', 'rows': [self.row], 'suggested_kind': 'paid'}

    def test_assistant_rejects_mistaken_label_and_abstains(self):
        result = api.call('evidence.ask', self.args)
        self.assertEqual(result['status'], 'CONFLICT')
        self.assertIn('financing', result['answer'])
        self.assertEqual(result['source_id'], 'notice')
        self.assertEqual(api.call('evidence.ask', dict(self.args, question='fish passage'))['status'],
                         'NO_MATCH')
        tied = dict(self.args, rows=[self.row, dict(self.row, id='other')])
        self.assertEqual(api.call('evidence.ask', tied)['status'], 'AMBIGUOUS')
        for tool in ('packet.apply', 'packet.undo', 'read_file'):
            with self.assertRaises(ValueError):
                api.call(tool, {})
        with self.assertRaises(ValueError):
            api.call('evidence.ask', dict(self.args, path='file'))

    def test_wsgi_and_cli(self):
        data = json.dumps(self.args).encode()
        status = []
        def start(code, headers):
            status.append(code)
        env = {'REQUEST_METHOD': 'POST', 'PATH_INFO': '/v1/evidence.ask',
               'CONTENT_LENGTH': str(len(data)), 'wsgi.input': io.BytesIO(data)}
        result = json.loads(b''.join(api.application(env, start)))
        self.assertEqual(status, ['200 OK'])
        self.assertEqual(result, api.call('evidence.ask', self.args))
        run = subprocess.run([sys.executable, '-I', ROOT / 'tools/decide.py', 'evidence.ask'],
                             input=data, capture_output=True, check=True)
        self.assertEqual(json.loads(run.stdout), result)
        api.application(dict(env, CONTENT_LENGTH='2000000'), start)
        self.assertTrue(status[-1].startswith('400'))

    def test_mcp_handshake_discovery_refusal_and_recovery(self):
        calls = [('initialize', {'protocolVersion': '2025-06-18', 'capabilities': {},
                                 'clientInfo': {'name': 'fixture', 'version': '1'}}),
                 ('notifications/initialized', {}), ('tools/list', {}),
                 ('tools/call', {'name': 'packet.apply', 'arguments': {}}),
                 ('tools/call', {'name': 'evidence.ask', 'arguments': self.args})]
        messages = [dict(jsonrpc='2.0', method=name, params=value,
                         **({} if name.startswith('notifications/') else {'id': i}))
                    for i, (name, value) in enumerate(calls)]
        run = subprocess.run([sys.executable, '-I', ROOT / 'tools/decide.py', '--mcp'],
                             input=''.join(json.dumps(m)+'\n' for m in messages),
                             capture_output=True, text=True, check=True, timeout=10)
        replies = [json.loads(line) for line in run.stdout.splitlines()]
        self.assertEqual([r['id'] for r in replies], [0, 2, 3, 4])
        self.assertTrue(all(t['annotations']['readOnlyHint'] for t in replies[1]['result']['tools']))
        self.assertIn('error', replies[2])
        self.assertEqual(json.loads(replies[3]['result']['content'][0]['text']),
                         api.call('evidence.ask', self.args))

    def test_protocol_errors_do_not_enable_writes(self):
        with self.assertRaises(ValueError):
            api.decode(b'{"x":1,"x":2}')
        with self.assertRaises(ValueError):
            api.decode(b'{"x":NaN}')
        with self.assertRaises(ValueError):
            api.decode(b' ' * 1000001)

    def test_optional_domains_and_malformed_inputs(self):
        import importlib.util
        available = {item['name'] for item in api.describe()}
        for module, names in [('reviewer', ['review.suggest', 'review.propose']),
                              ('followup', ['outcomes.audit']), ('transfer', ['access.transfer'])]:
            installed = importlib.util.find_spec('earth_rehearsal.' + module) is not None
            for name in names:
                self.assertEqual(name in available, installed)
        if 'review.suggest' in available:
            data = json.loads((ROOT / 'scenarios/reviewer-example.json').read_bytes())
            result = api.call('review.suggest', dict(case=data, question='Was the loan paid?'))
            self.assertEqual(result['status'], 'CONFLICT')
            preview = api.call('review.propose', dict(case=data, suggestion=result, note='Check payment.'))
            self.assertEqual(preview['before'], '')
        if 'outcomes.audit' in available:
            case = json.loads((ROOT / 'scenarios/fictional-followup.json').read_bytes())
            self.assertEqual(api.call('outcomes.audit', dict(case=case, as_of='2026-12-15'))['status'],
                             'REOPEN')
        if 'access.transfer' in available:
            path = ROOT / 'scenarios/transfer'
            first, second = [json.loads((path / name).read_bytes()) for name in ('first.json', 'second.json')]
            self.assertEqual(api.call('access.transfer', dict(original=first, receiving=second))['status'],
                             'REVERSED')
            malformed = dict(second, options=['expand', 'satellite', 'defer'])
            data = json.dumps(dict(original=first, receiving=malformed)).encode()
            env = {'REQUEST_METHOD': 'POST', 'PATH_INFO': '/v1/access.transfer',
                   'CONTENT_LENGTH': str(len(data)), 'wsgi.input': io.BytesIO(data)}
            status = []
            api.application(env, lambda code, headers: status.append(code))
            self.assertEqual(status, ['400 Bad Request'])
