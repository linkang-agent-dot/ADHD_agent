"""Freeze own postprocess input and bind it to one immutable native job."""
import argparse,hashlib,json,shutil,subprocess
from pathlib import Path
R=Path(__file__).resolve().parent.parent;E=Path('E:/CompetitorRender/LWNova_01a1f316_20261120')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--source-input',required=True);ap.add_argument('--job',required=True);ap.add_argument('--revision',required=True);a=ap.parse_args();assert a.revision.replace('_','').isalnum()
source=E/'原生输入'/a.source_input;out=E/'导出输入'/a.revision;assert not out.exists()
awm=str(Path.home()/'AppData/Local/awm/bin/awm.exe');j=E/'原生作业'/a.job;j.mkdir(parents=True,exist_ok=True)
for operation,name in [(['status',a.job,'--json'],'job_status.json'),(['verify',a.job,'--dir',str(source),'--no-git','--json'],'source_verify.json')]:
 v=json.loads(subprocess.check_output([awm,*operation],encoding='utf-8'));(j/name).write_text(json.dumps(v,indent=2),encoding='utf-8')
assert read(j/'source_verify.json')['matches'] and read(j/'job_status.json')['state'] in ['running','passed']
out.mkdir(parents=True);(out/'tools').mkdir()
for src,name in [(R/'scripts/lw_nova_encode_worker_01a1f316_20261120.py','encode.py'),(R/'scripts/original_gif_codec.py','original_gif_codec.py'),(source/'batch.json','batch.json')]:shutil.copyfile(src,out/name)
shutil.copytree(source/'requests',out/'requests');shutil.copytree(Path('E:/CompetitorRender/SSCity_01a1f316_20261120/编码依赖_cp310'),out/'wheels');shutil.copyfile(shutil.which('ffmpeg'),out/'tools/ffmpeg.exe')
batch=read(source/'batch.json');meta={}
for run in batch['runs']:
 sid=run['id'];original=read(R/'美术资产/主城皮肤_批次_20261119/LastWar/DLC原根判定'/(sid+'.json'));assert run['source_root_sha256']==original['source']['sha256']
 meta[sid]={'key':run['aliases'][0]['key'],'configured_root':run['aliases'][0]['configured_root'],'original_source':original['source']}
(out/'metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding='utf-8')
(out/'source_job.json').write_text(json.dumps({'job':a.job,'source_input':str(source),'source_input_sha256':sha(source/'input.json'),'APK_sha256':sha(source/'LwCityOriginal.apk'),'input_identity':read(source/'input.json'),'source_verify':read(j/'source_verify.json')},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'encode_input':str(out),'source_job':a.job,'ids':[r['id'] for r in batch['runs']]},ensure_ascii=False))
