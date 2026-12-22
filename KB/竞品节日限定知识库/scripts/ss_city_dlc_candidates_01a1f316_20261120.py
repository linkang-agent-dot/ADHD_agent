"""Read only the already-fetched VFS to choose feasible original-world samples; no extra roots downloaded."""
import json,sys,struct,zlib,warnings
from collections import Counter
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,'D:/gamelab_cache/tools/python-libs');import UnityPy
warnings.filterwarnings('ignore',message='No valid Unity version found.*')
E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');O=E/'官方DLC_0554';A=Path(__file__).resolve().parent.parent/'美术资产/交付暂存/A主城_20261119/SS_01a1f316';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
rows=read(O/'bundle_rows_GR.json');bundles={r['id']:r for r in rows};names={(r['group'],r['name']):r for r in rows};assets={r['name']:r for r in read(O/'asset_rows_GR.json')};deps=read(O/'bundle_dependencies_GR.json');scope=read(A/'加载映射总账.json')['records']
parent=names[('G','vfs+prefab+kingdom+dressup')];raw=(O/'physical/G'/parent['hash']).read_bytes();assert zlib.crc32(raw)==parent['crc'];_,page,count=struct.unpack_from('<III',raw,4);members=sorted([r for r in rows if r['vfs']==parent['name'] and r['group']=='G'],key=lambda r:r['id']);assert len(members)==count
chunks={}
for i in range(count):
 index,block,size=struct.unpack_from('<III',raw,16+12*i);chunks[members[index]['id']]=(block*page,size)
tasks=[]
for r in scope:
 if r['kingdom']['verified_original_root']:continue
 a=assets.get(r['kingdom']['resource_key'])
 if a and a['bundle'] in chunks:tasks.append((r,a,bundles[a['bundle']]))
def scan(task):
 row,asset,bundle=task;pos,size=chunks[bundle['id']];chunk=raw[pos:pos+size];assert zlib.crc32(chunk)==bundle['crc'];prefix=chunk.find(b'UnityFS\0');assert prefix>=0
 env=UnityPy.load(chunk[prefix:]);objects={o.path_id:o for o in env.objects};counts=Counter(o.type.name for o in objects.values());scripts=[]
 for o in objects.values():
  if o.type.name!='MonoBehaviour':continue
  t=o.read_typetree();sp=t['m_Script'];s=objects[sp['m_PathID']].read_typetree() if sp['m_FileID']==0 else {};scripts.append({'class':s.get('m_ClassName','external_unresolved'),'enabled':bool(t['m_Enabled'])})
 visited=set();todo=[bundle['id']]
 while todo:
  bid=todo.pop()
  if bid in visited:continue
  visited.add(bid);todo.extend(deps.get(bundles[bid]['name'],[]))
 physical={}
 for bid in visited:
  b=bundles[bid];p=names[(b['group'],b['vfs'])] if b['vfs'] else b;physical[p['id']]=p
 return {'id':row['id'],'name':row['name'],'resource_key':row['kingdom']['resource_key'],'bundle_id':bundle['id'],'component_counts':dict(counts),'scripts':scripts,'engine_native_only_candidate':not scripts and any(counts.get(t,0) for t in ('Animator','Animation','ParticleSystem')),'logical_dependency_count':len(visited),'physical_dependency_count':len(physical),'physical_dependency_bytes':sum(b['size'] for b in physical.values()),'qualified':False}
with ThreadPoolExecutor(max_workers=3) as pool:results=list(pool.map(scan,tasks))
native=sorted([r for r in results if r['engine_native_only_candidate']],key=lambda r:(r['physical_dependency_bytes'],r['physical_dependency_count'],r['id']))
report={'scope_count':313,'already_fetched_VFS_candidates_scanned':len(results),'native_only_dynamic_candidates':len(native),'top_native_candidates':native[:20],'records':results,'method':'source container read only; no script removal, type whitelist, or qualification','new_APK_downloaded':False,'extra_physical_downloads':0}
(O/'样本可行性预检.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({k:v for k,v in report.items() if k!='records'},ensure_ascii=False))
