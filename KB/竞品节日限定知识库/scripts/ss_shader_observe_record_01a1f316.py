"""Record already-viewed native observations and precise remaining blockers; add no qualification."""
import argparse,json,hashlib,shutil,subprocess
from pathlib import Path
from datetime import datetime
from collections import Counter
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316';E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--group',required=True);ap.add_argument('--job',required=True);ap.add_argument('--input',required=True);ap.add_argument('--name',required=True);ap.add_argument('--note',required=True);a=ap.parse_args();assert '/' not in a.name and '\\' not in a.name
regpath=A/'批量原生作业.json';reg=read(regpath);task=reg['jobs'][a.group];source=E/'导出输入'/a.input;O=E/'导出作业'/a.job/'out';status=read(O.parent/'job_status.json');assert status['state']=='passed' and read(O.parent/'source_verify.json')['matches'] and read(source/'source_job.json')['job']==task['native_job'];assert any(r['job']==task['native_job'] and r['dir']=='native' for r in status['inputs'])
awm=str(Path.home()/'AppData/Local/awm/bin/awm.exe')
native_status=json.loads(subprocess.check_output([awm,'status',task['native_job'],'--json'],encoding='utf-8'));native_verify=json.loads(subprocess.check_output([awm,'verify',task['native_job'],'--dir',str(E/'原生输入'/task['native_input']),'--no-git','--json'],encoding='utf-8'));assert native_status['state']=='passed' and native_verify['matches']
receipt=read(O/'device_receipt.json');assert receipt['uninstall']=='Success' and receipt['viewer_present_after'] is False
obs=read(O/'observed.json');D=A/a.name;assert not D.exists();D.mkdir();at=datetime.now().astimezone().isoformat();records=[]
for row in obs['records']:
 r=dict(row,source_native_job=task['native_job'],source_observation_job=a.job,source_native_input=str(E/'原生输入'/task['native_input']),source_observation_input=str(source),original_full_client_equivalence=False)
 if not row.get('error'):
  p=O/row['id']/'observed_original_frames.zip';assert sha(p)==row['archive_sha256'];r.update(original_frame_archive=str(p),probe=str(O/row['id']/'probe.json'))
 records.append(r)
shutil.copyfile(O/'observed_contact.png',D/'原生6秒观测接触表.png')
manifest={'at':at,'group':a.group,'records':records,'ids':[r['id'] for r in records],'dynamic_candidate_ids':obs['dynamic_candidate_ids'],'static_observed_ids':obs['static_observed_ids'],'blocked':obs['blocked'],'qualified_count':0,'new_A_B_C':[0,0,0],'actual_contact_review_note':a.note,'contact_sheet':str(D/'原生6秒观测接触表.png'),'native_job_proofs':{'status':native_status,'verify':native_verify},'device_receipt':str(O/'device_receipt.json'),'device_receipt_sha256':sha(O/'device_receipt.json'),'six_second_observation_only':True,'permanent_static_claimed':False,'no_GIF_synthesized_for_static_frames':True}
(D/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
pointer=read(A/'当前剩余.json');m=read(Path(pointer['manifest']));byid={r['id']:r for r in m['records']}
for row in records:
 assert row['id'] in byid;rec=byid[row['id']];rec['prior_blocker']=rec['blocker'];rec['blocker']='original_6s_RGB_equal_dynamic_unproved' if row.get('all_observed_RGB_frames_equal') else ('original_shader_motion_pending_GIF_review' if row.get('possible_dynamic_candidate') else 'original_shader_observation_failed');rec['original_shader_observation']={'manifest':str(D/'manifest.json'),'sha256':sha(D/'manifest.json'),'result':row,'permanent_static_claimed':False}
nextdir=A/('当前剩余_'+a.name);assert not nextdir.exists();(nextdir/'逐款JSON').mkdir(parents=True)
for rec in m['records']:(nextdir/'逐款JSON'/(rec['id']+'.json')).write_text(json.dumps(rec,ensure_ascii=False,indent=2),encoding='utf-8')
m.update(at=at,counts=dict(Counter(r['blocker'] for r in m['records'])));(nextdir/'manifest.json').write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8');pointer.update(at=at,manifest=str(nextdir/'manifest.json'),sha256=sha(nextdir/'manifest.json'),counts=m['counts']);(A/'当前剩余.json').write_text(json.dumps(pointer,ensure_ascii=False,indent=2),encoding='utf-8')
task.update(observation_job=a.job,observation_input=a.input,observation_manifest=str(D/'manifest.json'),released=True,return_evidence={'native_job':task['native_job'],'receipt':str(O/'device_receipt.json'),'receipt_sha256':sha(O/'device_receipt.json'),'uninstall':'Success','viewer_present_after':False});regpath.write_text(json.dumps(reg,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'manifest':str(D/'manifest.json'),'static_observed_ids':obs['static_observed_ids'],'dynamic_candidate_ids':obs['dynamic_candidate_ids'],'qualified_count':0,'remaining_count':len(m['records'])},ensure_ascii=False))
