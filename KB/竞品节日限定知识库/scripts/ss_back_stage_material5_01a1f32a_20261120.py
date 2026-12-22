"""Retry five zero-script roots in the proven null-invisible-PS / pixel-fit host."""
import json,os,shutil,hashlib
from pathlib import Path
E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120');U=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');D=Path(__file__).resolve().parent.parent/'美术资产/交付暂存/A主城_20261119/SS_后半_01a1f32a';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();ids=['29201292','29201053','29201231','29201497','29201158'];scope=read(D/'范围与进度.json');active={r['id'] for r in scope['records'] if not r.get('delegated_to') and not r['qualified']};assert set(ids)<=active
audit={r['id']:r for r in read(D/'后半原prefab动态审计.json')['records']};assert all(not audit[sid]['original_attached_scripts'] for sid in ids)
host=E/'原生输入/ss_back_sorting2_r4_identity_complete';out=E/'原生输入/ss_back_material5_r4';assert not out.exists();out.mkdir();(out/'requests').mkdir();(out/'original-bundles').mkdir()
for name in ['SsOriginalCapture.apk','device_batch.py','png_probe.py','semantic-source.json']:shutil.copyfile(host/name,out/name)
shutil.copytree(host/'runtime-source',out/'runtime-source');sources={};runs=[]
for sid in ids:
 matches=[p for p in (U/'原生输入').glob('ss_bulk_00*_v4') if (p/'requests'/(sid+'-cycle.json')).is_file()];assert len(matches)==1;source=matches[0];original=next(r for r in read(source/'batch.json')['runs'] if r['id']==sid);runs.append(original);sources[sid]={'source_input':str(source),'source_root_prefab':audit[sid]['source_path'],'source_root_sha256':audit[sid]['source_sha256'],'source_cycle_request_sha256':sha(source/'requests'/(sid+'-cycle.json')),'original_required_interval_seconds':original['seconds']}
 for label in ['diagnostic','cycle']:
  cfg=read(source/'requests'/(sid+'-'+label+'.json'));cfg.update(expectedScripts=[],pixelFit=True);assert cfg['seconds']<=180
  (out/'requests'/(sid+'-'+label+'.json')).write_text(json.dumps(cfg,ensure_ascii=False,indent=2),encoding='utf-8')
  for b in cfg['bundles']:
   src=source/'original-bundles'/b['file'];assert sha(src)==b['sha256'];dest=out/'original-bundles'/b['file']
   if dest.exists():assert sha(dest)==b['sha256']
   else:os.link(src,dest)
identity=read(host/'input.json');identity.update(revision=out.name,sha256=sha(out/'SsOriginalCapture.apk'),source_roots=sources,original_attached_scripts_count=0,scope_note='Five exact original zero-script roots only; R4 renderer retains original null PS main slot only when particleCount0 on every frame, live invalid material still rejects. Full original requested intervals retained. PixelFit changes preview camera only. No original asset/shader/material/timing changes.',new_qualification_count=0)
(out/'input.json').write_text(json.dumps(identity,ensure_ascii=False,indent=2),encoding='utf-8');(out/'batch.json').write_text(json.dumps({'runs':runs},ensure_ascii=False,indent=2),encoding='utf-8');plan={'input':str(out),'input_sha256':sha(out/'input.json'),'APK_sha256':identity['sha256'],'ids':ids,'runs':runs,'source_roots':sources,'job':None,'new_qualification_count':0};(D/'原空粒子槽5根_R4复用计划.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'input':str(out),'ids':ids,'bundles':len(list((out/'original-bundles').glob('*'))),'runs':runs},ensure_ascii=False))
