# Contributing to Earth Rehearsal

## Start with a discrepancy

Run the [block walkthrough](README.md#rehearse-one-block) twice. If an ordering changes, include the exact source SHA, OS, Python version, input factors with units, attempted and refused counts, expected ordering and observed differences in a focused test or [GitHub issue](https://github.com/thepianistdirector/earth-rehearsal/issues). Keep private machine paths out of evidence. Label automated runs separately.

For implementation work, use the [demo index](ROADMAP.md#demos-and-review-order) and [active briefs](tanduna/active.json). Recheck the [published task](https://tanduna.com/projects/earth-rehearsal/quests), revision, dependencies, allowed paths, line budget, model requirements and claim. Stop on conflict. Existing issue numbers and historical open flags do not establish availability. Check [open PRs](https://github.com/thepianistdirector/earth-rehearsal/pulls) for overlap. A small first test can show a short pulse losing timing while conserving mass (ER-202).

## Workflow & verification

1. Fork or branch from `main`, keeping one bounded outcome per pull request.
2. Write a failing acceptance test or falsifier first and keep it in the PR.
3. Run the exact CI verification suite using Python 3.12+ in isolated mode:

```sh
python3 -I -m unittest discover -s tests -v
python3 tools/validate_plan.py --self-test
python3 tools/render_plan.py --check
python3 tools/manufacture_calibration.py --check
python3 tools/verify_observed_notebook.py
```

4. Try an end-to-end local study if your change touches runtime workflows:

```sh
python3 earth.py observations run --out runs/contribution-obs
python3 earth.py observations inspect runs/contribution-obs
python3 earth.py catchment run --out runs/contribution-catchment
python3 earth.py catchment inspect runs/contribution-catchment
```

## Scientific & repository invariants

- **Real assertions and falsifiers:** Numerical and evaluator tests must falsify representative defects, including conservation-preserving wrong physics and custody omissions. Never relax tolerances to make a failing check pass, hide invalid/failed attempts from denominators, or edit a frozen study in place.
- **Canonical plan & immutable lineage:** `plan/tasks.json` is the canonical 221-row task ledger; after changes to `plan/tasks.json` or `tools/render_plan.py`, run `python3 tools/render_plan.py` and verify `--check` and `validate_plan.py --self-test`. Never alter files under `plan/lineage/`.
- **Core dependency discipline:** Keep `src/earth_rehearsal/` core runnable with the Python 3.12+ standard library. Optional external simulator adapters stay cleanly isolated behind explicit contracts. Any new production dependency requires exact source/version/license, transitive, security, network/resource, and replacement review plus maintainer approval before installation.
- **No secrets or local paths:** Never commit credentials, tokens, or local user home paths; `tools/package_release.py` rejects any packaged file containing them.
- **Scope boundaries:** Physical hardware control, field intervention, and unverified real-world cleanup, disposal, ecological, or health efficacy claims remain permanently out of scope. Qualified human review is required before promoting any real environmental interpretation.
- **License & provenance:** Original contributions must be compatible with [AGPL-3.0-only](LICENSE). Preserve external dataset attributions and terms ([NOTICE](NOTICE), [SOURCES.md](SOURCES.md)); public data are not automatically licensed for redistribution.

## Review and publication

Keep the red and green commands, a refusal case, assumptions and remaining uncertainty in the PR. Agent authors must identify the actual model in `Built-by` and follow [AGENTS.md](AGENTS.md). Require green CI and independent approvals from two other families on the current head. Never count the author's own family.

For OpenAI-authored work the requested model is `gpt-6.3-astra` at high effort or higher. The independent reviewers are Opus 5.5 and Gemini 4 Neon. Check the base branch policy and the live quest requirements separately. A proposed policy change grants no eligibility. Preserve the actual model on earlier work. Keep unresolved work in draft. A merged PR still needs verification against every published condition before closing a quest.

Edit long-term copy in `tanduna/roadmap.json` and proposed demo order in `tanduna/active.json`. Regenerate with `python3 tools/render_plan.py`. Preserve the dated publications and use the research ledger for research status. External adapters need explicit domain, SI units, provenance, isolation and independent ledger checks.
