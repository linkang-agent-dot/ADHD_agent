"""Prepare an immutable non-device encode job and collect source-render proof on E."""
import json,shutil,subprocess,hashlib,sys,os,argparse
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
ap=argparse.ArgumentParser();ap.add_argument('--source-input',required=True);ap.add_argument('--source-job',required=True);ap.add_argument('--revision',required=True);ap.add_argument('--allow-running-source',action='store_true');args=ap.parse_args();assert args.revision.replace('_','').isalnum()
R=Path(__file__).resolve().parent;E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');source=E/'原生输入'/args.source_input;dest=E/'导出输入'/args.revision;assert not dest.exists();dest.mkdir(parents=True);(dest/'tools').mkdir()
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for src,name in ((R/'ss_city_encode_worker_01a1f316_20261120.py','encode.py'),(R/'original_gif_codec.py','original_gif_codec.py'),(source/'batch.json','batch.json')):shutil.copyfile(src,dest/name)
shutil.copytree(source/'requests',dest/'requests');shutil.copyfile(shutil.which('ffmpeg'),dest/'tools/ffmpeg.exe')
shutil.copytree(E/'编码依赖_cp310',dest/'wheels')
scope=read(R.parent/'美术资产/主城皮肤_批次_20261119/SS/batch.json');ids=[r['id'] for r in read(source/'batch.json')['runs']];metadata={r['id']:r for r in scope['records'] if r['id'] in ids};assert len(metadata)==10
for r in metadata.values():assert r['configuration']['Image']!='stronghold_dress_up_default' and r['configuration']['InternalId']!='0'
(dest/'metadata.json').write_text(json.dumps(metadata,ensure_ascii=False,indent=2),encoding='utf-8')
job=args.source_job;J=E/'原生作业'/job;J.mkdir(parents=True,exist_ok=True);awm=str(Path.home()/'AppData/Local/awm/bin/awm.exe')
for operation_args,path in ((['status',job,'--json'],J/'job_status.json'),(['verify',job,'--dir',str(source),'--no-git','--json'],J/'source_verify.json')):
 result=json.loads(subprocess.check_output([awm]+operation_args,encoding='utf-8'));path.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
assert (read(J/'job_status.json')['state']=='passed' or args.allow_running_source and read(J/'job_status.json')['state']=='running') and read(J/'source_verify.json')['matches']
(J/'job.log').write_text(subprocess.check_output([awm,'logs',job],encoding='utf-8'),encoding='utf-8')
(dest/'source_job.json').write_text(json.dumps({'job':job,'verify':read(J/'source_verify.json'),'source_input_sha256':sha(source/'input.json'),'source_APK_sha256':read(source/'input.json')['sha256']},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'encode_input':str(dest),'source_job':job,'source_input_matches':True,'source_job_passed':read(J/'job_status.json')['state']=='passed','local_native_output':str(J)},ensure_ascii=False))
