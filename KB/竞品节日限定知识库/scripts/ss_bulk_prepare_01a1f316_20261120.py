"""SS303 source assembly and per10 native staging; samples and old evidence stay immutable."""
import argparse,hashlib,importlib.util,json,math,os,shutil,struct,sys,zlib
from pathlib import Path
from datetime import datetime
R=Path(__file__).resolve().parent.parent;E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');O=E/'官方DLC_0554';B=E/'批量303';A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('mode',choices=['assemble','batch']);ap.add_argument('--fetched',type=Path);ap.add_argument('--index',type=int);a=ap.parse_args();plan=read(B/'原生84_取源计划.json')
def write(p,v):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf-8')
def link(src,dst):
 dst.parent.mkdir(parents=True,exist_ok=True)
 if not dst.exists():os.link(src,dst)
 assert src.stat().st_size==dst.stat().st_size
if a.mode=='assemble':
 assert a.fetched and a.fetched.is_dir();manifest=read(a.fetched/'out/download_manifest.json');assert manifest['complete'] and manifest['accepted']==plan['pending_count']
 locators={r['catalog']['id']:r for r in plan['reuse']}
 for rec in manifest['receipts']:
  assert rec['accepted'];p=a.fetched/rec['path'];raw=p.read_bytes();c=rec['physical_source'];assert len(raw)==c['size'] and zlib.crc32(raw)==c['crc'] and sha(p)==rec['sha256'];locators[c['id']]={'catalog':c,'path':str(p),'sha256':rec['sha256'],'original_index_CRC_verified':True}
 assert len(locators)==plan['physical_count'];write(B/'必要物理源定位.json',{'records':list(locators.values()),'count':len(locators)})
 spec=importlib.util.spec_from_file_location('ss_original_unwrap',R/'scripts/ss_city_dlc_assemble_01a1f316_20261120.py');mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
 old={r['catalog']['id']:r for r in read(O/'原逻辑依赖已解包.json')['records']};allrows=read(O/'bundle_rows_GR.json');cache={};logical=[]
 for c in plan['logical_bundles']:
  if c['id'] in old:logical.append(old[c['id']]);continue
  source=locators[c['physical_bundle_id']];physical=Path(source['path']);assert physical.is_file() and physical.stat().st_size==source['catalog']['size']
  if c['vfs']:
   bid=c['physical_bundle_id']
   if bid not in cache:
    raw=physical.read_bytes();assert raw[:4]==b'\0SOS';_,page,count=struct.unpack_from('<III',raw,4);members=sorted([r for r in allrows if r['group']==c['group'] and r['vfs']==c['vfs']],key=lambda r:r['id']);assert len(members)==count;table={}
    for i in range(count):idx,block,size=struct.unpack_from('<III',raw,16+12*i);table[members[idx]['id']]=(block*page,size)
    cache[bid]=(raw,table)
   raw,table=cache[bid];start,size=table[c['id']];chunk=raw[start:start+size]
  else:chunk=physical.read_bytes()
  assert len(chunk)==c['size'] and zlib.crc32(chunk)==c['crc'];bundle,proof=mod.unwrap(chunk);target=B/'logical'/c['group']/(str(c['id'])+'.unity3d');target.parent.mkdir(parents=True,exist_ok=True)
  if target.exists():assert target.read_bytes()==bundle
  else:target.write_bytes(bundle)
  logical.append({'catalog':c,'source_path':str(physical),'path':str(target),'sha256':sha(target),'original_member_CRC_verified':True,**proof})
 write(B/'全部原逻辑源.json',{'records':logical,'logical_count':len(logical),'selected_ids':plan['selected_ids'],'source_plan':str(B/'原生84_取源计划.json'),'source_scripts_removed':False});print(json.dumps({'logical':len(logical),'physical':len(locators)}));sys.exit()
assert a.index and 1<=a.index<=9
chosen=plan['selected_roots'][(a.index-1)*10:a.index*10];assert chosen;folder=B/('批%03d'%a.index);assert not folder.exists();folder.mkdir();logical=read(B/'全部原逻辑源.json');byid={r['catalog']['id']:r for r in logical['records']}
write(folder/'十根与依赖下载计划_原生组件10.json',dict(plan,selected_ids=[r['id'] for r in chosen],selected_roots=chosen));write(folder/'原逻辑依赖已解包.json',logical)
for row in chosen:link(Path(byid[row['bundle']['id']]['path']),folder/'roots'/(row['id']+'.unity3d'))
for filename in ['ss_city_native_profile_01a1f316_20261120.py','ss_city_object_closure_01a1f316_20261120.py']:
 src=R/'scripts'/filename;code=src.read_text(encoding='utf-8-sig');old="O=E/'官方DLC_0554'";assert code.count(old)==1;code=code.replace(old,'O='+repr(folder).replace('WindowsPath','Path'))
 if filename.startswith('ss_city_native_profile'):
  code=code.replace("min(s['lengthInSec'] for s in r['systems'])","min([0]+[s['lengthInSec'] for s in r['systems']])").replace("max(s['lengthInSec'] for s in r['systems'])","max([0]+[s['lengthInSec'] for s in r['systems']])")
 exec(compile(code,str(src),'exec'),{'__file__':str(src),'__name__':'__main__'})
graph=read(folder/'十根原对象引用闭包.json');profiles={r['id']:r for r in read(folder/'十根原生渲染输入预检.json')['records']};roots={r['id']:r for r in chosen};frozen=E/'原生输入/ss_native10_v4_4545_0735';out=E/'原生输入'/('ss_bulk_%03d_v4'%a.index);assert not out.exists();out.mkdir();(out/'requests').mkdir()
for bid in graph['union_bundle_ids']:
 r=byid[bid];p=Path(r['path']);assert sha(p)==r['sha256'];link(p,out/'original-bundles'/(str(bid)+'.unity3d'))
for name in ['SsOriginalCapture.apk','device_batch.py','png_probe.py']:link(frozen/name,out/name)
shutil.copytree(frozen/'runtime-source',out/'runtime-source');assert sha(out/'SsOriginalCapture.apk')=='cbe070a9fffe3656899748fe2fb5441e7a6b3ff1485ff02cfaeed5dd5100572a'
runs=[]
for row in graph['records']:
 assert row['all_original_PPtrs_resolved'] and not row['unsupported_MonoBehaviour'];sid=row['id'];pr=profiles[sid];loop_ms=1;finite=0
 for ps in pr['systems']:
  if ps['looping']:loop_ms=math.lcm(loop_ms,round(ps['lengthInSec']*1000))
  else:finite=max(finite,ps['lengthInSec']+max(ps['startDelay']['scalar'],ps['startDelay']['minScalar'])+max(ps['startLifetime']['scalar'],ps['startLifetime']['minScalar']))
 clips=max([0]+[(c['muscle_stop'] or 0)-(c['muscle_start'] or 0) for c in row['original_clips']]);seconds=max(6,min(loop_ms/1000,60),clips,finite);assert seconds<=60,('source interval needs separate host limit review',sid,seconds)
 for capture,label in [(False,'diagnostic'),(True,'cycle')]:
  cfg={'skinId':sid,'runId':sid+'-'+label,'rootBundle':roots[sid]['bundle']['name'],'rootPath':row['resource_key'],'bundles':[{'name':byid[b]['catalog']['name'],'file':str(b)+'.unity3d','sha256':byid[b]['sha256']} for b in row['logical_bundle_ids']],'fps':12,'width':768,'height':768,'expectedParticles':len(pr['systems']),'expectedAnimators':len(pr['animators']),'expectedSprites':pr['component_counts'].get('SpriteRenderer',0),'seconds':seconds,'padding':1.35,'capture':capture,'cameraEuler':{'x':45,'y':45,'z':0}}
  write(out/'requests'/(sid+'-'+label+'.json'),cfg)
 runs.append({'id':sid,'seconds':seconds,'source_native_loop_duration_LCM':loop_ms/1000,'source_clip_max_seconds':clips,'strict_all_emitters_loop_claim':False,'original_bundle_count':row['bundle_count']})
contract=read(frozen/'input.json');contract.update(revision=out.name,original_PPtr_closure=str(folder/'十根原对象引用闭包.json'),original_PPtr_closure_sha256=sha(folder/'十根原对象引用闭包.json'),authority='leader07:54 SS303 bulk authorized; original approved v4 input reused byte-identical',approved_example_manifest=str(A/'leader已批_首10_0754/manifest.json'))
write(out/'input.json',contract);write(out/'batch.json',{'runs':runs,'scope_manifest':str(A/'批量303_范围与进度.json')});print(json.dumps({'input':str(out),'ids':[r['id'] for r in runs],'bundles':graph['union_bundle_count'],'seconds':[r['seconds'] for r in runs]},ensure_ascii=False))
