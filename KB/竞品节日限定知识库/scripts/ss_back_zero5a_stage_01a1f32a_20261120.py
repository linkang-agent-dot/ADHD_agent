"""First five of prepared zero10, same source intervals and R10 APK; no source/PS/clip edits."""
import json,hashlib,os,shutil
from pathlib import Path
E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120');src=E/'原生输入/ss_back_zero10_r10';out=E/'原生输入/ss_back_zero5a_r10'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ids=['29200964','29201135','29201279','29201283','29201335'];assert not out.exists();out.mkdir();(out/'requests').mkdir();(out/'original-bundles').mkdir()
for name in ('SsOriginalCapture.apk','device_batch.py','png_probe.py','semantic-source.json'):os.link(src/name,out/name)
shutil.copytree(src/'runtime-source',out/'runtime-source',copy_function=os.link)
for sid in ids:
 for label in ('diagnostic','cycle'):
  p=src/'requests'/(sid+'-'+label+'.json');os.link(p,out/'requests'/p.name)
  for b in read(p)['bundles']:
   dest=out/'original-bundles'/b['file']
   if not dest.exists():assert sha(src/'original-bundles'/b['file'])==b['sha256'];os.link(src/'original-bundles'/b['file'],dest)
batch=read(src/'batch.json');batch['runs']=[r for r in batch['runs'] if r['id'] in ids];assert len(batch['runs'])==5
batch['scope']='First five of retained zero10 for bounded runtime; full original intervals, not diagnostic-only'
(out/'batch.json').write_text(json.dumps(batch,ensure_ascii=False,indent=2),encoding='utf-8')
m=read(src/'input.json');m.update(revision=out.name,selected_ids=ids,source_roots={k:v for k,v in m['source_roots'].items() if k in ids},parent_frozen_input=str(src),parent_frozen_input_sha256=sha(src/'input.json'),semantic_source=str(out/'semantic-source.json'),semantic_source_sha256=sha(out/'semantic-source.json'),scope_note='Exact first five retained zero-script roots; source graph contains all original zero10 with this exact subset. Same original full intervals and original components; fresh R10 fixed pixel-fit camera, active material errors still fail.')
if 'ids' in m:m['ids']=ids
(out/'input.json').write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(dict(input=str(out),ids=ids,seconds=[r['seconds'] for r in batch['runs']],bundles=len(list((out/'original-bundles').glob('*')))),ensure_ascii=False))
