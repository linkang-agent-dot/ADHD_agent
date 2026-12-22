from la_display_fetch import fetch,ROOT
import json,re,yaml
paths=[('Assets/resourcesdata/scenes/CityScene','CitySceneM.unity'),('Assets/resourcesdata/scenes/WorldScene','WorldScene.unity'),('Assets/ResourcesLib/Resources','LoginScene.unity')]
result=[]
for directory,name in paths:
 d=json.loads((ROOT/'directories'/(directory.replace('/','__')+'.json')).read_text(encoding='utf-8'));f=next(x for x in d['items'] if x['name']==name)
 p=fetch('download','export/'+directory+'/'+name,parse=False,url=f['url']);s=p.read_text(encoding='utf-8-sig');parts=re.split(r'^--- !u!(\d+) &(-?\d+).*\n',s,flags=re.M);objects={}
 for i in range(1,len(parts),3):
  kind,ident,body=parts[i:i+3]
  t=yaml.safe_load(body);objects[int(ident)]={'type':int(kind),'data':next(iter(t.values()))}
 gos={k:v['data'] for k,v in objects.items() if v['type']==1};tr={k:v['data'] for k,v in objects.items() if v['type'] in [4,224]};t_by_go={v['m_GameObject']['fileID']:v for v in tr.values()}
 cameras=[]
 for ident,o in objects.items():
  if o['type']!=20:continue
  c=o['data'];gid=c['m_GameObject']['fileID'];chain=[];t=t_by_go.get(gid)
  while t:
   chain.append({'name':gos.get(t['m_GameObject']['fileID'],{}).get('m_Name'),'localPosition':t.get('m_LocalPosition'),'localRotation':t.get('m_LocalRotation'),'localScale':t.get('m_LocalScale')});t=tr.get(t.get('m_Father',{}).get('fileID'))
  cameras.append({'fileID':ident,'name':gos.get(gid,{}).get('m_Name'),'gameObject':gos.get(gid),'camera':c,'parent_chain':chain})
 row={'source_path':directory+'/'+name,'local_path':str(p),'source_url':'https://gamelab.tap4fun.com'+f['url'],'objects':len(objects),'cameras':cameras};result.append(row)
 print(name,p.stat().st_size,len(objects),'CAMERAS',len(cameras))
 for c in cameras:print(json.dumps({'name':c['name'],'camera':c['camera'],'parent_chain':c['parent_chain']},ensure_ascii=False)[:3500])
(ROOT/'scene_camera_evidence.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
