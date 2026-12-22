"""Record full original intervals only for the three visually readable passing diagnostics."""
import json,os,shutil,hashlib
from pathlib import Path
E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120');D=Path(__file__).resolve().parent.parent/'美术资产/交付暂存/A主城_20261119/SS_后半_01a1f32a';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();src=E/'原生输入/ss_back_material5_r4';out=E/'原生输入/ss_back_material3_r4_full';ids=['29201231','29201497','29201158'];receipt=read(E/'原生作业/20261120-045137-d01fe3/out/receipt.json');assert all(any(r['id']==sid and r.get('diagnostic_pixels') and not r.get('error') for r in receipt['runs']) for sid in ids);assert not out.exists();out.mkdir();(out/'requests').mkdir();(out/'original-bundles').mkdir()
for name in ['SsOriginalCapture.apk','device_batch.py','png_probe.py','semantic-source.json']:shutil.copyfile(src/name,out/name)
shutil.copytree(src/'runtime-source',out/'runtime-source')
for sid in ids:
 for label in ['diagnostic','cycle']:
  cfg=read(src/'requests'/(sid+'-'+label+'.json'));shutil.copyfile(src/'requests'/(sid+'-'+label+'.json'),out/'requests'/(sid+'-'+label+'.json'))
  for b in cfg['bundles']:
   target=out/'original-bundles'/b['file']
   if not target.exists():os.link(src/'original-bundles'/b['file'],target)
identity=read(src/'input.json');identity.update(revision=out.name,diagnostic_source_job='20261120-045137-d01fe3',diagnostic_source_receipt_sha256=sha(E/'原生作业/20261120-045137-d01fe3/out/receipt.json'),diagnostic_visual_review='1231 and1497 large complete subjects with original ground shadow;1158 red dragon readable. Full interval/GIF not yet reviewed.',new_qualification_count=0);(out/'input.json').write_text(json.dumps(identity,ensure_ascii=False,indent=2),encoding='utf-8');runs=[r for r in read(src/'batch.json')['runs'] if r['id'] in ids];(out/'batch.json').write_text(json.dumps({'runs':runs},ensure_ascii=False,indent=2),encoding='utf-8');plan={'input':str(out),'ids':ids,'runs':runs,'bundles':len(list((out/'original-bundles').glob('*'))),'source_MiB':sum(p.stat().st_size for p in (out/'original-bundles').glob('*'))/2**20,'job':None,'qualified_count':0};(D/'原空粒子槽已过诊断3根_完整区间计划.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(plan,ensure_ascii=False))
