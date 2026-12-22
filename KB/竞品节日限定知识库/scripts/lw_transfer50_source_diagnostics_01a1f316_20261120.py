"""Read-only attachment-chain and clipped-frame diagnostics; never alter gates or source assets."""
import json,sys,warnings
from pathlib import Path
from collections import Counter
import numpy as np
from PIL import Image
sys.path.insert(0,'D:/gamelab_cache/tools/python-libs');import UnityPy
UnityPy.config.FALLBACK_UNITY_VERSION='2019.4.41f1';warnings.filterwarnings('ignore',message='No valid Unity version found.*')
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/LW_前半让渡_01a1f316';E=Path('E:/CompetitorRender/LWFrontTransfer_01a1f316_20261120')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));scope={r['id']:r for r in read(A/'范围与避撞.json')['records']}
row=scope['16043'];env=UnityPy.load(Path(row['source']['path']).read_bytes());objs={o.path_id:o for o in env.objects};trs={pid:o.read_typetree() for pid,o in objs.items() if o.type.name=='Transform'}
root=next(pid for pid,t in trs.items() if str(t['m_GameObject']['m_PathID'])==str(row['root_path_id']));gids=set();todo=[root]
while todo:
 t=trs[todo.pop()];gids.add(t['m_GameObject']['m_PathID']);todo.extend(c['m_PathID'] for c in t['m_Children'])
declared=set();external=[];raw=[]
for gid in gids:
 go=objs[gid].read_typetree()
 for entry in go['m_Component']:
  p=entry.get('component',entry)
  if p['m_FileID']:external.append(p)
  else:declared.add(p['m_PathID'])
for obj in objs.values():
 if obj.type.name not in ('ParticleSystem','Animator','PlayableDirector'):continue
 t=obj.read_typetree()
 if t.get('m_GameObject',{}).get('m_PathID') not in gids:continue
 raw.append({'path_id':str(obj.path_id),'type':obj.type.name,'game_object':str(t['m_GameObject']['m_PathID']),'declared_on_game_object':obj.path_id in declared})
request=read(E/'原生输入/lw_half_01a1f316_16043_16075_front50A_0408/requests/16043-cycle.json')
probe=read(E/'原生暂存/A_0408/out/16043/failure-outputs/probe.json')
result={'id':'16043','original_audit_counts':row['component_counts'],'raw_subtree_counts':dict(Counter(r['type'] for r in raw)),'declared_attached_counts':dict(Counter(r['type'] for r in raw if r['declared_on_game_object'])),'unattached_serialized_objects':[r for r in raw if not r['declared_on_game_object']],'external_components':external,'request_counts':{k:v for k,v in request.items() if k.startswith('expected')},'native_counts':{k:probe.get(k) for k in ('particles','animators','directors','sourceCountsMatch','missingScripts','loadErrors')},'qualified':False}
(A/'源审计/16043_原组件引用链.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(result,ensure_ascii=False))
folder=E/'原生暂存/A_0408/out/16068/cycle';worst=[]
for line in (folder/'frames.jsonl').read_text(encoding='utf-8').splitlines():
 t=json.loads(line)
 with Image.open(folder/'frames'/t['file']) as im:a=np.asarray(im.convert('RGB'))
 mask=np.any(a!=np.array([85,97,111],dtype=np.uint8),axis=2);edges={'top':int(mask[0].sum()),'bottom':int(mask[-1].sum()),'left':int(mask[:,0].sum()),'right':int(mask[:,-1].sum())}
 if sum(edges.values()):worst.append({'frame':t['file'],'time':t['time_seconds'],'edges':edges,'path':str(folder/'frames'/t['file'])})
(A/'源审计/16068_越边原帧.json').write_text(json.dumps(worst,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'id':'16068','clipped_frames':worst},ensure_ascii=False))
