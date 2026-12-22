"""Plan exact dependency closure for two newly located native roots, reusing verified sources."""
import json,hashlib
from pathlib import Path
from datetime import datetime
R=Path(__file__).resolve().parent.parent;E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');O=E/'官方DLC_0554';B=E/'批量303';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
bundles={r['id']:r for r in read(O/'bundle_rows_GR.json')};names={(r['group'],r['name']):r for r in bundles.values()};deps=read(O/'bundle_dependencies_GR.json');allassets=read(O/'asset_rows_GR.json');assets={r['name']:r for r in allassets};roots=[]
for sid in ['29201111','29201112']:
 r=read(B/'其余219原根'/(sid+'.json'));assert r['native_only_dynamic_candidate'];roots.append({'id':sid,'name':r['name'],'resource_key':r['resource_key'],'bundle':r['source_bundle'],'asset_entry':assets[r['resource_key']]})
seen=set();todo=[r['bundle']['id'] for r in roots]
while todo:
 bid=todo.pop()
 if bid in seen:continue
 seen.add(bid);todo.extend(deps.get(bundles[bid]['name'],[]))
physical={};logical=[]
for bid in sorted(seen):
 b=bundles[bid];p=names[(b['group'],b['vfs'])] if b['vfs'] else b;physical[p['id']]=p;logical.append(dict(b,physical_bundle_id=p['id']))
known={r['catalog']['id']:r for r in read(O/'全部必要物理源已验.json')['records']};known.update({r['catalog']['id']:r for r in read(B/'必要物理源定位.json')['records']})
extra=E/'下载作业/20261120-004431-9817c7';em=read(extra/'out/download_manifest.json')
for r in em['receipts']:
 p=extra/r['path'];assert r['accepted'] and sha(p)==r['sha256'];known[r['physical_source']['id']]={'catalog':r['physical_source'],'path':str(p),'sha256':r['sha256']}
pending=[b for bid,b in physical.items() if bid not in known];reuse=[known[bid] for bid in physical if bid in known];plan={'at':datetime.now().astimezone().isoformat(),'authority':'leader07:54 exact303; unique casefold original index matches, no APK','version':'1.27.200.5155','selected_ids':[r['id'] for r in roots],'selected_roots':roots,'logical_bundles':logical,'physical_downloads':list(physical.values()),'reuse':reuse,'downloads':pending,'logical_count':len(logical),'physical_count':len(physical),'pending_count':len(pending),'pending_bytes':sum(b['size'] for b in pending),'qualified_count':0}
f=B/'新定位原生2_取源计划.json';assert not f.exists();f.write_text(json.dumps(plan,ensure_ascii=False,indent=2),encoding='utf-8');D=E/'下载输入/ss_extra_native2_0942';assert not D.exists();D.mkdir();(D/'download_plan.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2),encoding='utf-8');code=(R/'scripts/ss_city_dlc_source_fetch_01a1f316_20261120.py').read_text(encoding='utf-8-sig');code=code.replace("len(plan['selected_ids'])==10","len(plan['selected_ids'])==2");(D/'download.py').write_text(code,encoding='utf-8');print(json.dumps({'plan':str(f),'input':str(D),'logical':len(logical),'physical':len(physical),'reuse':len(reuse),'downloads':len(pending),'MiB':round(plan['pending_bytes']/2**20,2)},ensure_ascii=False))
