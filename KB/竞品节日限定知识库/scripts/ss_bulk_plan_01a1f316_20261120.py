"""Plan only the leader303 scope; reuse sample source cache and select84 native roots first."""
import hashlib,json,shutil
from pathlib import Path
from datetime import datetime
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316';E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');O=E/'官方DLC_0554';B=E/'批量303';B.mkdir(exist_ok=True)
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));scope=read(A/'批量303_范围与进度.json');wanted=set(scope['ids']);caps=read(O/'样本可行性预检.json')['records'];native=sorted([r for r in caps if r['id'] in wanted and r['engine_native_only_candidate']],key=lambda r:(r['physical_dependency_bytes'],r['physical_dependency_count'],r['id']))
assert len(wanted)==303 and len(native)==84 and shutil.disk_usage('D:/').free>=5*2**30
bundles={r['id']:r for r in read(O/'bundle_rows_GR.json')};names={(r['group'],r['name']):r for r in bundles.values()};deps=read(O/'bundle_dependencies_GR.json');assets={r['name']:r for r in read(O/'asset_rows_GR.json')};known={r['catalog']['id']:r for r in read(O/'全部必要物理源已验.json')['records']};seen=set();todo=[r['bundle_id'] for r in native]
while todo:
 bid=todo.pop()
 if bid in seen:continue
 seen.add(bid);todo.extend(deps.get(bundles[bid]['name'],[]))
physical={};logical=[]
for bid in sorted(seen):
 b=bundles[bid];parent=names[(b['group'],b['vfs'])] if b['vfs'] else b;physical[parent['id']]=parent;logical.append(dict(b,physical_bundle_id=parent['id']))
roots=[{'id':r['id'],'name':r['name'],'resource_key':r['resource_key'],'bundle':bundles[r['bundle_id']],'asset_entry':assets[r['resource_key']]} for r in native]
pending=[b for bid,b in physical.items() if bid not in known];reuse=[known[bid] for bid in physical if bid in known];assert len(pending)==353
plan={'at':datetime.now().astimezone().isoformat(),'authority':'leader07:54 SS303 bulk; previously authorized exact SS313-root DLC only, no game APK; own tools allowed07:10','version':'1.27.200.5155','selected_ids':[r['id'] for r in native],'selected_roots':roots,'logical_bundles':logical,'physical_downloads':list(physical.values()),'reuse':reuse,'downloads':pending,'logical_count':len(logical),'physical_count':len(physical),'pending_count':len(pending),'pending_bytes':sum(b['size'] for b in pending),'source_scope_manifest':str(A/'批量303_范围与进度.json'),'remaining_script_candidates':[r for r in caps if r['id'] in wanted and not r['engine_native_only_candidate']],'remaining_unscanned_ids':sorted(wanted-{r['id'] for r in caps}),'no_source_script_removed':True,'qualified_count':0}
(B/'原生84_取源计划.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2),encoding='utf-8')
dest=E/'下载输入/ss_bulk_native84_0845';assert not dest.exists();dest.mkdir();(dest/'download_plan.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2),encoding='utf-8')
code=(R/'scripts/ss_city_dlc_source_fetch_01a1f316_20261120.py').read_text(encoding='utf-8-sig');old="assert len(plan['selected_ids'])==10 and plan['version']=='1.27.200.5155'";assert old in code;code=code.replace(old,"assert len(plan['selected_ids'])==84 and plan['version']=='1.27.200.5155'");(dest/'download.py').write_text(code,encoding='utf-8')
print(json.dumps({'input':str(dest),'native_roots':84,'pending':len(pending),'pending_MiB':round(plan['pending_bytes']/2**20,2),'reuse':len(reuse),'scripts_pending':len(plan['remaining_script_candidates']),'unscanned':len(plan['remaining_unscanned_ids'])},ensure_ascii=False))
