# Does a ranking travel?

Start with the two small fictional hospital access reports. Run offline with Python 3.12+.

```sh
python3 -I tools/transfer.py scenarios/transfer/first.json scenarios/transfer/second.json
```

Both regions request 80 city slots per day. Outer demand changes from 10 to 40. The 30-minute cutoff admits only local trips. Expansion offers 100 city slots. A satellite splits the same 100 slots into 65 city and 35 outer slots. The unchanged option retains 65 city slots.

In the first region expansion covers 80 requests and the satellite covers 75. In the second, the satellite covers 100 and expansion covers 80. Compare both options **inside the second region**. The net change of 20 slots per day hides 15 fewer city requests covered and 35 more outer requests covered. Incremental cost rises by 20 fictional budget units. No weight converts budget or distribution into a recommendation. These are two samples with fixed assumptions, without a probability model or observed health outcome.

Try changing the travel cutoff in just one file to 42 minutes. Expect **WITHHELD**, exit 1 and a request for common inputs. A tied report keeps all leaders without a forced choice. Missing demands or incompatible units withhold the comparison. Incorrect arithmetic, dates or rankings are errors (exit 2). A compatible pair exits 0. The receipt links the input digests and each prediction to its review point and alternative. Keep the original files because a hash alone cannot reconstruct them.

The two reports are outputs of the fictional **synthetic-access/1** model. When the access module is available, reproduce them with `python3 -I tools/access.py --minutes 30 --outer-demand 10` and repeat with 40. Check the independent arithmetic with `python3 -I -m unittest discover -s tests -p test_transfer.py`. The callable entry point is `earth_rehearsal.transfer.assess(original, receiving)`. Only outer demand may vary. No patient, clinical, emergency or location decisions follow.
