"""Stage locally preserved original frames when AWM has expired its old input job."""
import argparse,json,hashlib,shutil,os
from pathlib import Path
from datetime import datetime
ap=argparse.ArgumentParser();ap.add_argument('--id',required=True);ap.add_argument('--native-job',required=True);ap.add_argument('--encode-input',type=Path,required=True);a=ap.parse_args()
E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120');assert a.encode_input.resolve().is_relative_to((E/'导出输入').resolve());N=E/'原生作业'/a.native_job
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
status=read(N/'job_status.json');verify=read(N/'source_verify.json');assert status['state']=='passed' and verify['matches'] and status['id']==a.native_job
source=N/'out';receipt=read(source/'receipt.json');assert receipt['uninstall']=='Success' and not receipt['viewer_present_after'];assert next(r for r in receipt['runs'] if r['id']==a.id)['captured']
dest=a.encode_input/'native/out';assert not (a.encode_input/'local_source_recovery.json').exists();dest.mkdir(parents=True,exist_ok=True)
assert all(p.name in (a.id,'receipt.json') for p in dest.iterdir())
def clone(src,dst):
 src,dst=Path(src),Path(dst)
 if dst.exists():assert sha(src)==sha(dst);return
 if src.resolve().drive.lower()==dst.resolve().drive.lower():os.link(src,dst)
 else:shutil.copyfile(src,dst)
shutil.copytree(source/a.id,dest/a.id,copy_function=clone,dirs_exist_ok=True);clone(source/'receipt.json',dest/'receipt.json')
proof={'at':datetime.now().astimezone().isoformat(),'id':a.id,'original_native_job':a.native_job,'current_service_input_error':'bad-input HTTP409 does not exist or cleaned up; no new job was created','archived_original_status':str(N/'job_status.json'),'archived_original_status_sha256':sha(N/'job_status.json'),'archived_original_verify':str(N/'source_verify.json'),'archived_original_verify_sha256':sha(N/'source_verify.json'),'original_native_input_fingerprint':status['fingerprint'],'receipt_sha256':sha(dest/'receipt.json'),'copied_files':{str(p.relative_to(dest)):sha(p) for p in dest.rglob('*') if p.is_file()},'source_pixels_or_timing_changed':False,'new_capture':False,'new_qualification_count':0}
for rel,digest in proof['copied_files'].items():assert sha(source/rel)==digest
(a.encode_input/'local_source_recovery.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'input':str(a.encode_input),'files':len(proof['copied_files']),'new_capture':False},ensure_ascii=False))
