# Should we reopen a decision?

Try this entirely fictional example offline with Python 3.12+. It is deliberately separate from public investment records. Every amount, date and interval comes from the editable [block A fixture](../scenarios/fictional-followup.json). Never use this example to infer a real cost or benefit.

```sh
python3 -I tools/followup.py scenarios/fictional-followup.json --as-of 2026-12-11
python3 -I tools/followup.py scenarios/fictional-followup.json --as-of 2026-12-12
python3 -I tools/followup.py scenarios/fictional-followup.json --as-of 2026-12-15
```

The December 11 prediction limits unmet demand to 55 m³ for December 12. At the December 14 review the supplied interval is 58–62 m³. Both bounds miss by 3–7 m³. Reopen the question. Pricing a survey and a model check gives 2 × 5 + 3 × 4 = 22 hypothetical budget units. This is a proposal. No spending is authorized or attributed to a real project.

The ledger keeps the estimate (100), financing (130) and contract (105) separate. On December 12 only a deposit of 60 is known. A final receipt on December 15 brings the cumulative payments to 108. Only then can the exercise compare the total to the estimate. Each receipt is incremental with a distinct ID. If another receipt shares the settlement date, the order is unknown. The exercise shows the sum and withholds the final variance. The basis identifies common works scope and price year. The exercise assumes the supplied final flag and IDs are accurate. It cannot detect two names for the same invoice.

Change a copy of the interval to **[52, 61]**. The result is indeterminate. Change the receiving region or the day and the comparison stays unmatched. Change the price basis of one receipt and the variance stays unknown. A missing interval after review remains visible. These are supplied bounds, with no assumed probability distribution or causal counterfactual.

The Python operation is `earth_rehearsal.followup.audit(case, as_of)`. Its digest covers the available source rows, proposal, common basis, alternative and cutoff. Keep the original inputs for replay. A digest is no guarantee of truth. Check with `python3 -I -m unittest discover -s tests -p test_followup.py`.
