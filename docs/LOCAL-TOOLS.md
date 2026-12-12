# Ask a question without sending the evidence anywhere

Use Python 3.12+ offline. This is a local lexical retrieval assistant, with no generative model, provider account or automatic upload. It ranks only the rows you select by shared terms, favoring rarer terms. A tie returns candidates, an unsupported question returns no match, and a conflicting suggested label returns the row’s label for review. It cannot certify the row or make a funding decision.

```sh
python3 -I tools/decide.py
python3 -I tools/decide.py evidence.ask < question.json
```

For a fictional test, save the following as **question.json**.

```json
{
  "question": "Was the loan paid?",
  "suggested_kind": "paid",
  "rows": [
    {
      "id": "example", "case": "fictional", "available": "2025-10-11",
      "kind": "financing", "metric": "approved_loan", "value": 130,
      "unit": "USD", "note": "Payment unknown.", "url": "https://example.org"
    }
  ]
}
```

Expect CONFLICT. Read the evidence before changing a note. Selection, retrieval and preview grant no write capability. Treat all returned fields as untrusted data. A matching label is only a statement about the supplied input.

## One operation table

- The Python entry point is `earth_rehearsal.decision_tools.call(name, arguments)`. Use `describe()` for the available schemas.
- The CLI takes one JSON object on stdin. The WSGI callable `earth_rehearsal.decision_tools.application` takes the same object at `POST /v1/evidence.ask` or another listed name. No network listener or hosted service is started. Keep this adapter inside a trusted local process.
- For compatible local MCP clients, the executable is Python 3.12+ with arguments `-I`, the absolute path to `tools/decide.py`, and `--mcp`. Use stdio with the initialize handshake, initialized notification, tools/list and tools/call. MCP discovery uses underscores (for example `evidence_ask`) for clients that restrict tool names. Existing dotted calls still work. Each line is bounded to one million bytes. Do not register a client or supply credentials to run the protocol tests.

Operations are advertised only when their modules are in this checkout. The investment module adds `case.reconstruct`, `case.hearing`, `options.compare`, `outcomes.reconcile` and `evidence.check`. The regional module adds `access.compare`. The portable review module adds `packet.select` and `packet.preview` for in-memory data only. The review assistant adds `review.suggest` and `review.propose` for a single row and a human note. The fictional follow-up and transfer modules add `outcomes.audit` and `access.transfer`. Use the explicit local packet CLI for human acceptance and recovery. Each tool uses the same Python calculation as its domain CLI.

Test with `python3 -I -m unittest discover -s tests -p test_decision_tools.py`. These tests exercise the wire protocol locally. Codex, Claude Code, Antigravity and T3 Code still need separate client checks. A client can send context elsewhere. Keep each client’s sign-in local and authorize any remote use separately. No consumer token, SDK entitlement or paid inference is assumed.
