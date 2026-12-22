"""Find exact old inputs/profiles and prior null-slot trials before a bounded source-faithful probe."""
import json
from pathlib import Path
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316';E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));reg=read(A/'批量原生作业.json');targets={'29200494','29200713','29200940'};rows=[]
profiles=[*E.glob('批量303/批*/十根原生渲染输入预检.json'),*E.glob('批量303/前段Visibility*/原根与闭包/十根原生渲染输入预检.json')];found={}
for p in profiles:
 for row in read(p)['records']:
  if row['id'] in targets:found.setdefault(row['id'],[]).append(str(p))
for group,t in reg['jobs'].items():
 root=Path(t.get('data_root',str(E)));d=root/'原生输入'/t['native_input'];p=d/'batch.json'
 if not p.is_file():continue
 ids={r['id'] for r in read(p)['runs']}&targets
 for sid in ids:
  cfg=read(d/'requests'/(sid+'-cycle.json'));identity=read(d/'input.json')
  rows.append({'id':sid,'group':group,'input':str(d),'job':t['native_job'],'seconds':cfg['seconds'],'source_empty_slots_already_requested':cfg.get('originalEmptyParticleSlots',[]),'profile_candidates':found.get(sid,[]),'frozen_host':identity.get('frozen_host_manifest'),'expectedNight':cfg.get('expectedNight',0),'expectedOriginalNightTypes':cfg.get('expectedOriginalNightTypes')})
print(json.dumps({'records':rows},ensure_ascii=False))
