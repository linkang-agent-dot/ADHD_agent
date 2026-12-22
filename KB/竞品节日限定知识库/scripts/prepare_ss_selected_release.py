"""Prepare one exact, source-selected SS admission using existing gallery tooling."""
import argparse,json,os,subprocess,sys
from datetime import datetime
from pathlib import Path
from gallery_external_media import sha
from gallery_test_support import load_gallery_payload
from verified_gallery_filter import R,A,S,C,T,read,write

STORE=Path('D:/gamelab_cache/skin_gallery_storage_20261120')

def run(*args):
    result=subprocess.run(list(map(str,args)),capture_output=True,encoding='utf-8',errors='replace');assert result.returncode==0,result.stdout+result.stderr;print(result.stdout[-700:],flush=True)

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--selection',type=Path,required=True);a=ap.parse_args();plan=read(a.selection);title=plan['title'];e=A/('网页验收_'+title+'_20261121');physical=STORE/(title+'_验收')
    assert not e.exists() and not physical.exists()
    data=load_gallery_payload(T);approved={key for group in data['core_progress'] for key in group['verified_ids']};ids=plan['ids'];keys=['State_of_Survival-skin-'+i for i in ids]
    assert len(ids)==len(set(ids)) and not approved&set(keys)
    for source in plan['source_manifests']:assert sha(source['path'])==source['sha256']
    policy=read(A/'网页接库_批验收节奏_20261119.json');counter=policy['published_batches_since_full_regression']+1;full=counter>=3 or datetime.now().astimezone()>=datetime.fromisoformat(policy['next_full_web_regression_due_at'])
    physical.mkdir();[(physical/n).mkdir() for n in ['inputs','contacts','browser-temp']]
    run('cmd.exe','/d','/c','mklink','/J',e,physical);contact=A/'审查接触表/20261121'/title;run('cmd.exe','/d','/c','mklink','/J',contact,physical/'contacts')
    os.environ['TEMP']=os.environ['TMP']=str(physical/'browser-temp')
    matrix=data['core_progress'];ss=next(row for row in matrix if row['game']=='State of Survival' and row['category']=='city')
    cfg={**plan,'evidence_dir':str(e),'game':'State of Survival','key_prefix':'State_of_Survival-skin-','ss_keys':keys,'replacement_ids':[],'expected_replacements':0,'require_frozen_APK':True,'expected_A':sum(row['resource_gif_appearances'] for row in matrix if row['category']=='city')+len(ids),'expected_D':sum(row['resource_gif_appearances'] for row in matrix if row['category']=='city_fx'),'expected_SS_verified':ss['verified_appearances']+len(ids),'expected_SS_verified_configurations':ss['verified_configurations']+len(ids),'expected_batches_since_full':counter,'full_regression':full,'expected_remaining_pending':0,'attach_script':'attach_ss_city_explicit_batch.py','verifier_script':'verify_lw_half_explicit_subset.py','close_script':'close_lw_configured_batch.py','contact_name':'../20261121/'+title+'/首中帧','marker':title+'-current','extra_acceptance_proofs':['verified-scope-local/verification.json','verified-scope-online/verification.json'],'new_media_storage_drive':'D','media_archive_mode':'memory','upload_archive_path':str(STORE/'uploaded_archives'/(title+'-20261121.tar.gz'))}
    write(e/'source-plan.json',cfg);write(e/'construction_records_before.json',data['construction_records']);write(e/'inputs/queue-before.json',read(A/'网页接库_待接队列_20261119.json'))
    tool=Path('C:/ADHD_agent/KB/方法论/tools/gui_sop.py')
    run(sys.executable,'-X','utf8',tool,'begin','--session-id','01a1ef08-691e-78f2-a20e-5c4421016f27','--manifest',e/'gui-evidence.json','--name',title,'--view','half_covers','--view','half_details','--view','half_warnings','--view','half_mobile','--view','half_login')
    run(sys.executable,'-X','utf8',S/'prepare_ss_manifest_union.py','--config',e/'source-plan.json')
    inspection=read(e/'inspection.json');inspection['targets']=list(dict.fromkeys(inspection['targets']+[str(S/'prepare_ss_selected_release.py'),str(S/'ss_inactive_component_evidence.py')]));write(e/'inspection.json',inspection)
    run(sys.executable,'-X','utf8',tool,'check','--manifest',e/'gui-evidence.json','--phase','inspect')
    run(sys.executable,'-X','utf8',S/'attach_ss_city_explicit_batch.py','--evidence-dir',e)
    print(json.dumps({'result':'FROZEN_PREFLIGHT_PASS','evidence_dir':str(e),'new_A':len(ids),'full_regression':full},ensure_ascii=False))

if __name__=='__main__':main()
