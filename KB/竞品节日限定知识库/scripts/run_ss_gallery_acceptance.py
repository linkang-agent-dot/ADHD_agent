"""Resume an already built/local-tested batch through ordered publish and acceptance."""
import argparse,json,subprocess,sys,os
from pathlib import Path
root=Path('C:/ADHD_agent/KB/竞品节日限定知识库');s=root/'scripts'
ap=argparse.ArgumentParser();ap.add_argument('--evidence-dir',type=Path,required=True);a=ap.parse_args();e=a.evidence_dir
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
assert read(e/'local-steps.json')['result']=='PASS'
cfg=read(e/'batch.json');assert not cfg.get('blocked_by_storage')
if cfg.get('full_regression'):
    assert read(e/'full-local-all-steps.json')['result']=='PASS'
    policy=read(root/'美术资产/网页接库_批验收节奏_20261119.json')
    assert cfg['expected_batches_since_full']==policy['published_batches_since_full_regression']+1
old={v['name'] for v in read(e/'inputs/media-manifest-before.json')['volumes']}
state=read(Path('D:/gamelab_cache/skin_gallery_storage_20261120/active_media_registry/media-volumes.json'))
added={v['name'] for v in state['volumes']}-old
if added:
    landing=read(e/'added-volume-landings.json');assert added=={v['name'] for v in landing['volumes']}
browser_temp=e.resolve()/'browser-temp';browser_temp.mkdir(parents=True,exist_ok=True)
os.environ['TEMP']=os.environ['TMP']=str(browser_temp)
def run(label,path,*args):
    r=subprocess.run([sys.executable,'-X','utf8',str(path),*map(str,args)],capture_output=True,encoding='utf-8',errors='replace')
    (e/(label+'-resume.log')).write_text(r.stdout+'\n'+r.stderr,encoding='utf-8')
    print(json.dumps({'stage':label,'exit_code':r.returncode,'tail':r.stdout[-350:]},ensure_ascii=False),flush=True)
    if r.returncode:raise SystemExit(r.returncode)
if added:run('volume-gate-local',s/'verify_added_gallery_volume_gates.py','--evidence-dir',e)
run('qualified-local',s/'verify_verified_gallery_filter.py','--evidence-dir',e,'--output-dir',e/'verified-scope-local')
if cfg.get('construction_status_verification'):
    run('construction-local',s/'verify_construction_status.py','--evidence-dir',e,'--output-dir',e/'construction-local')
run('publish',s/'publish_metadata_shards.py','--evidence-dir',e)
if added:run('volume-gate-online',s/'verify_added_gallery_volume_gates.py','--evidence-dir',e,'--online')
if cfg.get('full_regression'):
    run('full-online',s/'run_lw_partition_final_regression.py','--evidence-dir',e,'--expected-A',cfg['expected_A'],'--contact-name',cfg['contact_name'],'--subset-verifier',cfg.get('verifier_script','verify_lw_half_explicit_subset.py'),'--reuse-passed-local')
else:
    run('online',s/'run_lw_configured_batch_steps.py','--evidence-dir',e,'--phase','online')
run('qualified-online',s/'verify_verified_gallery_filter.py','--evidence-dir',e,'--output-dir',e/'verified-scope-online','--online')
if cfg.get('construction_status_verification'):
    run('construction-online',s/'verify_construction_status.py','--evidence-dir',e,'--output-dir',e/'construction-online','--online')
run('E-readonly',Path('D:/gamelab_cache/skin_gallery_storage_20261120/check_e_freeze.py'),'--evidence-dir',e,'--phase','after')
run('close',s/'close_lw_configured_batch.py','--evidence-dir',e)
receipt=root/'美术资产'/(cfg['title']+'_线上交付_20261120.json')
run('summary',s/'write_skin_gallery_shift_summary.py','--receipt',receipt)
run('hourly',s/'record_gallery_sprint_status.py','--write-hourly')
print('BATCH_ACCEPTED',str(receipt),flush=True)
