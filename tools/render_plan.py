#!/usr/bin/env python3
"""Generate review and publication views from the sole canonical task ledger."""
from __future__ import annotations
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

VISION_BLOCK = """\
## Which assumption changes the answer?

[Try the synthetic block](README.md#rehearse-one-block) and [check the mass balance](docs/BLOCK.md). Today the development example compares source reduction with interception on prescribed flows. A change from 50% to 90% remaining load reverses their order. At 58% the numerical checks disagree. The separate Potomac record describes discharge only.

[Choose a demo](#demos-and-review-order) · [Check live claims](https://tanduna.com/projects/earth-rehearsal/quests) · [Read the contract](docs/V1-CONTRACT.md)

Everything below the baseline is a target unless linked to completed evidence. Run the CLI offline with Python 3.12+. Guided studies, time-varying servicing, heat and real decision cases remain open.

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
           'Generated from [`tanduna/roadmap.json`](tanduna/roadmap.json), the proposed public copy.\n\n',
           '## The next 12 months\n\n', horizons['12 months']['summary'] + '\n\n', goals(horizons['12 months']['goals'])]
    for quarter in road['quarters']:
        out.append(f"### {quarter['label']} ({quarter['status']}): {quarter['theme']}\n\n{quarter['summary']}\n\n")
        out.append(goals(quarter['goals']))
    for label, heading in (('3 years', 'In 3 years (end of 2029)'), ('5 years', 'In 5 years (end of 2031)')):
        out.append(f'## {heading}\n\n' + horizons[label]['summary'] + '\n\n' + goals(horizons[label]['goals']))
    return ''.join(out)

def demo_block(root):
    plan = json.loads((root / 'tanduna/active.json').read_text(encoding='utf-8'))
    count = sum(len(demo['quests']) for demo in plan['demos'])
    retired = len(plan['replacements'])
    lines = ['## Demos and review order\n\n',
             'Public snapshot on ' + plan['asOf'] + ' at `' + plan['base'][:8] + '`. '
             f'This snapshot tracks {count} quest briefs and {retired} replacements. '
             'Availability, revisions and claims can change. Check the linked live brief before starting.\n\n',
             'The first six demos follow the quarter cadence. Related waves from separate publications share a demo here. '
             'Adapter references and public cases in the last wave are stretch work grouped with their later milestones. '
             'The proposed trial dates are planning assumptions. Published quest dates, IDs and limits stand. '
             'See [active briefs](tanduna/active.json) for exact checks, paths, commands, line budgets and previous dependencies. '
             'The [research ledger](plan/tasks.json) tracks separate evidence gates.\n\n']
    for demo in plan['demos']:
        lines.append(f"### {demo['title']}\n\n{demo['outcome']}\n\n")
        if trial := demo.get('investment'):
            related = ', '.join(trial['related'])
            lines.extend([
                f"**Proposed investment trial · {trial['title']}** (related work — {related})\n\n",
                f"- Prediction for {trial['proposedOn']} — {trial['prediction']}\n",
                f"- Review on {trial['reviewOn']} — {trial['alternative']}\n",
                f"- First step — {trial['first']}\n- Output — {trial['deliverable']}\n",
                f"- Agent task — {trial['agent']}\n- Acceptance — {trial['test']}\n",
                f"- Boundary — {trial['exclude']}\n",
                "- Run `python3 -I -m unittest discover -s tests -v` and retain the failing and passing checks.\n\n",
            ])
        for q in demo['quests']:
            after = ', '.join(q['after']) or 'no prerequisite'
            before = ', '.join(q['publishedAfter']) or 'none'
            changed = f" (published dependencies — {before})" if q['after'] != q['publishedAfter'] else ''
            url = 'https://tanduna.com/projects/earth-rehearsal/quests/' + q['taskId']
            lines.append(f"- [{q['id']}]({url}) **{q['title']}** · {after}{changed}\n"
                         f"  - {q['first']} {q['exclude']}\n")
        lines.append('\n')
    lines.append('### Replaced work\n\nUse the successor for new work. Older GitHub issues can remain open. '
                 'Only ER-Q07 has a completed adapter contract in the original catalogue. '
                 'That does not establish any working external adapter.\n\n')
    for new in sorted(set(plan['replacements'].values())):
        old = [key for key, value in plan['replacements'].items() if value == new]
        lines.append(f"- {', '.join(old)} → {new}\n")
    return ''.join(lines) + '\n'


def quarter_block(root=ROOT):
    """Render this quarter's waves and quests from the canonical quarter plan."""
    quarter = json.loads((root / QUARTER_FILE).read_text(encoding='utf-8'))
    published = quarter.get('already_published', {})
    lines = ['## Historical quarter publication · 8 December 2026\n\n',
             'Generated from [`tanduna/quarter-2026-12.json`](tanduna/quarter-2026-12.json) by `python3 tools/render_plan.py`. '
             'This earlier six-wave plan is retained for traceability. Use the demo index above for current work.\n\n']
    for number, wave in enumerate(quarter['waves'], 1):
        lines.append(f"### Wave {number}: {wave['name']} ({wave['dates']})\n\n{wave['outcome']}\n\n")
        for quest in quarter['quests']:
            if quest['wave'] != wave['id']:
                continue
            after = (' — after ' + ', '.join(f'`{d}`' for d in quest['depends_on'])) if quest['depends_on'] else ''
            lines.append(f"- `{quest['id']}` {quest['title']} (size {quest['size']}; targets {', '.join(quest['ladders_to'])}){after}\n")
        if published.get(wave['id']):
            lines.append('- Earlier assignments: ' + ', '.join(f'`{q}`' for q in published[wave['id']]) + ' (see `tanduna/quests.json`)\n')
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
    vision_block = VISION_BLOCK.replace('@@ROADMAP_JSON@@\n', roadmap_block(root)) + demo_block(root) + quarter_block(root) + '## Canonical 28-Wave Research Programme\n\n'
    road = ['# Earth Rehearsal roadmap\n\n', vision_block, intro, plan['objective']+'\n\n',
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
