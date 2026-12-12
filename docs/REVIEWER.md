# Check an assistant’s reading before editing anything

Try this on a fictional loan notice with Python 3.12+ and fresh output names. Read the [single selected record](../scenarios/reviewer-example.json) first. The digest of the source is the SHA-256 of the UTF-8 note itself.

```sh
python3 -I tools/reviewer.py scenarios/reviewer-example.json 'Was the loan paid?' > idea.json
python3 -I tools/reviewer.py scenarios/reviewer-example.json 'Was financing approved?'
python3 -I tools/reviewer.py scenarios/reviewer-example.json 'Was it planned or paid?'
python3 -I tools/reviewer.py scenarios/reviewer-example.json --suggestion idea.json --note 'Loan approved. Payment unknown.' > change.json
```

Expect **CONFLICT**, **MATCH** and **ABSTAIN**. The final command returns the previous note, proposed text, ID and base revision. No file is edited by the assistant. Shell redirection creates the named files. Keep the question, suggestion and source record together so a reviewer can reconstruct a mistake.

This is a small, inspectable English nearest-example classifier. Its 18 authored training phrases are in [reviewer.py](../src/earth_rehearsal/reviewer.py). It ranks two-word examples by shared words, drops context-only matches and abstains on ties across labels and some negations. It shows the matched example. It learns no facts, has no network or generative model and can misunderstand wording. No accuracy estimate is available. Review even a match. Never treat an accepted note as independent verification.

## Use a selected row without MCP

With the decision and packet modules available, use these commands in a fresh directory at the source root. The first command produces the complete hearing for local inspection. Only the selected row goes into the review packet. Keep the full hearing local.

```sh
python3 -I earth.py decision --as-of 2026-12-11 > local.json
python3 -I tools/packet.py export local.json --ids caf-loan --out selected
python3 -I tools/reviewer.py selected/case.json 'Was the loan paid?' > question.json
python3 -I tools/reviewer.py selected/case.json --suggestion question.json --note 'Loan only. Payment unknown.' > proposed.json
python3 -I tools/packet.py preview selected proposed.json
```

Alternatively, with the offline reader available, render `python3 -I tools/hearing.py local.json --out review.html`. Select the loan and save a single-line review note. Use `--from-hearing review-note.json local.json` in place of `--note 'Loan only. Payment unknown.'`. The assistant checks the cutoff, original table digest, selected row, label and source digest. Use a saved hearing note only on a fresh, unedited selection. After any edit or undo, compare the note with the current record and supply the reconciled text manually with `--note`. Preview the resulting proposal. Only the packet tool can validate its complete history and record acceptance.

After inspecting the preview, substitute its actual digest for DIGEST. Keep the printed new revision for recovery.

```sh
python3 -I tools/packet.py apply selected proposed.json --accept DIGEST --out reviewed
python3 -I tools/packet.py undo reviewed --revision REVISION --out restored
```

Trying the previous suggestion against **reviewed/case.json** should fail. Run the question again on the new revision. An old note has no authority over a new manual change.

Use `earth_rehearsal.reviewer.suggest` and `propose` for local Python calls. Run `python3 -I -m unittest discover -s tests -p test_reviewer.py` for the refusal and recovery checks.
