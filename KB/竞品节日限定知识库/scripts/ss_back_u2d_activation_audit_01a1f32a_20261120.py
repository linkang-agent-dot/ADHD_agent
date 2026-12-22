"""Map exact original GameObject clip bindings to inactive U2D ancestors; read-only."""
import json,sys,zlib,hashlib
from pathlib import Path
sys.path.insert(0,'D:/gamelab_cache/tools/python-libs');import UnityPy
S=Path(__file__).resolve().parent;D=S.parent/'美术资产/交付暂存/A主城_20261119/SS_后半_01a1f32a';E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120');O=E/'U2D10';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();source={r['id']:r for r in read(D/'后半原prefab动态审计.json')['records']};activity=read(O/'原U2D有效激活与回调范围.json');logical=read(O/'原逻辑依赖已解包.json')['records'];bycab={n['name'].lower():r for r in logical for n in r['nodes'] if n['flags']&4};rows=[]
for root in read(O/'十根原对象引用闭包.json')['records']:
 sid=root['id'];src=Path(source[sid]['source_path']);env=UnityPy.load(str(src));objects={o.path_id:o for o in env.objects};trs={pid:o.read_typetree() for pid,o in objects.items() if o.type.name=='Transform'};gos={pid:o.read_typetree() for pid,o in objects.items() if o.type.name=='GameObject'};go_tr={t['m_GameObject']['m_PathID']:pid for pid,t in trs.items()};paths={}
 def path(pid):
  if pid in paths:return paths[pid]
  t=trs[pid];g=gos[t['m_GameObject']['m_PathID']];parent=t['m_Father'];assert parent['m_FileID']==0
  paths[pid]=(path(parent['m_PathID'])+'/' if parent['m_PathID'] else '')+g['m_Name'];return paths[pid]
 animators=[o.read_typetree() for o in objects.values() if o.type.name=='Animator'];bindings=[];unknown=[];risks=[]
 inactive={path(go_tr[int(c['game_object_path_id'])]) for r in activity['records'] if r['id']==sid and r['class'].startswith('U2D') for c in r['original_hierarchy'] if not c['activeSelf']}
 maps=[]
 for a in animators:
  base=path(go_tr[a['m_GameObject']['m_PathID']]);mapping={}
  for pid in trs:
   full=path(pid)
   if full==base or full.startswith(base+'/'):
    rel=full[len(base):].lstrip('/');mapping.setdefault(zlib.crc32(rel.encode())&0xffffffff,[]).append(full)
  maps.append(mapping)
 for c in root['original_clips']:
  sr=bycab[c['cab']];ce=UnityPy.load(sr['path']);af=next(o.assets_file for o in ce.objects if str(o.assets_file.name).lower()==c['cab']);t=af.objects[int(c['path_id'])].read_typetree();assert not t.get('m_Events')
  for b in t.get('m_ClipBindingConstant',{}).get('genericBindings',[]):
   typ=b.get('typeID',b.get('typeId'));assert typ!=114
   if typ!=1:continue
   candidates=sorted({p for mapping in maps for p in mapping.get(b['path'],[])})
   item=dict(clip=t['m_Name'],binding=b,path_hash_algorithm='CRC32 UTF8 relative Transform path',resolved_paths=candidates)
   bindings.append(item)
   if len(candidates)!=1:unknown.append(item)
   if any(p in inactive for p in candidates):risks.append(item)
 rows.append(dict(id=sid,inactive_U2D_ancestor_paths=sorted(inactive),game_object_bindings=bindings,unresolved_or_ambiguous_bindings=unknown,possible_inactive_ancestor_activation_bindings=risks,no_GameObject_binding_targets_U2D_inactive_ancestor=not unknown and not risks,source_sha256=sha(src)))
p=O/'U2D原禁用父节点_精确动画激活审计.json';assert not p.exists();p.write_text(json.dumps(dict(records=rows,source_changed=False,runtime_restored=False,scope='Read-only mapping; inactive ancestors alone do not prove constructor/lifecycle restoration or full game semantics. No source component removed and no runtime approval.'),ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps([dict(id=r['id'],GO_bindings=len(r['game_object_bindings']),unknown=len(r['unresolved_or_ambiguous_bindings']),activation_risks=len(r['possible_inactive_ancestor_activation_bindings'])) for r in rows],ensure_ascii=False))
