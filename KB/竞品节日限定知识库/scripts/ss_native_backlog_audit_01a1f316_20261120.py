"""Read exact original renderer/activity and frame-block evidence before retrying."""
import json,sys
from pathlib import Path
sys.path.insert(0,'D:/gamelab_cache/tools/python-libs');import UnityPy
E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');B=E/'批量303';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));result=[]
for group,sid,part in [('004','29201475','huo'),('008','29200940','Particle System')]:
 profile=next(r for r in read(B/('批'+group)/'十根原生渲染输入预检.json')['records'] if r['id']==sid);env=UnityPy.load(profile['source_path']);objects={o.path_id:o for o in env.objects};rows=[]
 for renderer in profile['renderers']:
  gid=renderer['game_object']['m_PathID'];go=objects[gid].read_typetree()
  if part not in go['m_Name']:continue
  ps=[s for s in profile['systems'] if s['game_object']['m_PathID']==gid];rows.append({'name':go['m_Name'],'go_active':go['m_IsActive'],'renderer':renderer,'original_ps':ps})
 result.append({'id':sid,'source_path':profile['source_path'],'source_sha256':profile['source_sha256'],'matching_renderers':rows})
D=E/'积压分析';D.mkdir(exist_ok=True);(D/'两根原空材质与PS.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps([{'id':r['id'],'renderers':[{'name':x['name'],'active':x['go_active'],'mats':x['renderer']['m_Materials'],'PS':[{'playOnAwake':p['playOnAwake'],'loop':p['looping'],'emission':p['emission'],'maxParticles':p['maxParticles'],'speed':p['simulationSpeed']} for p in x['original_ps']]} for x in r['matching_renderers']]} for r in result],ensure_ascii=False))
for name in ['ss_original_controller_audit_01a1f316_20261120.py']:
 p=Path(__file__).with_name(name);code=p.read_text(encoding='utf-8-sig');old="out=E/'时钟分析/原控制器'";assert code.count(old)==1;code=code.replace(old,"out=E/'时钟分析/原控制器1473'");old="[('002','29201638'),('004','29201472')]";assert code.count(old)==1;code=code.replace(old,"[('003','29201473')]");exec(compile(code,str(p),'exec'),{'__file__':str(p),'__name__':'__main__'})
