from pathlib import Path
import re,json,sys,hashlib,difflib
sys.stdout.reconfigure(encoding='utf-8');r=Path(__file__).parent
paths={'all':Path('C:/x3-project/client/Assets/Res/Unit/WorldMap/Ship/JuneSuit2025/Prefab/JuneSuit2025All.prefab'),'p2all':Path('E:/P2/client/client/Assets/P2/Res/Map/CityBuildingNew/JuneSkin2025/Low/JuneSkin2025LvALL.prefab'),'fx':Path('C:/x3-project/client/Assets/Res/Effect/JuneSkin2025/Common/Fx_zhucheng_haitun_waigua.prefab')};models={}
for key,p in paths.items():
 s=p.read_text(encoding='utf-8');docs={m[2]:(int(m[1]),m[3])for m in re.finditer(r'^--- !u!(\d+) &(-?\d+)[^\n]*\n(.*?)(?=^---|\Z)',s,re.M|re.S)};names={}
 for gid,(t,b)in docs.items():
  if t==1:
   n=re.search(r'^  m_Name: (.+)$',b,re.M)
   if n:names[gid]=n[1]
 rows=[]
 for k,(t,b)in docs.items():
  if t!=198:continue
  gid=re.search(r'm_GameObject: \{fileID: (-?\d+)\}',b)[1]
  if names.get(gid)not in ['water_a','water_a (1)','water_a (2)','water_a (3)','shuipo','shuipo (1)']:continue
  normalized=re.sub(r'm_GameObject: \{fileID: -?\d+\}','m_GameObject: {fileID: 0}',b)
  rows.append({'name':names[gid],'go_id':gid,'particle_id':k,'body':normalized,'sha256':hashlib.sha256(normalized.encode()).hexdigest(),'looping':re.search(r'^  looping: (.+)$',b,re.M)[1],'playOnAwake':re.search(r'^  playOnAwake: (.+)$',b,re.M)[1]})
 models[key]=rows
comparisons=[]
for a in models['all']:
 p=next((p for p in models['p2all']if p['particle_id']==a['particle_id']),None)
 if p:comparisons.append({'all_node':a['name'],'p2_same_particle_data':a['sha256']==p['sha256'],'looping':a['looping'],'playOnAwake':a['playOnAwake']})
 for f in models['fx']:
  if f['go_id']not in ['1664920181237732525','2869808208404251385','5844492784595895039']:continue
  ratio=difflib.SequenceMatcher(None,a['body'].splitlines(),f['body'].splitlines()).ratio()
  if ratio>.95:comparisons.append({'all_node':a['name'],'disabled_source_node':f['name'],'particle_data_same':a['sha256']==f['sha256'],'similarity':round(ratio,4)})
result={'comparisons':comparisons,'models':{k:[{f:v for f,v in a.items()if f!='body'}for a in rows]for k,rows in models.items()}}
(r/'emitter-comparison.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(comparisons,ensure_ascii=False,indent=2))
