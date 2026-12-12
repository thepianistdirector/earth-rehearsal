# Send one disputed row for review

With Python 3.12+, start from a local `decision-sources/1` table or a JSON hearing containing that table under `evidence`. When the decision CLI is present, produce it with `python3 -I earth.py decision --as-of 2025-12-08 > hearing.json`. The packet tool is independent of that producer. To try the complete flow with tiny generated inputs, run `python3 -I -m unittest discover -s tests -p test_packet.py`.

```sh
python3 -I tools/packet.py export hearing.json --ids caf-loan --out runs/loan
```

Read **brief.md** and **case.json** before sharing. They contain the selected row, its source and revision. The export omits the other records, existing discussions and machine paths. Review the selected content yourself. This tool does no automatic redaction, upload or inference.

A second reader or an offline agent can copy **proposal.json** to **edit.json** and set only the `after` text, for example “This is approved financing. Request a separate disbursement record.” An untouched template is inert. To request deletion of a nonempty note, explicitly clear its `after` text and inspect the preview. Return that file alone. Keep the original packet under your control.

```sh
python3 -I tools/packet.py preview runs/loan edit.json
python3 -I tools/packet.py apply runs/loan edit.json --accept PREVIEW_DIGEST --out runs/reviewed
python3 -I tools/packet.py undo runs/reviewed --revision REVIEWED_REVISION --out runs/recovered
```

Substitute the digest from the preview after reading both versions. Use the revision printed by apply for undo. These are content checks, never credentials or proof of authorship. Apply and undo are local, explicit decisions. No external agent receives a write endpoint. A correction adds a note. It cannot rewrite the agency record.

If you made a manual correction first, preview the returned proposal against the latest folder. A stale proposal fails. Keep the manual text and ask for a revised proposal against that revision. Undo records an inverse edit in another fresh directory. Keep previous folders for recovery even after reaching the 64-edit limit. The editable proposal is separate from the verified brief.
