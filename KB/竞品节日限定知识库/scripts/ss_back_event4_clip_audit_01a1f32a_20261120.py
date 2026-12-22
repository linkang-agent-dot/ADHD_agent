"""Audit original reachable clip events before any default GameEvent receiver reconstruction."""
import json,sys,hashlib
from pathlib import Path
sys.path.insert(0,'D:/gamelab_cache/tools/python-libs');import UnityPy
E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120');O=E/'GameEvent4'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
g=read(O/'十根原对象引用闭包.json');logical={r['catalog']['id']:r for r in read(O/'原逻辑依赖已解包.json')['records']};records=[]
for row in g['records']:
 clips=[]
 for bid in row['logical_bundle_ids']:
  src=logical[bid];env=UnityPy.load(src['path'])
  for obj in env.objects:
   if obj.type.name!='AnimationClip':continue
   tree=obj.read_typetree()
   clips.append(dict(bundle_id=bid,path_id=str(obj.path_id),name=tree['m_Name'],original_source=src['path'],original_source_sha256=src['sha256'],events=tree.get('m_Events',[])))
 records.append(dict(id=row['id'],source_closure_clip_metadata=row['original_clips'],all_clips_in_selected_whole_bundles=clips,clip_count=len(clips),event_count=sum(len(c['events']) for c in clips),note='Includes all clips in the exact PPtr-selected whole bundles, potentially broader than only controller-reachable clips; no event omission is assumed.'))
p=O/'原片段事件审计.json';p.write_text(json.dumps(dict(records=records,source_mutated=False,runtime_reconstruction_allowed_by_this_audit=False),ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps([dict(id=r['id'],clips=r['clip_count'],events=r['event_count'],functions=sorted({e.get('functionName','') for c in r['all_clips_in_selected_whole_bundles'] for e in c['events']})) for r in records],ensure_ascii=False))
