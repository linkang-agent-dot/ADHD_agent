"""Prove effective original hierarchy activity, not merely activeSelf, without source edits."""
import json,sys,hashlib
from pathlib import Path
sys.path.insert(0,'D:/gamelab_cache/tools/python-libs');import UnityPy
E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120');P=E/'U2D10/原U2D字段与网格.json';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));source=read(P);groups={};rows=[]
for r in source['records']:groups.setdefault((r['id'],r['source']),[]).append(r)
for (sid,path),records in groups.items():
 env=UnityPy.load(path);objs={o.path_id:o for o in env.objects};transforms={pid:o.read_typetree() for pid,o in objs.items() if o.type.name=='Transform'};go_to_tr={t['m_GameObject']['m_PathID']:pid for pid,t in transforms.items()}
 for r in records:
  gid=r['tree']['m_GameObject']['m_PathID'];pid=go_to_tr[gid];chain=[]
  while pid:
   t=transforms[pid];g=objs[t['m_GameObject']['m_PathID']].read_typetree();chain.append({'name':g['m_Name'],'activeSelf':g['m_IsActive'],'game_object_path_id':str(t['m_GameObject']['m_PathID'])});father=t['m_Father'];assert father['m_FileID']==0;pid=father['m_PathID']
  chain.reverse();active=all(c['activeSelf'] for c in chain);rows.append({'id':sid,'class':r['script']['class'],'enabled':r['tree']['m_Enabled'],'path':'/'.join(c['name'] for c in chain),'original_hierarchy':chain,'effective_original_active':active,'original_inactive_ancestors':[c['name'] for c in chain if not c['activeSelf']],'original_script_path_id':r['script']['path_id']})
p=E/'U2D10/原U2D有效激活与回调范围.json';assert not p.exists();p.write_text(json.dumps({'source_field_proof':str(P),'source_field_proof_sha256':hashlib.sha256(P.read_bytes()).hexdigest(),'records':rows,'source_changed':False,'runtime_restored':False,'animation_can_activate_not_yet_audited':True,'qualified_count':0},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps([r for r in rows if r['class'].startswith('U2D')],ensure_ascii=False))
