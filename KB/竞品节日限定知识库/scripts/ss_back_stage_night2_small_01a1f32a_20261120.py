"""Bounded first native run for two six-second retained Visibility roots, from frozen R6 bytes."""
import json,shutil,os,hashlib
from pathlib import Path
E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120');D=Path(__file__).resolve().parent.parent/'美术资产/交付暂存/A主城_20261119/SS_后半_01a1f32a';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();src=E/'原生输入/ss_back_night5_r6';out=E/'原生输入/ss_back_night2_small_r6';ids=['29200182','29200178'];scope=read(D/'范围与进度.json');assert set(ids)<={r['id'] for r in scope['records'] if not r.get('delegated_to') and not r['qualified']};assert not out.exists();out.mkdir();(out/'requests').mkdir();(out/'original-bundles').mkdir()
for name in ['SsOriginalCapture.apk','device_batch.py','png_probe.py','semantic-source.json']:shutil.copyfile(src/name,out/name)
shutil.copytree(src/'runtime-source',out/'runtime-source')
for sid in ids:
 for label in ['diagnostic','cycle']:
  cfg=read(src/'requests'/(sid+'-'+label+'.json'));assert cfg['seconds'] in (3,6);shutil.copyfile(src/'requests'/(sid+'-'+label+'.json'),out/'requests'/(sid+'-'+label+'.json'))
  for b in cfg['bundles']:
   target=out/'original-bundles'/b['file']
   if not target.exists():os.link(src/'original-bundles'/b['file'],target)
identity=read(src/'input.json');identity.update(revision=out.name,selected_ids=ids,transport_note='Two short complete source intervals first; 18MiB source, total144 original frames. Frozen R6 host retained; current mutable project later became R7 and is not the source of this APK.',parent_frozen_input=str(src),parent_frozen_input_sha256=sha(src/'input.json'));(out/'input.json').write_text(json.dumps(identity,ensure_ascii=False,indent=2),encoding='utf-8');runs=[r for r in read(src/'batch.json')['runs'] if r['id'] in ids];(out/'batch.json').write_text(json.dumps({'runs':runs,'scope':'two retained original Visibility roots, original six-second full intervals'},ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'input':str(out),'ids':ids,'source_MiB':sum(p.stat().st_size for p in (out/'original-bundles').glob('*'))/2**20,'source_bundles':len(list((out/'original-bundles').glob('*')))},ensure_ascii=False))
