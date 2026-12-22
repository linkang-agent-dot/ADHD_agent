"""Fetch only uncached exact original5155 dependencies for the five candidate roots, <=4MiB."""
import json,hashlib,zlib,urllib.request,importlib.util,sys,shutil
from pathlib import Path
from datetime import datetime
R=Path(__file__).resolve().parent.parent;D=Path('D:/CompetitorRender/SSHard15_01a1f6a7_20261120');O=D/'余10原源闭包';E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda b:hashlib.sha256(b).hexdigest()
plan=read(O/'十根与依赖下载计划_原生组件10.json');known={r['catalog']['id'] for r in read(O/'原逻辑依赖已解包.json')['records']};rows={r['id']:r for r in read(E/'官方DLC_0554/bundle_rows_GR.json')};deps=read(E/'官方DLC_0554/bundle_dependencies_GR.json');todo=[r['bundle']['id'] for r in plan['selected_roots']];seen=set()
while todo:
 b=todo.pop()
 if b not in seen:seen.add(b);todo.extend(deps.get(rows[b]['name'],[]))
needed=[rows[b] for b in sorted(seen-known)];assert all(not r['vfs'] for r in needed) and sum(r['size'] for r in needed)<4*2**20 and shutil.disk_usage('D:/').free>5*2**30+16*2**20
spec=importlib.util.spec_from_file_location('ss_unwrap',R/'scripts/ss_city_dlc_assemble_01a1f316_20261120.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
out=D/'余10补源小包';out.mkdir(exist_ok=True);accepted=[]
for r in needed:
 p=out/r['hash'];url='https://ss-global-cdn.akamaized.net/assets/bundle/1.27.200.5155/'+r['group']+'/Android/'+r['hash']
 if p.exists():raw=p.read_bytes();status='reused_existing'
 else:
  request=urllib.request.Request(url,headers={'User-Agent':'SSOriginalResourceAudit/1.0','Accept-Encoding':'identity'})
  with urllib.request.urlopen(request,timeout=45) as response:assert response.status==200;raw=response.read(r['size']+1);status=response.status
  p.write_bytes(raw)
 assert len(raw)==r['size'] and zlib.crc32(raw)==r['crc'],r['id']
 bundle,header=module.unwrap(raw);q=out/(str(r['id'])+'.unity3d')
 if q.exists():assert q.read_bytes()==bundle
 else:q.write_bytes(bundle)
 accepted.append({'catalog':r,'path':str(q),'source_path':str(p),'sha256':sha(bundle),'physical_sha256':sha(raw),'url':url,'http':status,'original_member_CRC_verified':True,**header})
p=out/'原逻辑补源.json';p.write_text(json.dumps({'at':datetime.now().astimezone().isoformat(),'records':accepted,'original_index_bytes_CRC_passed':True,'APK_downloaded':False,'new_AWM_jobs':0},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'evidence':str(p),'count':len(accepted),'physical_bytes':sum(r['catalog']['size'] for r in accepted),'APK_downloaded':False},ensure_ascii=False))
