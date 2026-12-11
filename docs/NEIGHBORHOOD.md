# Where does the comparison change?

Two readers can run this command from the checkout with Python 3.12+ offline. The exercise uses a fixed synthetic [campaign](../scenarios/campaign-001.json) and a new, separate folder for every run.

```sh
python3 -I tools/block.py run --out runs/neighborhood
python3 -I tools/block.py inspect runs/neighborhood
python3 -I tools/block.py reproduce runs/neighborhood --out runs/second
python3 -I tools/block.py inspect runs/second
```

Open **runs/neighborhood/index.html**. Read across each row to compare kilograms leaving the outlet. Expand a factor for the three grid differences and the reference calculation. Follow the links to each ledger and each exact study input.

**Hypothesis.** Source reduction always lets less mass escape. Keep the capacity fixed at 0.4 kg. Challenge this by changing only the remaining fraction of the incoming load.

```sh
python3 -I tools/block.py run --factors 0.55,0.58,0.60,1.10 --capacity 0.4 --out runs/challenge
python3 -I tools/block.py inspect runs/challenge
```

At 0.55 less escapes under reduction. At 0.60 less escapes under capture. The intervening 0.58 comparison is unresolved across numerical methods. The fourth factor exceeds one and stays in the denominator as invalid. No exact threshold or likelihood follows. This is a conditional result for this one [prescribed-flow boundary](benchmarks/CATCHMENT-001.md). It says nothing about actual stormwater performance or what to build.

Use two to eight distinct, increasing finite factors with at least one in range. The original campaign budget applies. Incomplete runs can retain files for diagnosis. Use `inspect` to verify the seals and reconstruct the page. Preserve the source revision, tool and folder together. Digests bind bytes and do not authenticate an author. A replay reruns the declared grid in a new directory. Compare counts and individual rows before interpreting it.
