import tarfile,json,hashlib
from pathlib import Path
from collect_eight_game_assets import CACHE,ROOT,get
p=CACHE/'last_asylum/city_presentation';p.mkdir(parents=True,exist_ok=True)
t=tarfile.open(r'D:\gamelab_cache\last_asylum\probe_20261116\lua_src.tgz');ns=[m for m in t.getmembers() if m.isfile() and '/._' not in m.name]
selected=[m for m in ns if m.name.endswith(('/camerautil.lua','/mapcameracontroller.lua','/mapcityskingpumodel.lua','/uicastleskinmainpanel.lua','/uicastleskinmainpanelcell.lua','/uicastleskindata.lua'))]
selected.extend(m for m in ns if '/scenes/cityscene/' in m.name and any(s in m.name.rsplit('/',1)[-1] for s in ['camera','castle','skin','cityscene.lua']))
for m in selected:
 out=p/'code'/m.name;out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(t.extractfile(m).read());print(m.name,out.stat().st_size)
rs=json.loads((ROOT/'美术资产/八款游戏皮肤索引.json').read_text(encoding='utf-8'))['records'];results=[]
for key in ['1002','1005','1013','1017']:
 r=next(x for x in rs if x['key']=='last_asylum-skin-'+key);a=r['model_assets'][0];det=get('last_asylum','files','city_presentation/models/'+key+'_files.json',asset_type='3d_model',asset_id=a['id']);f=next(x for x in det['files'] if x['path']=='conversion_report.json');report=get('last_asylum','download','city_presentation/models/'+key+'_report.json',url=f['url']);results.append({'key':r['key'],'name':r['name'],'asset':a,'detail':det,'report':report});print(r['name'],json.dumps({k:report.get(k) for k in ['source','omitted_renderers','notes']},ensure_ascii=False)[:2400])
(p/'city_source_bindings.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
for folder in ['index']:
 listing=get('last_asylum','entries','city_presentation/index_entries.json',path=folder)
 for name in ['cab_to_bundle.json','bundles_meta.json','containers.json']:
  f=next((x for x in listing['items'] if x['name']==name),None)
  if f:get('last_asylum','download','city_presentation/original_index/'+name,url=f['url'])
