#!/usr/bin/env python3
"""Generate review and publication views from the sole canonical task ledger."""
from __future__ import annotations
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

VISION_BLOCK = """\
## Earth Rehearsal in one minute

Before a city spends millions on a stormwater tunnel, a sewer upgrade or street trees to cool hot neighbourhoods, someone runs a computer model to predict what it will do. Almost nobody outside that team can check the model: whether it quietly lost water along the way, filled in missing measurements, or would rank the options differently in a wetter year. **Earth Rehearsal is free, open software that lets anyone rehearse such a decision in the open first:** every kilogram of water and pollutant is accounted for, every gap in the data is shown, and the whole study can be re-run on an ordinary laptop without an internet connection.

**Who it is for.** Hydrologists and environmental scientists who want results others can check; engineers at cities and water utilities who want to know whether their models hold up; and reviewers, journalists and residents who would rather verify a claim than trust it.

**What works today.** You can run a study of four years of real daily river flow on the Potomac, with every missing or estimated day disclosed instead of filled in. You can also run synthetic test catchments in which the software reports water and pollutant mass-balance residuals and checks them against declared tolerances, compares interventions side by side, and compares the answers on coarser and finer grids. Every result comes as a sealed folder that anyone can re-open, check and re-run.

**What does not exist yet.** Capture devices that fill up and get emptied over time, a guided workflow for people who do not write Python, records from more rivers and agencies, connections to the standard drainage and water-network simulators, heat and climate studies, and published case studies of real decisions. This roadmap is how we get there.

**How you can help.** Pick a small, clearly described quest on [Tanduna](https://tanduna.com/projects/earth-rehearsal) or GitHub, write the failing test first, and open a pull request. You can also try the software and tell us how long your first study took, reproduce a published result on your own computer, or review a study in your field.

## The next 3 months (8 December 2026 to 1 March 2027)

The quarter runs as six two-week waves. Each one ends with something a user can do that they could not do before. The full list of quests per wave is below, in [`tanduna/quarter-2026-12.json`](tanduna/quarter-2026-12.json) and on [Tanduna](https://tanduna.com/projects/earth-rehearsal/roadmap).

**Month 1 (8 December to 4 January): it runs everywhere, and every captured kilogram has a destination.** A newcomer on Linux, macOS or Windows can check their setup, run the real-river study and report whether their results matched. The frozen time-varying custody experiment becomes working code: flows move between hourly and daily grids without losing a kilogram, every moment a capture device fills up or is emptied is handled exactly and checked by a second, independent calculation (wave 1, *Runs on every laptop, and flows over time keep their books*). Then material taken out of a capture device is followed through transport and sorting to four honest end states, including "destination unknown", and doing nothing, reducing the source and capturing at the outlet run side by side, with hundreds of random storms thrown at the ledger (wave 2, *Captured material is followed to its last stop*).

**Month 2 (5 January to 1 February): evidence you can attack, and a study without Python.** Custody results land in a sealed evidence folder with an offline report that anyone can inspect, attack with forged records, compare with another run and reproduce, even after an interrupted run (wave 3, *Custody evidence you can open, attack and rerun*). A first-time user can then create, check, read and reproduce a study using only commands and offline pages, every error says how to fix it, and the time a first study takes can be measured honestly (wave 4, *A full study without writing Python*).

**Month 3 (2 February to 1 March): more rivers, safe batches, and a v1.0 candidate.** At least four real river records sit in one catalogue and can be compared side by side without pooling, and long batches can be cancelled, bounded and resumed without losing count (wave 5, *More rivers, and long batches that stop safely*). The quarter ends with a v1.0 release candidate, a public reproduction ledger, a corrections process, a citation file and a reviewer checklist that matches what ships (wave 6, *A v1.0 candidate anyone can verify*).

@@ROADMAP_JSON@@
## Measurable 12-month targets (December 2027)

These are deliberately aggressive planning targets, not promises. Each one is measured in public, and a missed target is reported as missed, with its denominator.

| Target | What is true | Measured by | Quarter |
| --- | --- | --- | --- |
| **G1** | Real observations at scale: pinned public records from open-data agencies whose terms permit redistribution, each with raw bytes, quality flags and independent reference arithmetic | ≥50 admitted records from ≥3 agencies | Q1 → Q4 |
| **G2** | External simulators behind one contract: SWMM, EPANET, urban cooling and climate forcing adapters, each verified against the simulator's own reference examples and an independent conservation and custody ledger | 4 adapters, each reproducing ≥1 named in-domain reference example within its declared tolerance; refused examples reported separately with reasons, never counted as reproduced | Q2 → Q3 |
| **G3** | No-code guided rehearsal: a first-time user goes from a public gauge or model file to an inspected, exported, reproducible study without editing Python | median ≤60 minutes over ≥10 real first-time participants | Q1 → Q2 |
| **G4** | Public rehearsal cases of real decision questions (for example combined-sewer-overflow options, pressure management, street trees versus cool roofs), built only from public data, each with a stated evidence tier and no claim beyond it | ≥3 cases, each reviewed by ≥2 qualified independent domain reviewers | Q2 → Q4 |
| **G5** | Independent reproduction: published bundles re-run by people outside the maintainers, on every supported operating system, with every disagreement published | ≥100 logged reproductions on 3 operating systems | Q1 → Q4 |
| **G6** | An open scientific community that owns the platform | ≥25 external contributors with merged PRs, ≥5 domain experts maintaining an adapter or benchmark | Q1 → Q4 |

**What would have to be true.** The conservation, custody and falsifier core never bends: every new domain ships its own ledger and negative controls before its first ranking. External simulators run behind real isolation, so the core stays Python 3.12+ standard library only. Every admitted record has redistribution terms that allow it. Qualified human reviewers and real first-time participants show up; agent reviews never count toward G3, G4 or G5. The core is verified on Windows as well as Linux and macOS (today CI runs only on Linux; macOS was verified by hand for the v0.5 release and Windows has never been verified).

**Permanently out of scope:** physical hardware control, field deployment or execution of interventions, and unverified real-world cleanup, disposal, ecological or health efficacy claims. External simulator adapters are explicitly **in scope** via PRs when they satisfy typed domain, provenance, custody and isolation gates. Hashes bind retained bytes; they do not prove the authenticity of an author who controls all files.

"""

QUARTER_FILE = Path('tanduna') / 'quarter-2026-12.json'
ROADMAP_FILE = Path('tanduna') / 'roadmap.json'
def roadmap_block(root=ROOT):
    """Render the 12-month, 3-year and 5-year roadmap from tanduna/roadmap.json (the Tanduna roadmap source)."""
    road = json.loads((root / ROADMAP_FILE).read_text(encoding='utf-8'))
    def goals(items):
        return ''.join(f'- {g}\n' for g in items) + '\n'
    horizons = {h['label']: h for h in road['horizons']}
    out = ['## Where this is going\n\n', road['vision'] + '\n\n',
           'Generated from [`tanduna/roadmap.json`](tanduna/roadmap.json), the same text Tanduna shows.\n\n',
           '## The next 12 months\n\n', horizons['12 months']['summary'] + '\n\n', goals(horizons['12 months']['goals'])]
    for quarter in road['quarters']:
        out.append(f"### {quarter['label']} ({quarter['status']}): {quarter['theme']}\n\n{quarter['summary']}\n\n")
        out.append(goals(quarter['goals']))
    for label, heading in (('3 years', 'In 3 years (end of 2029)'), ('5 years', 'In 5 years (end of 2031)')):
        out.append(f'## {heading}\n\n' + horizons[label]['summary'] + '\n\n' + goals(horizons[label]['goals']))
    return ''.join(out)

def quarter_block(root=ROOT):
    """Render this quarter's waves and quests from the canonical quarter plan."""
    quarter = json.loads((root / QUARTER_FILE).read_text(encoding='utf-8'))
    published = quarter.get('already_published', {})
    lines = ['## This quarter, wave by wave\n\n',
             'Generated from [`tanduna/quarter-2026-12.json`](tanduna/quarter-2026-12.json) by `python3 tools/render_plan.py`. '
             'Each quest is sized so one focused pull request can finish it; later quests name the earlier ones they build on.\n\n']
    for number, wave in enumerate(quarter['waves'], 1):
        lines.append(f"### Wave {number}: {wave['name']} ({wave['dates']})\n\n{wave['outcome']}\n\n")
        for quest in quarter['quests']:
            if quest['wave'] != wave['id']:
                continue
            after = (' — after ' + ', '.join(f'`{d}`' for d in quest['depends_on'])) if quest['depends_on'] else ''
            lines.append(f"- `{quest['id']}` {quest['title']} (size {quest['size']}; targets {', '.join(quest['ladders_to'])}){after}\n")
        if published.get(wave['id']):
            lines.append('- Also in this wave, published earlier: ' + ', '.join(f'`{q}`' for q in published[wave['id']]) + ' (see `tanduna/quests.json`)\n')
        lines.append('\n')
    return ''.join(lines)

def dumps(value):
    return json.dumps(value, indent=2, ensure_ascii=False) + '\n'

def render(plan, root=ROOT):
    tasks = {t['id']: t for t in plan['tasks']}
    intro = ('Generated from `plan/tasks.json`; edit the canonical ledger, then run '
             '`python3 tools/render_plan.py`. Historical acceptance is preserved in '
             '[lineage](plan/lineage/architecture-foundation-2026-09-07/manifest.json). '
             'A mapped BOX-001 portion does not complete a broader original contract.\n\n')
    task_lines = ['# Earth Rehearsal tasks\n\n', intro,
                  f"{len(tasks)} rows: 27 historical umbrella contracts and {len(tasks)-27} delivery outcomes. "
                  'Umbrellas preserve acceptance; they are not duplicate deliverables. New proposals start PLANNED. '
                  'Implementation, automated checks, runtime evidence, human review and public release are separate evidence levels.\n\n']
    vision_block = VISION_BLOCK.replace('@@ROADMAP_JSON@@\n', roadmap_block(root)) + quarter_block(root) + '## Canonical 28-Wave Research Programme\n\n'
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
    for name,content in render(plan,args.root).items():
        p=args.root/name
        if args.check:
            if not p.exists() or p.read_text()!=content:drift.append(name)
        else:p.write_text(content)
    if drift:print('FAIL: generated view drift: '+', '.join(drift));return 1
    print('PASS: generated views match' if args.check else 'Rendered task, roadmap and publication views');return 0

if __name__=='__main__':raise SystemExit(main())
