"""Protocol-level evidence controls: denominators, reversals, exposure and replay."""
import copy
import math
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from test_network import simple_study
from earth_rehearsal import campaign,resolution,calibration,cohort,study_archive,network_bundle
from earth_rehearsal.network_study import identity,set_quantity
from earth_rehearsal.bundle import BundleError
from earth_rehearsal.network_bundle import _read,_json


def small_campaign():
    return {'format':'earth-rehearsal-campaign-v1','id':'control','base_study':simple_study(flow=0,duration=60),'parameters':[{'id':'factor','path':['source_factor'],'unit':'1'}],'dependence':{'kind':'ONE_AT_A_TIME','description':'Explicit manufactured factor control, no probability interpretation'},'cases':[{'id':'valid','values':{'factor':.5}},{'id':'invalid','values':{'factor':1.1}},{'id':'last','values':{'factor':.8}}],'budget':{'max_attempts':3,'max_seconds':120}}

def small_cohort():
    dev=simple_study(flow=0,duration=60);hold=simple_study(flow=0,duration=120)
    p={'format':'earth-rehearsal-calibration-v1','id':'cohort_control','classification':'wholly_synthetic_known_answer','development':[{'id':'dev','study':dev}],'holdout':[{'id':'hold','study':hold}],'parameters':[{'id':'factor','path':['source_factor'],'unit':'1'}],'candidates':[{'id':'lower','values':{'factor':.25}},{'id':'truth','values':{'factor':.5}},{'id':'higher','values':{'factor':.75}}],'observables':[{'id':'mass','arm':'SOURCE_REDUCTION','kind':'mass','entity':'a','class':'mobile','time':'final','unit':'kg'}],'loss':{'kind':'SUM_SQUARED_ERROR','unit':'kg2','equivalence_absolute':1e-20,'confirmation_max_abs':1e-10},'budget':{'max_candidates':3,'max_seconds':120}}
    def observations(split):
        return {'format':'earth-rehearsal-observations-v1','split':split,'classification':'wholly_synthetic_reference','cases':[{'id':c['id'],'input_study_id':identity(c['study']),'observations':[{'observable':'mass','value':2+.003*.5*c['study']['segments'][0]['duration']['value'],'unit':'kg','quality':'SYNTHETIC_CONTROL'}]} for c in p[split]]}
    return p,observations('development'),observations('holdout')

class CampaignControls(unittest.TestCase):
    def test_invalid_and_budget_samples_stay_in_denominator(self):
        p=small_campaign();p['budget']['max_attempts']=2
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)/'run';s=campaign.run(p,root)
            self.assertEqual(s['counts'],{'SUCCEEDED':1,'INVALID':1,'FAILED':0,'NOT_RUN_BUDGET':1});self.assertEqual(s['denominator'],3)
            self.assertEqual(campaign.inspect(root),s)
            with patch('earth_rehearsal.network_numerical.run_arm',side_effect=AssertionError('solver called')),patch('earth_rehearsal.network_analytic.run_arm',side_effect=AssertionError('reference called')):campaign.inspect(root)
            study_archive.export(root,Path(tmp)/'export','campaign',campaign.inspect);campaign.inspect(Path(tmp)/'export')
    def test_interruption_preserves_first_raw_and_denominator(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)/'run'
            def stop(phase):
                if phase=='after_raw':raise KeyboardInterrupt
            with self.assertRaises(KeyboardInterrupt):campaign.run(small_campaign(),root,checkpoint=stop)
            attempts=_read(root/'attempts.json');self.assertEqual(attempts[0]['status'],'CANCELLED');self.assertEqual(attempts[1]['status'],'NOT_RUN_INTERRUPTION')
            self.assertEqual(len(list((root/'cases/000-valid/raw').glob('*.json'))),1)
            with self.assertRaises(BundleError):campaign.inspect(root)
    def test_forged_summary_fails_even_after_rehash(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)/'run';campaign.run(small_campaign(),root);s=_read(root/'summary.json');s['rows'][0]['escaped_kg']=100;_json(root/'summary.json',s)
            (root/'archive.json').unlink();(root/'complete.json').unlink();study_archive.seal(root,'campaign')
            with self.assertRaisesRegex(BundleError,'summary'):campaign.inspect(root)

    def test_cross_sample_ordering_is_classified_from_the_reference_difference(self):
        p=small_campaign();pairs=[['BASELINE','SOURCE_REDUCTION'],['BASELINE','OUTLET_CAPTURE'],['SOURCE_REDUCTION','OUTLET_CAPTURE']]
        def child(differences,statuses=('ORDER_STABLE_IN_TESTED_GRIDS',)*3):
            rows=[{'method':method,'arm':arm,'refinement':level,'mass_kg':level,'stored_kg':0.0,'unknown_kg':0.0,'escaped_kg':10.0*level+(method=='affine_exponential_reference'),'prevented_source_kg':0.0} for method,levels in (('conservative_euler',(1,2,4)),('affine_exponential_reference',(4,))) for arm in ('BASELINE','SOURCE_REDUCTION','OUTLET_CAPTURE') for level in levels]
            return {'evaluation':{'summaries':rows,'comparisons':[{'arms':arms,'quantity':'escaped_kg','differences':d,'status':status} for arms,d,status in zip(pairs,differences,statuses)]}}
        # Three Euler differences, then the reference difference that decides the sign.
        results={'valid':child([[-1,-1,-1,.2],[.3,.3,.3,.3],[.1,.1,.1,.1]]),
                 'last':child([[.5,.5,.5,-.3],[.3,.3,.3,0.0],[-.1,.1,-.1,-.1]],('ORDER_STABLE_IN_TESTED_GRIDS','ORDER_STABLE_IN_TESTED_GRIDS','UNRESOLVED_NUMERICAL_ORDER'))}
        attempts=[{'id':'valid','status':'SUCCEEDED'},{'id':'invalid','status':'INVALID','reason':'x'},{'id':'last','status':'SUCCEEDED'}]
        s=campaign.summarize(p,attempts,results)
        self.assertEqual(s['counts'],{'SUCCEEDED':2,'INVALID':1,'FAILED':0,'NOT_RUN_BUDGET':0})
        self.assertEqual([(c['arms'],c['status'],[i['sign'] for i in c['cases']]) for c in s['comparisons']],
                         [(pairs[0],'ORDER_REVERSES_ACROSS_SAMPLES',[1,-1]),(pairs[1],'NO_REVERSAL_IN_VALID_SAMPLES',[1,0]),(pairs[2],'UNRESOLVED_NUMERICAL_ORDER',[1,-1])])
        # Only the finest Euler row of each arm is tabulated.
        self.assertEqual([(r['case'],r['arm'],r['escaped_kg']) for r in s['rows']],[(case,arm,40.0) for case in ('valid','last') for arm in ('BASELINE','SOURCE_REDUCTION','OUTLET_CAPTURE')])

class RemapControls(unittest.TestCase):
    def test_remap_rejects_unordered_unsupported_or_miscounted_cells(self):
        valid={'source_edges':[0,.5,1],'target_edges':[0,1],'source_mass_kg':[.25,.75],'profile':'piecewise_constant_cell_average'}
        self.assertEqual(resolution.remap(valid)['target_mass_kg'],[1.0])
        # Thirty-two target cells are the admitted maximum.
        self.assertAlmostEqual(sum(resolution.remap({**valid,'target_edges':[i/32 for i in range(33)]})['target_mass_kg']),1)
        three=[.2,.3,.5]
        for change,message in [({'source_edges':[0,.5,.9]},'identical'),({'source_edges':[0,.5,.5,1],'source_mass_kg':three},'strictly ordered'),({'source_edges':[0,.6,.5,1],'source_mass_kg':three},'strictly ordered'),
                               ({'source_edges':[0],'source_mass_kg':[]},'bounded cell edges'),({'target_edges':[i/33 for i in range(34)]},'bounded cell edges'),({'target_edges':(0,1)},'bounded cell edges'),
                               ({'source_mass_kg':[1.0]},'one source mass'),({'source_mass_kg':(.25,.75)},'one source mass'),({'source_mass_kg':[.25,-.75]},'cell mass'),({'source_mass_kg':[.25,2e6]},'cell mass'),({'profile':'linear'},'profile')]:
            with self.subTest(change=change),self.assertRaisesRegex(ValueError,message):resolution.remap({**valid,**change})
    def test_spatial_gate_needs_strict_decrease_and_a_ratio_within_bound(self):
        p=_read(Path(__file__).resolve().parents[1]/'scenarios/resolution-001.json')
        exact=p['initial_mass_kg']*(1-p['flow_m3_s']*p['duration_s']/p['total_volume_m3'])
        def children(errors):
            # Euler overshoots the cell reference by 0.01/level kg; decoy rows must not be read.
            return [{'evaluation':{'summaries':[{'method':'conservative_euler','arm':arm,'refinement':level,'mass_kg':(exact+error+.01/level if arm=='BASELINE' else 99.0)} for arm in ('BASELINE','SOURCE_REDUCTION') for level in (1,2,4)]+[{'method':'affine_exponential_reference','arm':arm,'refinement':4,'mass_kg':(exact+error if arm=='BASELINE' else 99.0)} for arm in ('SOURCE_REDUCTION','BASELINE')]}} for error in errors]
        s=resolution.summarize(p,children([.4,.2,.1,.05]))
        self.assertEqual(s['status'],'PASSED_MANUFACTURED_REFINEMENT');self.assertAlmostEqual(s['spatial_fine_coarse_ratio'],.125);self.assertEqual(s['spatial_ratio_bound'],.6)
        self.assertEqual([(r['cells'],r['time_refinement']) for r in s['rows']],[(n,level) for n in (1,2,4,8) for level in (1,2,4)])
        row=next(r for r in s['rows'] if r['cells']==2 and r['time_refinement']==2)
        for key,value in [('time_error_kg',.005),('spatial_error_kg',.2),('total_error_kg',.205),('continuous_plug_flow_kg',exact)]:self.assertAlmostEqual(row[key],value)
        # Not decreasing, not strictly decreasing, fine/coarse ratio 0.625 above the 0.6 bound, and no coarse error to compare.
        for errors in ([.4,.2,.25,.05],[.4,.2,.2,.05],[.4,.35,.3,.25],[0.0,0.0,0.0,0.0]):
            with self.subTest(errors=errors):self.assertEqual(resolution.summarize(p,children(errors))['status'],'FAILED_MANUFACTURED_REFINEMENT')
        self.assertEqual(resolution.summarize(p,children([.5,.4,.35,.29]))['status'],'PASSED_MANUFACTURED_REFINEMENT')
    def test_conserved_mass_is_not_profile_accuracy(self):
        p={'source_edges':[0,.25,.5,.75,1],'target_edges':[0,.5,1],'source_mass_kg':[0,.1,.3,.6],'profile':'piecewise_constant_cell_average'}
        r=resolution.remap(p);self.assertLess(abs(r['mass_residual_kg']),1e-15);self.assertAlmostEqual(r['profile_L1_error_kg'],.4)
        p['target_edges']=p['source_edges'];r=resolution.remap(p);self.assertEqual(r['profile_L1_error_kg'],0)
        p['target_edges']=[.1,1]
        with self.assertRaises(ValueError):resolution.remap(p)
    def test_resolution_separates_spatial_and_time_reference(self):
        p=_read(Path(__file__).resolve().parents[1]/'scenarios/resolution-001.json')
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)/'run';s=resolution.run(p,root);self.assertEqual(s['status'],'PASSED_MANUFACTURED_REFINEMENT')
            self.assertLess(s['spatial_fine_coarse_ratio'],.05);self.assertEqual(resolution.inspect(root),s)
            for n in (1,2,4,8):
                rows=[r for r in s['rows'] if r['cells']==n];self.assertEqual(len({r['spatial_error_kg'] for r in rows}),1)
                self.assertLess(rows[-1]['time_error_kg'],rows[0]['time_error_kg'])

class CalibrationControls(unittest.TestCase):
    def test_fit_never_reads_holdout_and_confirmation_locks_fitting(self):
        p,d,h=small_cohort()
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);cohort.freeze(p,d,h,root/'cohort');original_open=Path.open
            def guarded(path,*args,**kwargs):
                if path==root/'cohort/holdout.json':raise AssertionError('fitting read holdout observations')
                return original_open(path,*args,**kwargs)
            with patch.object(Path,'open',guarded):s=calibration.fit(root/'cohort',root/'fit')
            self.assertEqual(s['selected']['id'],'truth');self.assertEqual(calibration.inspect_fit(root/'fit'),s)
            c=calibration.confirm(root/'cohort',root/'fit',root/'confirmation');self.assertEqual(c['status'],'PASSED_FROZEN_SYNTHETIC_CONFIRMATION')
            self.assertTrue((root/'cohort/holdout-access.json').exists())
            with self.assertRaisesRegex(BundleError,'already exposed'):calibration.fit(root/'cohort',root/'forbidden-fit')
            self.assertFalse((root/'forbidden-fit').exists())
            with self.assertRaisesRegex(BundleError,'already exposed'):calibration.confirm(root/'cohort',root/'fit',root/'forbidden-confirm')
            replay=calibration.confirm(root/'cohort',root/'fit',root/'replay',replay=True);self.assertEqual(replay['mode'],'FROZEN_SELECTION_REPLAY')
            self.assertEqual(calibration.inspect_confirmation(root/'replay'),replay)
            reproduced=calibration.reproduce_confirmation(root/'confirmation',root/'portable-replay');self.assertEqual(reproduced['mode'],'FROZEN_SELECTION_REPLAY')
    def test_interruption_after_exposure_before_read_is_consumed(self):
        p,d,h=small_cohort()
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);cohort.freeze(p,d,h,root/'cohort');calibration.fit(root/'cohort',root/'fit')
            def stop(phase):
                if phase=='after_exposure_before_read':raise KeyboardInterrupt
            with self.assertRaises(KeyboardInterrupt):calibration.confirm(root/'cohort',root/'fit',root/'confirmation',checkpoint=stop)
            self.assertTrue((root/'cohort/holdout-access.json').is_file());self.assertFalse((root/'confirmation/holdout.json').exists())
            with self.assertRaises(BundleError):calibration.fit(root/'cohort',root/'newfit')
            self.assertEqual(calibration.confirm(root/'cohort',root/'fit',root/'replay',replay=True)['mode'],'FROZEN_SELECTION_REPLAY')
    def test_changed_holdout_fails_after_durable_exposure(self):
        p,d,h=small_cohort()
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);cohort.freeze(p,d,h,root/'cohort');calibration.fit(root/'cohort',root/'fit');h['cases'][0]['observations'][0]['value']+=1;_json(root/'cohort/holdout.json',h)
            with self.assertRaisesRegex(BundleError,'bytes changed'):calibration.confirm(root/'cohort',root/'fit',root/'confirmation')
            self.assertTrue((root/'cohort/holdout-access.json').exists())
    def test_failed_confirmation_is_retained_not_relabelled(self):
        p,d,h=small_cohort();h['cases'][0]['observations'][0]['value']+=.1
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);cohort.freeze(p,d,h,root/'cohort');calibration.fit(root/'cohort',root/'fit');s=calibration.confirm(root/'cohort',root/'fit',root/'confirmation')
            self.assertEqual(s['status'],'FAILED_FROZEN_SYNTHETIC_CONFIRMATION');self.assertEqual(calibration.inspect_confirmation(root/'confirmation'),s)
    def test_explicit_consumption_retains_old_evidence(self):
        p,d,h=small_cohort()
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);cohort.freeze(p,d,h,root/'old');calibration.fit(root/'old',root/'fit');calibration.confirm(root/'old',root/'fit',root/'confirmation')
            new=copy.deepcopy(p);new['id']='new_cohort';new['development']+=new['holdout'];study=simple_study(flow=0,duration=180);new['holdout']=[{'id':'new_hold','study':study}]
            nd=copy.deepcopy(d);nd['cases']+=h['cases'];nh={'format':h['format'],'split':'holdout','classification':h['classification'],'cases':[{'id':'new_hold','input_study_id':identity(study),'observations':[{'observable':'mass','value':2+.003*.5*180,'unit':'kg','quality':'SYNTHETIC_CONTROL'}]}]}
            cohort.consume(root/'old',new,nd,nh,root/'new');self.assertTrue((root/'new/lineage.json').exists());self.assertEqual(len(cohort.development_only(root/'new')[1]['development']),2)
            self.assertEqual(calibration.fit(root/'new',root/'newfit')['selected']['id'],'truth')

    def test_selection_status_tie_order_and_incomplete_grid(self):
        p,_,_=small_cohort();p['loss']['equivalence_absolute']=.5
        def attempts(*losses):return [{'id':c['id'],'status':'SUCCEEDED','loss_kg2':loss} if loss is not None else {'id':c['id'],'status':'INVALID'} for c,loss in zip(p['candidates'],losses)]
        chosen=calibration.selection(p,attempts(5.0,1.5,1.0))
        # Within the frozen tolerance of the minimum, including its boundary; the first declared candidate is retained.
        self.assertEqual((chosen['status'],chosen['selected']['id'],chosen['equivalent_candidates'],chosen['minimum_loss_kg2'],chosen['candidate_denominator']),('UNRESOLVED_EQUIVALENT_CANDIDATES','truth',['truth','higher'],1.0,3))
        chosen=calibration.selection(p,attempts(5.0,1.6,1.0))
        self.assertEqual((chosen['status'],chosen['selected']['id'],chosen['equivalent_candidates']),('SINGLE_BEST_ON_TESTED_GRID','higher',['higher']))
        chosen=calibration.selection(p,attempts(None,1.6,1.0))
        self.assertEqual((chosen['status'],chosen['selected']['id'],chosen['candidate_denominator']),('UNRESOLVED_INCOMPLETE_GRID','higher',3))
        chosen=calibration.selection(p,attempts(None,None,None))
        self.assertEqual((chosen['status'],chosen['selected'],chosen['minimum_loss_kg2']),('NO_VALID_SELECTION',None,None))
    def test_confirmation_threshold_is_inclusive_and_counts_every_case(self):
        p,_,_=small_cohort();p['loss']['confirmation_max_abs']=.02
        done=[{'id':'hold','status':'SUCCEEDED','residuals':[{'residual_kg':.01},{'residual_kg':-.02}]}]
        s=calibration.confirmation_summary(p,done,False)
        self.assertEqual((s['status'],s['mode'],s['max_absolute_residual_kg'],s['successful_cases'],s['case_denominator'],s['threshold_kg']),('PASSED_FROZEN_SYNTHETIC_CONFIRMATION','FIRST_RECORDED_HOLDOUT_EVALUATION',.02,1,1,.02))
        p['loss']['confirmation_max_abs']=.0199
        self.assertEqual(calibration.confirmation_summary(p,done,True)['status'],'FAILED_FROZEN_SYNTHETIC_CONFIRMATION')
        s=calibration.confirmation_summary(p,[{'id':'hold','status':'FAILED','reason':'x'}],False)
        self.assertEqual((s['status'],s['max_absolute_residual_kg'],s['successful_cases']),('FAILED_FROZEN_SYNTHETIC_CONFIRMATION',None,0))
    def test_residuals_use_the_finest_numerical_grid(self):
        from test_network import evaluated
        from earth_rehearsal.network_layout import Layout
        study=simple_study(duration=600);n,r,_=evaluated(study);p,_,_=small_cohort()
        finest=next(x for x in n if x['arm']=='SOURCE_REDUCTION' and x['refinement']==4)['records'][-1]['state'][Layout(study).at('mass','a','mobile')]
        rows=calibration.residuals(p,{'study':study,'numerical':n},{'observations':[{'value':1.0}]})
        self.assertEqual(rows,[{'observable':'mass','prediction_kg':finest,'synthetic_observation_kg':1.0,'residual_kg':finest-1.0}])
        self.assertNotEqual(finest,next(x for x in n if x['arm']=='SOURCE_REDUCTION' and x['refinement']==1)['records'][-1]['state'][Layout(study).at('mass','a','mobile')])

class ProtocolFalsifiers(unittest.TestCase):
    def reseal(self,root,kind):
        (root/'archive.json').unlink();(root/'complete.json').unlink();study_archive.seal(root,kind)
    def test_completed_campaign_sample_cannot_be_omitted_as_budget(self):
        p=small_campaign()
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)/'campaign';campaign.run(p,root);a=_read(root/'attempts.json')
            a[0]={'id':'valid','status':'NOT_RUN_BUDGET','reason':'forged exhaustion','elapsed_seconds':120}
            _json(root/'attempts.json',a);self.reseal(root,'campaign')
            with self.assertRaises(BundleError):campaign.inspect(root)
    def test_completed_fit_candidate_cannot_be_omitted_as_budget(self):
        p,d,h=small_cohort()
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);cohort.freeze(p,d,h,root/'cohort');calibration.fit(root/'cohort',root/'fit');a=_read(root/'fit/attempts.json')
            a[1]={'id':'truth','status':'NOT_RUN_BUDGET','cases':[],'reason':'forged exhaustion','elapsed_seconds':120}
            _json(root/'fit/attempts.json',a);_json(root/'fit/selection.json',calibration.selection(p,a));self.reseal(root/'fit','calibration-fit')
            with self.assertRaises(BundleError):calibration.inspect_fit(root/'fit')
            with self.assertRaises(BundleError):calibration.confirm(root/'cohort',root/'fit',root/'confirmation')
            self.assertFalse((root/'cohort/holdout-access.json').exists())
    def test_confirmation_requires_original_successful_fit_receipt(self):
        p,d,h=small_cohort()
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);cohort.freeze(p,d,h,root/'cohort');calibration.fit(root/'cohort',root/'fit')
            receipt=next((root/'cohort/fit-attempts').glob('*.json'));value=_read(receipt);value['selection_sha256']='0'*64;_json(receipt,value)
            with self.assertRaisesRegex(BundleError,'original successful'):calibration.confirm(root/'cohort',root/'fit',root/'confirmation')
            self.assertFalse((root/'cohort/holdout-access.json').exists())
    def test_holdout_support_is_not_new_after_metadata_or_parameter_edit(self):
        p,_,_=small_cohort()
        for mode in ('identical','metadata','fitted_value'):
            case=copy.deepcopy(p);case['holdout'][0]['study']=copy.deepcopy(p['development'][0]['study'])
            if mode=='metadata':case['holdout'][0]['study']['source_records'][0]['title']='A different title for the same data'
            if mode=='fitted_value':case['holdout'][0]['study']=set_quantity(case['holdout'][0]['study'],['source_factor'],.3)
            with self.assertRaisesRegex(ValueError,'distinct experimental controls'):cohort.validate_protocol(case)
    def test_csv_cannot_disagree_with_reconstructed_campaign(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)/'campaign';campaign.run(small_campaign(),root)
            path=root/'summary.csv';text=path.read_text();path.write_text(text.replace('0.0','999999',1));self.reseal(root,'campaign')
            with self.assertRaisesRegex(BundleError,'CSV differs'):campaign.inspect(root)
    def test_fit_loss_csv_cannot_disagree_with_retained_candidates(self):
        p,d,h=small_cohort()
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);cohort.freeze(p,d,h,root/'cohort');calibration.fit(root/'cohort',root/'fit')
            path=root/'fit/losses.csv';rows=path.read_text().splitlines();parts=rows[1].split(',');parts[-1]='999999';rows[1]=','.join(parts);path.write_text('\n'.join(rows)+'\n');self.reseal(root/'fit','calibration-fit')
            with self.assertRaisesRegex(BundleError,'CSV differs'):calibration.inspect_fit(root/'fit')
    def test_portable_replay_cannot_be_relabelled_first_confirmation(self):
        p,d,h=small_cohort()
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);cohort.freeze(p,d,h,root/'cohort');calibration.fit(root/'cohort',root/'fit');calibration.confirm(root/'cohort',root/'fit',root/'confirmation');calibration.reproduce_confirmation(root/'confirmation',root/'replay')
            access=_read(root/'replay/access.json');access['replay']=False;_json(root/'replay/access.json',access)
            attempts=_read(root/'replay/attempts.json');summary=calibration.confirmation_summary(p,attempts,False);_json(root/'replay/summary.json',summary)
            (root/'replay/report.html').write_text(calibration.render_confirmation(attempts,summary,reproduction=True));self.reseal(root/'replay','calibration-confirmation')
            with self.assertRaisesRegex(BundleError,'cannot become first'):calibration.inspect_confirmation(root/'replay')
