"""Read source active flags for invisible body Sprites; no forced activation or material edits."""
import json,sys,warnings
from pathlib import Path
sys.path.insert(0,'D:/gamelab_cache/tools/python-libs');import UnityPy
warnings.filterwarnings('ignore',message='No valid Unity version found.*')
E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');B=E/'批量303';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));r=next(r for r in read(B/'批002/十根原生渲染输入预检.json')['records'] if r['id']=='29201288');env=UnityPy.load(r['source_path']);objs={o.path_id:o for o in env.objects};trs={o.path_id:o.read_typetree() for o in env.objects if o.type.name=='Transform'};bygo={t['m_GameObject']['m_PathID']:t for t in trs.values()};report=[]
for rr in r['renderers']:
 if rr['type']!='SpriteRenderer':continue
 gid=rr['game_object']['m_PathID'];path=[];active=True;g=gid
 while g:
  go=objs[g].read_typetree();path.append({'name':go['m_Name'],'active':go['m_IsActive']});active=active and bool(go['m_IsActive']);t=bygo[g];parent=t['m_Father'];g=trs[parent['m_PathID']]['m_GameObject']['m_PathID'] if parent['m_PathID'] else 0
 report.append({'sprite':rr,'source_ancestry':path,'original_active_in_hierarchy':active})
p=B/'29201288_原主体Sprite启用审计.json';p.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(report,ensure_ascii=False))
