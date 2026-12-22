"""Download only selected SS root physical containers and extract only10 cataloged members."""
import json,subprocess,hashlib,shutil,zlib,struct,sys,argparse
from pathlib import Path
from datetime import datetime
from urllib.parse import quote_plus
E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');O=E/'官方DLC_0554';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,d):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
ap=argparse.ArgumentParser();ap.add_argument('--plan',type=Path,default=O/'十根与依赖下载计划.json');args=ap.parse_args();assert args.plan.resolve().parent==O.resolve()
plan=read(args.plan);all_rows=read(O/'bundle_rows_GR.json');byname={(r['group'],r['name']):r for r in all_rows};wanted={r['bundle']['id']:r for r in plan['selected_roots']};parents={}
assert len(wanted)==10 and shutil.disk_usage('D:/').free>=5*2**30
for root in plan['selected_roots']:
 r=root['bundle'];parent=byname[(r['group'],r['vfs'])] if r['vfs'] else r;parents[parent['id']]=parent
source=[]
for parent in parents.values():
 assert not any(x in parent['hash'].lower() for x in ('.apk','.xapk')) and '/' not in parent['hash']
 target=O/'physical'/parent['group']/parent['hash'];target.parent.mkdir(parents=True,exist_ok=True);receipt=target.with_suffix(target.suffix+'.receipt.json')
 url=f"https://ss-global-cdn.akamaized.net/assets/bundle/{plan['version']}/{parent['group']}/Android/{quote_plus(parent['hash'],safe='')}"
 if receipt.is_file():
  result=read(receipt);assert result['url']==url and result['accepted'];raw=target.read_bytes();assert hashlib.sha256(raw).hexdigest()==result['sha256']
 else:
  assert not target.exists() and shutil.disk_usage(E).free>parent['size']+2*2**30
  run=subprocess.run(['curl.exe','-sS','--fail-with-body','--location','--proto','=https','--proto-redir','=https','--connect-timeout','15','--max-time','90','--max-filesize',str(parent['size']+1024),'-D',str(target.with_suffix('.headers.txt')),'-o',str(target),'-w','%{json}',url],capture_output=True,encoding='utf-8',errors='replace')
  try:meta=json.loads(run.stdout)
  except ValueError:meta={}
  raw=target.read_bytes() if target.is_file() else b'';accepted=run.returncode==0 and meta.get('http_code')==200 and len(raw)==parent['size'] and zlib.crc32(raw)==parent['crc']
  result={'at':datetime.now().astimezone().isoformat(),'physical_source':parent,'url':url,'path':str(target),'http':meta.get('http_code'),'exit':run.returncode,'actual_bytes':len(raw),'expected_bytes':parent['size'],'expected_crc32':parent['crc'],'crc32':zlib.crc32(raw),'sha256':hashlib.sha256(raw).hexdigest(),'accepted':accepted,'error':run.stderr[:300]};write(receipt,result)
  print(json.dumps(result,ensure_ascii=False),flush=True)
  if not accepted:write(O/'十根原容器下载.json',{'status':'blocked_stop_on_invalid_response','receipts':source+[result],'new_APK_downloaded':False});raise SystemExit(2)
 source.append(result)
 if parent['name'].startswith('vfs+'):
  assert raw[:4]==b'\0SOS';a,page,count=struct.unpack_from('<III',raw,4);members=sorted([r for r in all_rows if r['group']==parent['group'] and r['vfs']==parent['name']],key=lambda r:r['id']);assert len(members)==count
  chunks=[]
  for i in range(count):
   index,block,size=struct.unpack_from('<III',raw,16+12*i);r=members[index]
   if r['id'] in wanted:assert r['size']==size;chunks.append((r,raw[block*page:block*page+size]))
 else:chunks=[(parent,raw)]
 for r,chunk in chunks:
  assert len(chunk)==r['size'] and zlib.crc32(chunk)==r['crc'],('Original member CRC mismatch',r)
  prefix=chunk.find(b'UnityFS\0');assert 0<=prefix<=4096
  h=chunk.index(b'\0',prefix+12);v=chunk.index(b'\0',h+1);size,=struct.unpack_from('>q',chunk,v+1);unity=chunk[prefix:prefix+size];assert len(unity)==size
  row=wanted[r['id']];out=O/'roots'/(row['id']+'.unity3d');out.parent.mkdir(parents=True,exist_ok=True)
  if out.exists():assert out.read_bytes()==unity
  else:out.write_bytes(unity)
  write(out.with_suffix('.source.json'),{'id':row['id'],'resource_key':row['resource_key'],'catalog_member':r,'source_physical_receipt':str(receipt),'original_member_crc32_verified':True,'stripped_prefix_bytes':prefix,'trailing_bytes':len(chunk)-prefix-size,'path':str(out),'sha256':hashlib.sha256(unity).hexdigest(),'bytes':len(unity),'new_APK_downloaded':False,'game_installed':False})
roots=[O/'roots'/(r['id']+'.unity3d') for r in plan['selected_roots']];assert all(p.is_file() for p in roots)
write(O/'十根原容器下载.json',{'at':datetime.now().astimezone().isoformat(),'status':'10_original_world_members_fetched_not_rendered','ids':plan['selected_ids'],'receipts':source,'root_paths':[str(p) for p in roots],'source_scope':'Only selected10 logical roots extracted from required shared VFS physical file; other VFS members not extracted','new_APK_downloaded':False,'game_installed':False,'qualified_count':0});print(json.dumps({'root_count':len(roots),'ids':plan['selected_ids'],'qualified':0},ensure_ascii=False))
