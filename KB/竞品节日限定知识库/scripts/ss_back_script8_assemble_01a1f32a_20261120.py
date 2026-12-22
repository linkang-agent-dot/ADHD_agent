"""Reuse immutable SS logical sources and resolve all original PPtrs for the eight audited script roots."""
import hashlib,importlib.util,json,os,struct,sys,zlib
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
R=Path(__file__).resolve().parent.parent;E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120');U=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');O=E/'脚本8';J=E/'下载作业/20261120-014154-b84e4e';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,v):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf-8')
plan=read(O/'取源计划.json');assert len(plan['selected_roots'])==8;assert read(J/'source_verify.json')['matches'] and read(J/'job_status.json')['state']=='passed';receipt=read(J/'out/download_manifest.json');assert receipt['complete'] and receipt['accepted']==len(plan['downloads'])
spec=importlib.util.spec_from_file_location('ss_original_unwrap',R/'scripts/ss_city_dlc_assemble_01a1f316_20261120.py');mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
locators={r['catalog']['id']:Path(r['path']) for r in plan['reuse']}
for r in receipt['receipts']:
 assert r['accepted'];p=J/Path(r['path']);raw=p.read_bytes();b=r['physical_source'];assert len(raw)==b['size'] and zlib.crc32(raw)==b['crc'] and sha(p)==r['sha256'];locators[b['id']]=p
assert len(locators)==plan['physical_count'];known={r['catalog']['id']:r for r in read(U/'批量303/全部原逻辑源.json')['records']};known.update({r['catalog']['id']:r for r in read(E/'原根补取/原逻辑补取.json')['records']});all_rows=read(U/'官方DLC_0554/bundle_rows_GR.json');cached={};logical=[]
for b in plan['logical_bundles']:
 bid=b['id']
 if bid in known:
  r=known[bid];assert Path(r['path']).is_file()
  if 'nodes' not in r:
   raw=Path(r['path']).read_bytes();assert hashlib.sha256(raw).hexdigest()==r['sha256'];_,header=mod.unwrap(raw);r=dict(header,**r)
  logical.append(r);continue
 physical=locators[b['physical_bundle_id']]
 if b['vfs']:
  pid=b['physical_bundle_id']
  if pid not in cached:
   raw=physical.read_bytes();assert raw[:4]==b'\0SOS';_,page,count=struct.unpack_from('<III',raw,4);members=sorted([r for r in all_rows if r['group']==b['group'] and r['vfs']==b['vfs']],key=lambda r:r['id']);assert len(members)==count;chunks={}
   for i in range(count):idx,block,size=struct.unpack_from('<III',raw,16+12*i);chunks[members[idx]['id']]=(block*page,size)
   cached[pid]=(raw,chunks)
  raw,chunks=cached[pid];pos,size=chunks[bid];chunk=raw[pos:pos+size]
 else:chunk=physical.read_bytes()
 assert len(chunk)==b['size'] and zlib.crc32(chunk)==b['crc'];unity,proof=mod.unwrap(chunk);p=O/'logical'/b['group']/(str(bid)+'.unity3d');p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():assert p.read_bytes()==unity
 else:p.write_bytes(unity)
 logical.append({'catalog':b,'path':str(p),'source_path':str(physical),'sha256':sha(p),'original_member_CRC_verified':True,**proof})
write(O/'原逻辑依赖已解包.json',{'records':logical,'selected_ids':plan['selected_ids'],'source_input':str(J/'source_verify.json'),'source_scripts_removed':False,'no_pixels_generated':True});byid={r['catalog']['id']:r for r in logical};write(O/'十根与依赖下载计划_原生组件10.json',plan)
for root in plan['selected_roots']:
 source=Path(byid[root['bundle']['id']]['path']);target=O/'roots'/(root['id']+'.unity3d');target.parent.mkdir(exist_ok=True)
 if not target.exists():os.link(source,target)
 assert sha(target)==byid[root['bundle']['id']]['sha256']
for name in ['ss_city_native_profile_01a1f316_20261120.py','ss_city_object_closure_01a1f316_20261120.py']:
 src=R/'scripts'/name;code=src.read_text(encoding='utf-8-sig');anchor="O=E/'官方DLC_0554'";assert code.count(anchor)==1;code=code.replace(anchor,'O=Path('+repr(str(O))+')')
 if 'native_profile' in name:
  old="assert not counts['MonoBehaviour']";assert code.count(old)==1;code=code.replace(old,"assert row['id'] in "+repr(set(plan['selected_ids']))+" # Inventory-only pass for the separately audited original script roots; no source script is removed")
  code=code.replace("min(s['lengthInSec'] for s in r['systems'])","min([0]+[s['lengthInSec'] for s in r['systems']])").replace("max(s['lengthInSec'] for s in r['systems'])","max([0]+[s['lengthInSec'] for s in r['systems']])")
 exec(compile(code,str(src),'exec'),{'__file__':str(src),'__name__':'__main__'})
audit={r['id']:r for r in read(R/'美术资产/交付暂存/A主城_20261119/SS_后半_01a1f32a/后半原prefab动态审计.json')['records']};graph=read(O/'十根原对象引用闭包.json');verified=[]
for row in graph['records']:
 a=audit[row['id']];assert row['all_original_PPtrs_resolved'] and row['object_type_counts'].get('MonoBehaviour',0)==len(a['original_attached_scripts']),('Unaccounted source script in PPtr closure',row['id']);assert {s['class'] for s in a['original_attached_scripts']} in ({'ParticleVisualEffect'},{'SimpleVisualEffect'})
 verified.append({'id':row['id'],'original_scripts':a['original_attached_scripts'],'serialized_component_count':len(a['original_attached_scripts']),'original_root_path':a['source_path'],'original_root_sha256':a['source_sha256'],'all_reachable_source_scripts_accounted':True,'runtime_semantics_evidence':str(E/'原脚本证据/Night与排序_原调用链.json')})
write(O/'原脚本闭包_仅ParticleSimple.json',{'records':verified,'source_scripts_removed':False,'not_media_qualification':True});print(json.dumps({'source_prepared':len(verified),'union_bundles':graph['union_bundle_count'],'union_MiB':graph['union_bundle_bytes']/2**20,'proof':str(O/'原脚本闭包_仅ParticleSimple.json')},ensure_ascii=False))
