# Read the same evidence offline

Use Python 3.12+ to turn one or more local **hearing/1** JSON snapshots into one HTML file. Open the result in a browser with JavaScript enabled. No server, connection, account or MCP client is required. Keep the original files for independent checks. Only share evidence you can redistribute.

```sh
python3 -I tools/hearing.py early.json late.json --out comparison.html
```

In a checkout with the optional investment module, one command prepares all nine combinations for Casupá and Paso Severino. Alternatively generate the two files above with `python3 -I earth.py decision --as-of 2016-07-04 > early.json` and `python3 -I earth.py decision --as-of 2026-12-11 > late.json` in that module’s checkout.

```sh
python3 -I tools/hearing.py --uruguay --out hearing.html
```

1. Set the date to July 4, 2016. Find the USD 100 million estimate. Move to December 11, 2026. Check the competing volume estimates under **Source and limits**. Dates are evidence cutoffs, including the retrieval cutoff for an undated source.
2. Choose the approved loan and try **paid**. Keep a correction, undo it or save the current field as a one-row review JSON file. It includes the source ID, input table digest, evidence label, snapshot digest and date. It carries no authorization. Drafts disappear on navigation between records unless kept. Closing the file clears memory.
3. Under **Change the inflow**, compare 40, 75 and 120 m³. In this separate fictional day the smallest shortfall moves from repair through a tie to expansion. Inspect each balance. The dates in this exercise are independent of the source cutoff. No probability, observed benefit or engineering conclusion follows.

The reader checks the table digest, dates, identities, complete date × inflow grid, fixed assumptions, option balances and minimum shortfall. When a row declares storage capacity, excess water must spill first. A declared daily loss is the smaller of the loss limit and retained water. For rows with either limit, supply meets demand up to the remaining volume. The reader cannot check an omitted limit. It renders the evidence and exercise only. It cannot authenticate a file, verify source bytes, infer causation or validate a model. Inputs must be small local files, at most 32 snapshots, one million bytes each and two million serialized characters in total. Output must be new.

Run `python3 -I -m unittest discover -s tests -p test_hearing.py` for a synthetic fixture, failure controls and overwrite check.
