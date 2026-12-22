from pathlib import Path
import json,re,sys,collections
sys.stdout.reconfigure(encoding='utf-8');r=Path(__file__).parent
paths=[Path('C:/x3-project/client/Assets/Res/Unit/WorldMap/Ship/JuneSuit2025/Prefab/JuneSuit2025All.prefab'),Path('E:/P2/client/client/Assets/P2/Res/Map/CityBuildingNew/JuneSkin2025/Low/JuneSkin2025LvALL.prefab')];out=[]
for p in paths:
 s=p.read_text(encoding='utf-8');docs={m[2]:(int(m[1]),m[3])for m in re.finditer(r'^--- !u!(\d+) &(-?\d+)[^\n]*\n(.*?)(?=^---|\Z)',s,re.M|re.S)}
 def field(b,n):
  m=re.search(r'^  '+re.escape(n)+r': (.*)$',b,re.M);return m[1]if m else None
 gos={k:{'name':field(b,'m_Name'),'active':field(b,'m_IsActive'),'layer':field(b,'m_Layer')}for k,(t,b)in docs.items()if t==1};trs={};gotr={}
 for k,(t,b)in docs.items():
  if t!=4:continue
  go=field(b,'m_GameObject');father=field(b,'m_Father')
  if go is None:continue
  goid=re.search(r'-?\d+',go)[0];parent=re.search(r'-?\d+',father)[0]if father else '0';trs[k]={'go':goid,'parent':parent,'position':field(b,'m_LocalPosition'),'scale':field(b,'m_LocalScale')};gotr[goid]=k
 parts=[]
 for k,(t,b)in docs.items():
  if t!=198:continue
  gid=re.search(r'm_GameObject: \{fileID: (-?\d+)\}',b)[1];anc=[];cur=gotr.get(gid)
  while cur in trs:
   anc.append(gos.get(trs[cur]['go'],{'name':'?'}));cur=trs[cur]['parent']
  parts.append({'particle_id':k,'go_id':gid,'path':'/'.join(x['name']for x in reversed(anc)),'ancestors':anc,'transform':trs.get(gotr.get(gid)),'playOnAwake':field(b,'playOnAwake'),'looping':field(b,'looping')})
 row={'prefab':str(p),'particles':parts,'root_children':[{**gos.get(t['go'],{}),'transform':t}for t in trs.values()if t['parent']in[k for k,v in trs.items()if v['parent']=='0']]};out.append(row)
 print(p.name,'particles',len(parts),'direct root children',[(x.get('name'),x.get('active'))for x in row['root_children']])
 for x in parts:print(x['path'],'inactive',[a['name']for a in x['ancestors']if a.get('active')=='0'])
(r/'ship-particles.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
