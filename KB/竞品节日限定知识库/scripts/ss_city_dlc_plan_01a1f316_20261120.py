"""Parse original SS binary indices and plan only10 missing world roots plus their transitive dependencies."""
import json,struct,hashlib,shutil,argparse
from pathlib import Path
from datetime import datetime
E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');O=E/'官方DLC_0554';A=Path(__file__).resolve().parent.parent/'美术资产/交付暂存/A主城_20261119/SS_01a1f316'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,d):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
class Reader:
 def __init__(self,p):self.d=p.read_bytes();self.o=0
 def nums(self,fmt):v=struct.unpack_from('<'+fmt,self.d,self.o);self.o+=struct.calcsize('<'+fmt);return v
 def string(self):
  n=s=0
  while True:
   b=self.d[self.o];self.o+=1;n|=(b&127)<<s;s+=7
   if b<128:break
   assert s<35
  v=self.d[self.o:self.o+n].decode('utf-8');self.o+=n;return v
assert shutil.disk_usage('D:/').free>=5*2**30
ap=argparse.ArgumentParser();ap.add_argument('--native-only-sample',action='store_true');args=ap.parse_args()
probe=read(O/'官方取源探针.json');assert probe['accepted_indices']==3
assert read(O/'官方取源探针_R.json')['accepted_indices']==3
parsed={};footers={}
for group,kind in [(g,k) for g in ('G','R') for k in ('list','assets','dependences')]:
 p=O/'indices'/f'bundle_{kind}_{group}_1.27.200.5155.json';r=Reader(p);n,=r.nums('I');rows=[]
 for _ in range(n):
  flag,rid=r.nums('II');assert flag==1;name=r.string();row={'id':rid,'name':name,'group':group}
  if kind=='list':row['hash']=r.string();row['crc'],row['z'],row['size']=r.nums('IIQ');row['vfs']=r.string()
  elif kind=='assets':row['bundle'],=r.nums('i')
  else:
   count,=r.nums('I');assert count<50000;row['depends']=list(r.nums('i'*count))
  rows.append(row)
 assert len({row['id'] for row in rows})==n
 parsed.setdefault(kind,[]).extend(rows);footers[group+'_'+kind]={'count':n,'parsed_rows_end':r.o,'footer_bytes':len(r.d)-r.o,'full_file_sha256':hashlib.sha256(r.d).hexdigest(),'footer_note':'original binary table lookup footer retained in source file; only declared row records decoded'}
bundles={r['id']:r for r in parsed['list']};byname={r['name']:r for r in parsed['list']};assets={r['name']:r for r in parsed['assets']};deps={r['name']:r['depends'] for r in parsed['dependences']}
write(O/'bundle_rows_GR.json',parsed['list'])
write(O/'bundle_dependencies_GR.json',deps)
write(O/'asset_rows_GR.json',parsed['assets'])
missing_assets=[a for a in assets.values() if a['bundle'] not in bundles];missing_deps=sorted({b for ds in deps.values() for b in ds if b not in bundles})
print(json.dumps({'asset_refs_outside_GR_count':len(missing_assets),'asset_refs_outside_GR_sample':missing_assets[:5],'dependency_refs_outside_GR_count':len(missing_deps),'dependency_refs_outside_GR_sample':missing_deps[:15]},ensure_ascii=False))
assert not missing_assets and not missing_deps,'Inspect cross-index references before selected dependency traversal'
mapped=read(A/'加载映射总账.json')['records'];chosen=[];seen=set()
if args.native_only_sample:
 caps=read(O/'样本可行性预检.json');selection=[r['id'] for r in caps['top_native_candidates'][:10]];assert len(selection)==10
 mapped=sorted(mapped,key=lambda r:selection.index(r['id']) if r['id'] in selection else len(selection))
for row in mapped:
 if args.native_only_sample and row['id'] not in selection:continue
 if row['kingdom']['verified_original_root']:continue
 key=row['kingdom']['resource_key'];asset=assets.get(key)
 if not asset:continue
 if asset['bundle'] in seen:continue
 chosen.append({'id':row['id'],'name':row['name'],'resource_key':key,'asset_entry':asset,'bundle':bundles[asset['bundle']]});seen.add(asset['bundle'])
 if len(chosen)==10:break
assert len(chosen)==10
print(json.dumps({'first_root_direct_dependencies':[{'id':bid,'name':bundles[bid]['name'],'vfs':bundles[bid]['vfs'],'own_dependency_count':len(deps.get(bundles[bid]['name'],[]))} for bid in deps.get(chosen[0]['bundle']['name'],[])][:30]},ensure_ascii=False))
closure=set();todo=[r['asset_entry']['bundle'] for r in chosen]
while todo:
 bid=todo.pop()
 if bid in closure:continue
 closure.add(bid);todo.extend(deps.get(bundles[bid]['name'],[]))
physical={};logical=[]
for bid in sorted(closure):
 r=bundles[bid];parent=byname[r['vfs']] if r['vfs'] else r;physical[parent['id']]=parent;logical.append(dict(r,physical_bundle_id=parent['id']))
plan={'at':datetime.now().astimezone().isoformat(),'authority':'leader05:54 SS313 roots required DLC only, no APK/install, new files E and D>=5GiB','version':'1.27.200.5155','index_decode':footers,'original_scope_314':str(A/'加载映射总账.json'),'selected_ids':[r['id'] for r in chosen],'selected_roots':chosen,'logical_bundles':logical,'logical_bundle_count':len(logical),'physical_downloads':sorted(physical.values(),key=lambda r:r['id']),'physical_bundle_count':len(physical),'physical_declared_bytes':sum(r['size'] for r in physical.values()),'world_root_keys_found_in_official_assets':sum(r['kingdom']['resource_key'] in assets for r in mapped),'scope_note':'only10 selected missing world roots transitive dependency closure; physical VFS may share other members, only required logical members will be extracted','new_APK_downloaded':False,'game_installed':False}
plan['selection_basis']='10 source-native dynamic roots with zero MonoBehaviour, chosen from the already fetched VFS within313 missing-root scope; no source script deleted' if args.native_only_sample else 'first10 distinct missing world roots in original scope order'
write(O/('十根与依赖下载计划_原生组件10.json' if args.native_only_sample else '十根与依赖下载计划.json'),plan);print(json.dumps({k:v for k,v in plan.items() if k not in ('logical_bundles','physical_downloads','selected_roots')},ensure_ascii=False));print(json.dumps({'roots':[{'id':r['id'],'resource_key':r['resource_key'],'bundle':r['bundle']} for r in chosen]},ensure_ascii=False))
