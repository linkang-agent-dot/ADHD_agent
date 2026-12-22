"""Plan exact source closure for eight pure original Particle/SimpleVisualEffect roots."""
import json,hashlib,shutil
from pathlib import Path
from datetime import datetime
R=Path(__file__).resolve().parent.parent;D=R/'美术资产/交付暂存/A主城_20261119/SS_后半_01a1f32a';U=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));assert shutil.disk_usage('D:/').free>=5*2**30
audit=read(D/'后半原prefab动态审计.json');selected=[r for r in audit['records'] if {s.get('class') for s in r.get('original_attached_scripts',[])} in ({'ParticleVisualEffect'},{'SimpleVisualEffect'})];assert len(selected)==8
rows=read(U/'官方DLC_0554/bundle_rows_GR.json');bundles={r['id']:r for r in rows};names={(r['group'],r['name']):r for r in rows};deps=read(U/'官方DLC_0554/bundle_dependencies_GR.json');assets={r['name']:r for r in read(U/'官方DLC_0554/asset_rows_GR.json')};known={r['catalog']['id']:r for r in read(U/'官方DLC_0554/全部必要物理源已验.json')['records']}
def physical(b):return names[(b['group'],b['vfs'])] if b['vfs'] else b
logical_sources=read(U/'批量303/全部原逻辑源.json')['records']+read(E/'原根补取/原逻辑补取.json')['records']
for r in logical_sources:
 p=physical(r['catalog']);source=Path(r['source_path'])
 if source.is_file() and p['id'] not in known:known[p['id']]={'catalog':p,'path':str(source),'source_proof':r['path'],'original_index_CRC_verified':r.get('physical_crc_verified',True)}
roots=[{'id':r['id'],'name':r['name'],'resource_key':r['resource_key'],'bundle':bundles[assets[r['resource_key']]['bundle']],'asset_entry':assets[r['resource_key']],'original_root_script_classes':sorted({s['class'] for s in r['original_attached_scripts']})} for r in selected];todo=[r['bundle']['id'] for r in roots];seen=set()
while todo:
 bid=todo.pop()
 if bid in seen:continue
 seen.add(bid);todo.extend(deps.get(bundles[bid]['name'],[]))
logical=[];parents={}
for bid in sorted(seen):
 b=bundles[bid];p=physical(b);parents[p['id']]=p;logical.append(dict(b,physical_bundle_id=p['id']))
pending=[b for bid,b in parents.items() if bid not in known];reuse=[known[bid] for bid in parents if bid in known];plan={'at':datetime.now().astimezone().isoformat(),'authority':'leader08:33 SS后半 plus08:59 own111 only; original DLC and own native tool pipeline, no game APK','version':'1.27.200.5155','selected_ids':[r['id'] for r in roots],'selected_roots':roots,'logical_bundles':logical,'physical_downloads':list(parents.values()),'downloads':pending,'reuse':reuse,'logical_count':len(logical),'physical_count':len(parents),'pending_count':len(pending),'pending_bytes':sum(b['size'] for b in pending),'source_scripts_removed':False,'qualified_count':0,'runtime_scope':'Original Android Particle/SimpleVisualEffect paths must be reconstructed from actual native methods before rendering, not empty compatibility stubs.'}
dest=E/'脚本8';dest.mkdir(exist_ok=True);p=dest/'取源计划.json';assert not p.exists();p.write_text(json.dumps(plan,ensure_ascii=False,indent=2),encoding='utf-8');inp=E/'下载输入/ss_back_script8';assert not inp.exists();inp.mkdir(parents=True);(inp/'download_plan.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2),encoding='utf-8');code=(R/'scripts/ss_city_dlc_source_fetch_01a1f316_20261120.py').read_text(encoding='utf-8-sig');old="assert len(plan['selected_ids'])==10 and plan['version']=='1.27.200.5155'";assert code.count(old)==1;(inp/'download.py').write_text(code.replace(old,"assert len(plan['selected_ids'])==8 and plan['version']=='1.27.200.5155'"),encoding='utf-8')
print(json.dumps({'plan':str(p),'ids':plan['selected_ids'],'pending_count':len(pending),'pending_MiB':plan['pending_bytes']/2**20,'logical':len(logical),'reuse_physical':len(reuse),'input':str(inp)},ensure_ascii=False))
