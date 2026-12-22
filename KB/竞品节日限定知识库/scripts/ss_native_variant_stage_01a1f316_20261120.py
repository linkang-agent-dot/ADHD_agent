"""Create a new immutable original-source native variant without editing a submitted input."""
import argparse,json,hashlib,os,sys
from pathlib import Path
sys.path.insert(0,'D:/gamelab_cache/tools/python-libs');import UnityPy
ap=argparse.ArgumentParser();ap.add_argument('--input',required=True);ap.add_argument('--revision',required=True);ap.add_argument('--ids',required=True);ap.add_argument('--allow-source-empty-ps',action='store_true');ap.add_argument('--padding',type=float);a=ap.parse_args();assert a.revision.replace('_','').isalnum()
E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');A=Path(__file__).resolve().parent.parent/'美术资产/交付暂存/A主城_20261119/SS_01a1f316';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();S=E/'原生输入'/a.input;D=E/'原生输入'/a.revision;assert S.is_dir() and not D.exists();ids=a.ids.split(',');own=read(A/'本窗当前_范围与进度.json');assert set(ids)<=set(own['ids'])-set(own['self_verified_ids']);batch=read(S/'batch.json');runs=[r for r in batch['runs'] if r['id'] in ids];assert [r['id'] for r in runs]==ids;identity=read(S/'input.json');assert sha(S/'SsOriginalCapture.apk')==identity['sha256'];oldgraph=Path(identity['original_PPtr_closure']);assert sha(oldgraph)==identity['original_PPtr_closure_sha256'];graph=read(oldgraph);records=[r for r in graph['records'] if r['id'] in ids];assert len(records)==len(ids)
cfgs={sid:read(S/'requests'/(sid+'-cycle.json')) for sid in ids};required={b['file'] for c in cfgs.values() for b in c['bundles']};D.mkdir();[(D/n).mkdir() for n in ['requests','runtime-source','original-bundles']]
for name in ['SsOriginalCapture.apk','device_batch.py','png_probe.py']:os.link(S/name,D/name)
for p in (S/'runtime-source').rglob('*'):
 if p.is_file():
  target=D/'runtime-source'/p.relative_to(S/'runtime-source');target.parent.mkdir(parents=True,exist_ok=True);os.link(p,target)
for name in required:os.link(S/'original-bundles'/name,D/'original-bundles'/name)
proof=[r for r in identity.get('source_empty_PS_slot_proof',[]) if r['id'] in ids]
for sid,cfg in cfgs.items():
 if a.padding is not None:assert a.padding>=1.1;cfg['padding']=a.padding
 if a.allow_source_empty_ps:
  found=[]
  for g in ['001','002','003','004','005','006','007','008','009']:
   found.extend(r for r in read(E/'批量303'/('批'+g)/'十根原生渲染输入预检.json')['records'] if r['id']==sid)
  assert len(found)==1;profile=found[0];assert sha(Path(profile['source_path']))==profile['source_sha256'];env=UnityPy.load(profile['source_path']);objects={o.path_id:o for o in env.objects};transforms={o.path_id:o.read_typetree() for o in objects.values() if o.type.name=='Transform'};go_to_tr={t['m_GameObject']['m_PathID']:pid for pid,t in transforms.items()};roottr=go_to_tr[int(profile['root_game_object_path_id'])]
  def path_of(gid):
   pid=go_to_tr[gid];t=transforms[pid];name=objects[gid].read_typetree()['m_Name'];return name+'(Clone)' if pid==roottr else path_of(transforms[t['m_Father']['m_PathID']]['m_GameObject']['m_PathID'])+'/'+name
  cfg['originalEmptyParticleSlots']=[];proof=[r for r in proof if r['id']!=sid]
  for renderer in profile['renderers']:
   if renderer['type']!='ParticleSystemRenderer':continue
   for slot,ref in enumerate(renderer['m_Materials']):
    if ref['m_PathID']==0:
     assert ref['m_FileID']==0;name=path_of(renderer['game_object']['m_PathID']);cfg['originalEmptyParticleSlots'].append(name+'|'+str(slot));proof.append({'id':sid,'path':name,'slot':slot,'source_renderer_path_id':renderer['path_id'],'source_material_PPtr':ref,'source_file':profile['source_path'],'source_sha256':profile['source_sha256'],'qualification':'Source-proven original null slot, allowed only at actual0 particle frames. No source modification or material replacement.'})
  assert cfg['originalEmptyParticleSlots']
 for capture,label in [(False,'diagnostic'),(True,'cycle')]:
  request=dict(cfg,capture=capture,runId=sid+'-'+label);(D/'requests'/(sid+'-'+label+'.json')).write_text(json.dumps(request,ensure_ascii=False,indent=2),encoding='utf-8')
graph.update(selected_ids=ids,records=records,union_bundle_ids=sorted({b for r in records for b in r['logical_bundle_ids']}));p=D/'source_object_closure.json';p.write_text(json.dumps(graph,ensure_ascii=False,indent=2),encoding='utf-8');identity.update(ids=ids,revision=a.revision,derived_from_input=str(S),derived_from_input_json_sha256=sha(S/'input.json'),source_empty_PS_slot_proof=proof,original_PPtr_closure=str(p),original_PPtr_closure_sha256=sha(p));(D/'input.json').write_text(json.dumps(identity,ensure_ascii=False,indent=2),encoding='utf-8');batch['runs']=runs;(D/'batch.json').write_text(json.dumps(batch,ensure_ascii=False,indent=2),encoding='utf-8');(D/'source_empty_slot_proof.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8');assert sha(S/'input.json')==identity['derived_from_input_json_sha256'];print(json.dumps({'input':str(D),'ids':ids,'APK_sha256':identity['sha256'],'source_proven_null_slots':len(proof),'parent_input_unchanged':True},ensure_ascii=False))
