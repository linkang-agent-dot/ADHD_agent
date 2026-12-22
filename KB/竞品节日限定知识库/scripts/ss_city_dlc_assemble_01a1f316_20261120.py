"""Verify the bounded source download and unwrap only selected logical dependencies on E.

The original physical files remain unchanged. No UnityFS headers, shaders, meshes,
components, or animation data are rewritten. This is source preparation, not media QA.
"""
import argparse,json,hashlib,zlib,struct,shutil,sys
from pathlib import Path
from datetime import datetime
sys.path.insert(0,'D:/gamelab_cache/tools/python-libs')
from UnityPy.helpers.CompressionHelper import decompress_lz4,decompress_lzma
sys.stdout.reconfigure(encoding='utf-8')
E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');O=E/'官方DLC_0554'
JOB='20261119-222825-b1b626';J=E/'下载作业'/JOB
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda raw:hashlib.sha256(raw).hexdigest()
def write(p,data):
 p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
def unwrap(raw):
 prefix=raw.find(b'UnityFS\0');assert 0<=prefix<=4096,'Original UnityFS not found within prefix bound'
 p=prefix+12;end=raw.index(0,p);player=raw[p:end].decode();p=end+1;end=raw.index(0,p);engine=raw[p:end].decode();p=end+1
 total,compressed,uncompressed,flags=struct.unpack_from('>QIII',raw,p);bundle=raw[prefix:prefix+total];assert len(bundle)==total
 version,=struct.unpack_from('>I',bundle,8);assert version>=7 and not flags&0x400,'Unreviewed UnityFS format/encryption'
 header_end=p-prefix+20;start=(header_end+15)//16*16
 infobytes=bundle[-compressed:] if flags&0x80 else bundle[start:start+compressed]
 mode=flags&63
 if mode in (2,3):info=decompress_lz4(infobytes,uncompressed)
 elif mode==1:info=decompress_lzma(infobytes)
 else:assert mode==0;info=infobytes
 assert len(info)==uncompressed
 blocks,=struct.unpack_from('>I',info,16);pos=20+10*blocks;count,=struct.unpack_from('>I',info,pos);pos+=4;nodes=[]
 for _ in range(count):
  offset,size,nodeflags=struct.unpack_from('>QQI',info,pos);pos+=20;end=info.index(0,pos);name=info[pos:end].decode();pos=end+1;nodes.append({'name':name,'offset':offset,'size':size,'flags':nodeflags})
 return bundle,{'stripped_prefix_bytes':prefix,'trailing_bytes':len(raw)-prefix-total,'original_unity_engine':engine,'original_unity_player':player,'UnityFS_format':version,'UnityFS_header_and_payload_unchanged':True,'nodes':nodes}
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--header-probe',type=Path);args=ap.parse_args()
 if args.header_probe:
  raw=args.header_probe.read_bytes();bundle,proof=unwrap(raw);print(json.dumps(proof,ensure_ascii=False));return
 assert shutil.disk_usage('D:/').free>=5*2**30
 verify=read(J/'source_verify.json');assert verify['job']==JOB and verify['matches'],'AWM immutable input verify required'
 sourceplan=read(O/'十根与依赖下载计划_原生组件10.json');resume=read(E/'下载输入/ss_city_native10_0554_r2/download_plan.json');result=read(J/'out/download_manifest.json')
 assert result['complete'] and result['accepted']==2343 and result['selected_ids']==sourceplan['selected_ids']
 assert sha(Path(resume['source_plan']).read_bytes())==resume['source_plan_sha256']
 locators={}
 for r in resume['local_reuse']:
  receipt=read(Path(r['receipt']));assert receipt['accepted'];locators[r['source']['id']]={'catalog':r['source'],'path':r['path'],'sha256':receipt['sha256'],'receipt':r['receipt']}
 for r in resume['prior_verified_reuse']+result['receipts']:
  assert r['accepted'];p=Path(r['path']);p=p if p.is_absolute() else J/p
  bid=r['physical_source']['id'];assert bid not in locators
  locators[bid]={'catalog':r['physical_source'],'path':str(p),'sha256':r['sha256']}
 assert set(locators)=={r['id'] for r in sourceplan['physical_downloads']}
 physical=[]
 for i,(bid,r) in enumerate(sorted(locators.items())):
  raw=Path(r['path']).read_bytes();c=r['catalog'];assert len(raw)==c['size'] and zlib.crc32(raw)==c['crc'] and sha(raw)==r['sha256'],('Physical original index mismatch',bid)
  physical.append(dict(r,original_index_CRC_verified=True))
  if (i+1)%250==0:print(json.dumps({'physical_verified':i+1,'total':len(locators)}),flush=True)
 write(O/'全部必要物理源已验.json',{'at':datetime.now().astimezone().isoformat(),'selected_ids':sourceplan['selected_ids'],'count':len(physical),'bytes':sum(r['catalog']['size'] for r in physical),'records':physical,'source_input_verify':verify})
 assert shutil.disk_usage(E).free>sum(r['size'] for r in sourceplan['logical_bundles'])+2*2**30
 allrows=read(O/'bundle_rows_GR.json');logical=[];cached_vfs={}
 for i,r in enumerate(sourceplan['logical_bundles']):
  source=locators[r['physical_bundle_id']];raw=Path(source['path']).read_bytes()
  if r['vfs']:
   if r['physical_bundle_id'] not in cached_vfs:
    assert raw[:4]==b'\0SOS';_,page,count=struct.unpack_from('<III',raw,4)
    members=sorted([x for x in allrows if x['group']==r['group'] and x['vfs']==r['vfs']],key=lambda x:x['id']);assert len(members)==count
    table={}
    for j in range(count):
     index,block,size=struct.unpack_from('<III',raw,16+12*j);table[members[index]['id']]=(block*page,size)
    cached_vfs[r['physical_bundle_id']]=(raw,table)
   vfs,table=cached_vfs[r['physical_bundle_id']];start,size=table[r['id']];chunk=vfs[start:start+size]
  else:chunk=raw
  assert len(chunk)==r['size'] and zlib.crc32(chunk)==r['crc'],('Logical original index mismatch',r['id'])
  bundle,proof=unwrap(chunk);target=O/'logical'/r['group']/(str(r['id'])+'.unity3d');target.parent.mkdir(parents=True,exist_ok=True)
  if target.exists():assert sha(target.read_bytes())==sha(bundle)
  else:target.write_bytes(bundle)
  logical.append({'catalog':r,'source_path':source['path'],'path':str(target),'sha256':sha(target.read_bytes()),'original_member_CRC_verified':True,**proof})
  if (i+1)%250==0:print(json.dumps({'logical_prepared':i+1,'total':len(sourceplan['logical_bundles'])}),flush=True)
 report={'at':datetime.now().astimezone().isoformat(),'status':'selected10_complete_original_dependencies_prepared_not_rendered','selected_ids':sourceplan['selected_ids'],'physical_count':len(physical),'logical_count':len(logical),'records':logical,'physical_proof':str(O/'全部必要物理源已验.json'),'no_source_scripts_removed':True,'UnityFS_header_and_payload_unchanged':True,'GIF_count':0,'qualified_count':0,'APK_installed':False}
 write(O/'原逻辑依赖已解包.json',report);print(json.dumps({k:v for k,v in report.items() if k!='records'},ensure_ascii=False))
if __name__=='__main__':main()
