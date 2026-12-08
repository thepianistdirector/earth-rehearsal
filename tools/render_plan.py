#!/usr/bin/env python3
"""Generate review and publication views from the sole canonical task ledger."""
from __future__ import annotations
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

VISION_BLOCK = """\
## 12-Month Vision: Rehearse Every Water and Heat Decision in the Open Before It Is Built

### What changes for the people who use it

Cities, utilities and agencies commit large public budgets to stormwater tunnels, green infrastructure, pipe renewal and heat-mitigation programmes on the strength of model runs that the public, independent scientists and often the decision makers themselves cannot re-run. When a model silently loses mass, fills missing observations, or ranks the options differently at a finer grid or in a wetter year, nobody finds out until after the money is spent.

**Earth Rehearsal exists so that a water or heat decision can be rehearsed in the open first:** every kilogram of water and pollutant and every joule of heat accounted for across tools, every gap in the data visible, every ranking tested against the conditions that could flip it, and the whole study re-runnable by any skeptic on a laptop, offline, for free. The world it is building toward is one where "show me the rehearsal" is a normal question to ask before an environmental intervention is funded, and where the answer can be checked by anyone.

By December 2027 we want this to be ordinary:

- **A hydrologist** types a public gauge ID and, within an hour and without writing Python, holds a reproducible observed-flow study in which every missing, estimated or provisional value is disclosed rather than filled.
- **A city drainage or water engineer** runs an existing SWMM or EPANET model through Earth Rehearsal and learns whether it conserves mass, where custody of captured pollutant ends, and whether the ranking of their options survives storm-regime and resolution changes.
- **A skeptic, reviewer or journalist** downloads any published rehearsal, reproduces it bit-for-bit offline on Linux, macOS or Windows in under ten minutes, and attacks it with falsifiers; every disagreement that holds up becomes a published correction.

### Measurable 12-month targets (December 2027)

These are deliberately aggressive planning targets, not promises. Each one is measured in public, and a missed target is reported as missed, with its denominator.

| Target | What is true | Measured by | Quarter |
| --- | --- | --- | --- |
| **G1** | Real observations at scale: pinned public records from open-data agencies whose terms permit redistribution, each with raw bytes, quality flags and independent reference arithmetic | ≥50 admitted records from ≥3 agencies | Q1 → Q4 |
| **G2** | External simulators behind one contract: SWMM, EPANET, urban cooling and climate forcing adapters, each verified against the simulator's own reference examples and an independent conservation and custody ledger | 4 adapters, each reproducing ≥1 named in-domain reference example within its declared tolerance; refused examples reported separately with reasons, never counted as reproduced | Q2 → Q3 |
| **G3** | No-code guided rehearsal: a first-time user goes from a public gauge or model file to an inspected, exported, reproducible study without editing Python | median ≤60 minutes over ≥10 real first-time participants | Q1 → Q2 |
| **G4** | Public rehearsal cases of real decision questions (for example combined-sewer-overflow options, pressure management, street trees versus cool roofs), built only from public data, each with a stated evidence tier and no claim beyond it | ≥3 cases, each reviewed by ≥2 qualified independent domain reviewers | Q2 → Q4 |
| **G5** | Independent reproduction: published bundles re-run by people outside the maintainers, on every supported operating system, with every disagreement published | ≥100 logged reproductions on 3 operating systems | Q1 → Q4 |
| **G6** | An open scientific community that owns the platform | ≥25 external contributors with merged PRs, ≥5 domain experts maintaining an adapter or benchmark | Q1 → Q4 |

### What would have to be true to hit this

- The conservation, custody and falsifier core never bends: every new domain ships its own ledger and negative controls before its first ranking.
- External simulators run behind real isolation (separate process, pinned binary hash, no network, bounded resources), so the core stays Python 3.12+ standard library only and the test suite never needs the binaries.
- Every admitted record has redistribution terms that allow it; anything else is refused, not mirrored.
- Qualified human reviewers and real first-time participants show up. Agent reviews never count toward G3, G4 or G5, so Tanduna quests, the review kit and the reproduction report must make outside participation cheap.
- The core is verified on Windows as well as Linux and macOS (today CI runs only on Linux; macOS was verified by hand for the v0.5 release and Windows has never been verified).

**Permanently out of scope:** physical hardware control, field deployment or execution of interventions, and unverified real-world cleanup, disposal, ecological or health efficacy claims. External simulator adapters are explicitly **in scope** via PRs when they satisfy typed domain, provenance, custody and isolation gates. Hashes bind retained bytes; they do not prove the authenticity of an author who controls all files.

**First users and contributors:** environmental data scientists, hydrologists and researchers, and Python developers who care about rigorous reproducibility; then the city and utility engineering teams who own the decisions.

## 12-Month Delivery Arc (Planning Targets, Not Promised Dates)

| Quarter | Ships | What a user can do at the end of the quarter | Exit evidence | Waves | Targets |
| --- | --- | --- | --- | --- | --- |
| **Q1** (Dec 2026 – Mar 2027) | `v0.7` → `v1.0` **Auditable rehearsal core** | Run the pinned USGS Potomac observed-flow study; rehearse pulse and step forcing with intermittent finite-capacity servicing and terminal custody, with independent falsifiers (`v0.7`); create, inspect, export and reproduce a study through `earth.py quickstart` and offline HTML without editing Python (`v0.8`); run bounded, recoverable multi-station batches (`v0.9`); download a `v1.0` bundle and reproduce it. | All `v1.0` contract gates in [`docs/V1-CONTRACT.md`](docs/V1-CONTRACT.md), including a real outside reproduction and human domain review; ≥5 admitted observed records; Windows in CI. | `W05`, `W07`, `W09`, `W10`, `W13`, `W20`, `W21`, `W23`–`W27` | G1, G3, G5, G6 |
| **Q2** (Apr – Jun 2027) | `v1.1` → `v1.3` **Simulator adapter SDK: SWMM and EPANET** | Run your own SWMM `.inp` or EPANET network through a typed, sandboxed adapter; get a mass-balance and custody ledger that is checked independently of the simulator's own continuity report; compare paired dry and storm cases; see when a hydraulic claim is refused because it falls outside the adapter's declared domain. | Both adapters reproduce the simulators' reference examples; adversarial isolation tests pass; ≥20 records from ≥2 agencies; first public rehearsal case (combined-sewer overflow) in review; guided workflow timed with real participants. | `W15`, `W16` | G1, G2, G3, G4 |
| **Q3** (Jul – Sep 2027) | `v1.4` → `v1.6` **Heat, climate and coupled custody** | Drive any study with versioned public climate forcing and no hidden interpolation; rehearse urban cooling options with an energy-boundary ledger; inspect coupled water, pollutant and energy tradeoffs side by side, with ranking reversals shown instead of being collapsed into one score. | All four adapters live; second and third public cases in review; ≥50 logged outside reproductions. | `W17`, `W18`, `W19`, `W20` | G2, G4, G5 |
| **Q4** (Oct – Dec 2027) | `v1.7` → `v2.0` **Public rehearsal archive** | Register a falsifiable multi-domain hypothesis; run budget-matched search and sensitivity sweeps; challenge rankings against locked holdout confirmation; browse, download and reproduce reviewed public cases; file a correction that is tracked to resolution. | G1–G6 measured and published, misses included; `v2.0` archive reproducible offline on three operating systems. | `W21`–`W27` (multi-domain) | G1–G6 |

See [`tanduna/quests.json`](tanduna/quests.json) and GitHub issues labeled `quest` for small, well-scoped contributor tasks; each quest names the targets it ladders to (`ladders_to`).

## Canonical 28-Wave Research Programme

"""

def dumps(value):
    return json.dumps(value, indent=2, ensure_ascii=False) + '\n'

def render(plan):
    tasks = {t['id']: t for t in plan['tasks']}
    intro = ('Generated from `plan/tasks.json`; edit the canonical ledger, then run '
             '`python3 tools/render_plan.py`. Historical acceptance is preserved in '
             '[lineage](plan/lineage/architecture-foundation-2026-09-07/manifest.json). '
             'A mapped BOX-001 portion does not complete a broader original contract.\n\n')
    task_lines = ['# Earth Rehearsal tasks\n\n', intro,
                  f"{len(tasks)} rows: 27 historical umbrella contracts and {len(tasks)-27} delivery outcomes. "
                  'Umbrellas preserve acceptance; they are not duplicate deliverables. New proposals start PLANNED. '
                  'Implementation, automated checks, runtime evidence, human review and public release are separate evidence levels.\n\n']
    vision_block = VISION_BLOCK
    road = ['# Earth Rehearsal roadmap\n\n', intro, vision_block, plan['objective']+'\n\n',
            'The 0.1 route is W01 → W02 → W03 → W04 → W05. It depends only on the accepted '
            'foundation, not on unfinished catchment or lifecycle contracts. Later 0.x and long-term waves are '
            'proposed research outcomes, not promised dates or allocated reviewer/compute capacity. '
            'The original nine waves remain intact in lineage.\n\n',
            'Cut maps, adapters, scenario breadth and optimization before independent numerics, conservation, custody or reproduction. '
            'Stop ranking on failed conservation, unsupported fate parameters, unresolved rights, or refinement reversal. '
            'Qualified review is required before real environmental interpretation.\n\n',
            '| Order | Wave | Horizon | Rows | Outcome |\n| --- | --- | --- | ---: | --- |\n']
    for w in plan['waves']:
        road.append(f"| {w['order']} | {w['id']} | {w['targetRelease']} | {len(w['tasks'])} | {w['outcome']} |\n")
        task_lines.append(f"## {w['id']} — {w['title']}\n\n")
        for tid in w['tasks']:
            t=tasks[tid]
            task_lines.append(f"### {tid} — {t['title']}\n\n"
                f"- Status: **{t['status']}**; release: {t['targetRelease']}; basis: {t['basis']}; kind: {t['kind']}.\n"
                f"- Outcome: {t['outcome']}\n- Area: {t['featureArea']}; original/canonical wave: {t['wave']}; publication wave: {t['publicationWave']}.\n"
                f"- Prerequisites: {', '.join(t['dependsOn']) or 'none'}.\n- Acceptance: {t['acceptance']}\n"
                f"- Sources: {', '.join(t['sourceRefs'])}.\n- Evidence needs: {' '.join(t['riskEvidenceNeeds'])}\n"
                f"- Recorded evidence: {json.dumps(t.get('evidence', []), ensure_ascii=False)}.\n\n")
    for w in plan['waves']:
        road.append(f"\n## {w['id']} — {w['title']}\n\nOutcome: {w['outcome']}.\n\n"
            f"Entry dependencies: {', '.join(w['entryDependencies']) or 'none'}. "
            'Original umbrella prerequisites remain separately binding in the task graph.\n\n'
            f"Assigned tasks: {', '.join(w['tasks'])}.\n\nExit evidence: {' '.join(w['exitEvidence'])}\n\n"
            f"Release horizon: {w['targetRelease']}.\n")
    road.append('\n## Publication gate\n\n'+plan['publication']['gate']+'\n\n'+plan['publication']['accessInstructions']+'\n')
    task_lines.append('## Source identity mapping\n\n| Original | Treatment | Successors |\n| --- | --- | --- |\n')
    for m in plan['sourceMappings']:
        task_lines.append(f"| {m['sourceKey']} | {m['treatment']} | {', '.join(m['successorIds'])} |\n")
    export={'format':'earth-rehearsal-publication-v1','notPublished':True,'canonicalContract':plan['contractVersion'],
            'objective':plan['objective'],'limits':plan['limits'],'counts':plan['counts'],
            'publication':plan['publication'],'sources':plan['sources'],'waves':plan['waves'],
            'tasks':plan['tasks'],'sourceMappings':plan['sourceMappings']}
    # Placeholders are conspicuous, not fabricated server IDs. This is never directly submitted.
    ids=plan['publication']['platformMapping']
    def native(tid): return ids.get(tid) or '${TASK_ID:'+tid+'}'
    observed_waves=plan['publication'].get('platformWaveMapping', {})
    template={'projectSlug':plan['project'],'proposalId':plan['publication'].get('targetProposalId') or '${PROPOSAL_ID:EXPANDED_BOX_001_PROGRAMME}',
              'expectedRevision':plan['publication'].get('draftRevision'),'plan':{'optionKey':plan['publication'].get('optionKey'),
                'waves':[{**({'id':observed_waves[w['id']]} if w['id'] in observed_waves else {}),
                          'name':w['title'],'taskIds':[native(t) for t in w['tasks']]} for w in plan['waves']],
                'unassignedTaskIds':[],
                'dependencies':[{'taskId':native(t['id']),'dependsOnTaskIds':[native(d) for d in t['dependsOn']]} for t in plan['tasks']]}}
    task_templates=[]
    for t in plan['tasks']:
        body=(f"Canonical source identity: earth-rehearsal:{t['id']}\n\n"
              f"Outcome: {t['outcome']}\n\nRelease horizon: {t['targetRelease']}. Publication wave: {t['publicationWave']}.\n\n"
              f"Repository evidence level: {t['status']}. This is not a native runner-reviewed completion.\n\n"
              f"Prerequisite source identities: {', '.join(t['dependsOn']) or 'none'}. Resolve native links from the canonical mapping.\n\n"
              f"Source/decision references: {', '.join(t['sourceRefs'])}.\n\nEvidence needs: {' '.join(t['riskEvidenceNeeds'])}\n\n"
              f"Retained evidence: {', '.join(t.get('evidence', [])) or 'none; planned work'}.\n\n"
              "Preparation record only. Bind repository connection, current base, owned paths, commands, reviewers and scope before execution. "
              "No publication, spending, network authority, untrusted model execution, field action or benefit claim follows from this task. "
              "Historical umbrella acceptance remains unchanged; a narrower successor does not complete it.")
        task_templates.append({'canonicalId':t['id'],'arguments':{'projectSlug':plan['project'],'fields':{
            'title':t['id']+' — '+t['title'],'goal':t['outcome'],'body':body,
            'acceptanceCriteria':[t['acceptance']],'repositoryId':None,'baseSha':None,
            'allowedPaths':t.get('ownedPaths',[]),'prohibitedPaths':['.git/','.env','.cache/'],
            'requiredCommands':[],'networkPolicy':'none','secretScope':[],
            'maxExecutionPermissions':[],'expectedArtifactType':'Scoped outcome evidence; see canonical contract'}}})
    instruction=('Generated native task/create and save_draft argument templates, NOT ready to submit. Existing mapped tasks must be updated through supported controls, never recreated from task/create templates. '
                 'Saved IDs and revisions are observations, not a guarantee they remain current; read back before every update. '
                 'Use plan/tanduna-preparation.json for the owner-defined scopes and verification procedures when present; it is a tool-neutral preparation overlay, not a completed-review claim. '
                 'First read all owner-visible tasks, including unpublished drafts, and reuse matching source identities; do not duplicate unseen drafts. '
                 'Only when no target proposal has already been mapped, create a new expanded-programme proposal through the supported workflow, preserving the original discussion proposal in source history. '
                 'Resolve every ${PROPOSAL_ID:...} and ${TASK_ID:...} through supported creation/readback, '
                 'read the current saved draft revision and optionKey, preserve server-issued wave IDs on updates, and obtain required authorization. '
                 'Null repository/base values and empty execution permissions are deliberately unready, not fabricated execution authority. Complete required preparation through the supported workflow before requesting review. '
                 'Save/submit only prepares review; it does not establish accepted publication. Read back public counts/dependencies/status separately.\n')
    if plan['publication'].get('targetProposalId'):
        instruction += ('Current corrected proposal: '+plan['publication']['targetProposalId']+'. Reuse it and its mapped successor tasks and wave IDs. '
                        'Preserve the original discussion and frozen rejected submission. Do not create another proposal or corrected copy unless the supported review workflow requires one after a new actual review.\n')
    return {'TASKS.md':''.join(task_lines),'ROADMAP.md':''.join(road),'plan/publication.json':dumps(export),
            'plan/tanduna-save-draft.template.json':dumps(template),
            'plan/tanduna-tasks.template.json':dumps({'notReadyToSubmit':True,'tasks':task_templates}),
            'plan/PUBLICATION.md':instruction}

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--check',action='store_true');parser.add_argument('--root',type=Path,default=ROOT)
    args=parser.parse_args();plan=json.loads((args.root/'plan/tasks.json').read_text())
    drift=[]
    for name,content in render(plan).items():
        p=args.root/name
        if args.check:
            if not p.exists() or p.read_text()!=content:drift.append(name)
        else:p.write_text(content)
    if drift:print('FAIL: generated view drift: '+', '.join(drift));return 1
    print('PASS: generated views match' if args.check else 'Rendered task, roadmap and publication views');return 0

if __name__=='__main__':raise SystemExit(main())
