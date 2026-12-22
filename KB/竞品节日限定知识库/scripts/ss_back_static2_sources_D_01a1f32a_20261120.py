"""Fetch only three missing original DLC dependencies of SS832/690; local HTTP, no AWM/APK."""
from pathlib import Path
from datetime import datetime
import json,hashlib,subprocess,zlib,importlib.util,shutil
S=Path(__file__).resolve().parent;U=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');D=Path('D:/CompetitorRender/SSBack_01a1f32a_20261120/静态候选2原源')
rd=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
spec=importlib.util.spec_from_file_location('ss_original_unwrap',S/'ss_city_dlc_assemble_01a1f316_20261120.py');mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
assert all(shutil.disk_usage(x+':/').free>=5*2**30 for x in ['C','D','E'])
rows={r['id']:r for r in rd(U/'官方DLC_0554/bundle_rows_GR.json')};deps=rd(U/'官方DLC_0554/bundle_dependencies_GR.json');local={r['catalog']['id']:r for r in rd(U/'批量303/全部原逻辑源.json')['records']};selected=set()
for name in ['ota+stronghold_dress_up_2024tmnt_kingdom','ota+stronghold_dress_up_2023christmas_lv1_kingdom']:selected.update(deps[name])
missing=selected-set(local);assert missing=={200397,202190,207536} and sum(rows[b]['size'] for b in missing)<1024**2
D.mkdir(exist_ok=True);records=[]
for bid in sorted(missing):
 b=rows[bid];assert b['group']=='G' and not b['vfs'];physical=D/(str(bid)+'.ss');receipt=physical.with_suffix('.receipt.json');url='https://ss-global-cdn.akamaized.net/assets/bundle/1.27.200.5155/G/Android/'+b['hash']
 if receipt.exists():
  old=rd(receipt);assert old['accepted'] and old['url']==url and sha(physical)==old['sha256']
 else:
  assert not physical.exists();r=subprocess.run(['curl.exe','--silent','--show-error','--fail-with-body','--location','--proto','=https','--proto-redir','=https','--connect-timeout','10','--max-time','30','--max-filesize',str(b['size']+1024),'-o',str(physical),'-w','%{http_code}',url],capture_output=True,text=True,encoding='utf-8',errors='replace');raw=physical.read_bytes() if physical.exists() else b'';accepted=r.returncode==0 and r.stdout=='200' and len(raw)==b['size'] and zlib.crc32(raw)==b['crc'];old=dict(at=datetime.now().astimezone().isoformat(),catalog=b,url=url,exit_code=r.returncode,http_status=r.stdout,accepted=accepted,sha256=sha(physical) if physical.exists() else None,error=r.stderr);receipt.write_text(json.dumps(old,ensure_ascii=False,indent=2),encoding='utf-8');assert accepted,old
 raw=physical.read_bytes();assert len(raw)==b['size'] and zlib.crc32(raw)==b['crc'];payload,proof=mod.unwrap(raw);p=D/(str(bid)+'.unity3d')
 if p.exists():assert p.read_bytes()==payload
 else:p.write_bytes(payload)
 records.append(dict(catalog=b,path=str(p),sha256=sha(p),source_path=str(physical),source_receipt=str(receipt),source_receipt_sha256=sha(receipt),original_member_CRC_verified=True,**proof))
report=dict(at=datetime.now().astimezone().isoformat(),selected_root_names=['stronghold_dress_up_2024tmnt_kingdom','stronghold_dress_up_2023christmas_lv1_kingdom'],records=records,AWM_jobs=0,APK_downloaded=False,source_mutated=False)
(D/'补取三依赖原逻辑源.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(dict(logical_bundles=len(records),download_bytes=sum(r['catalog']['size'] for r in records),receipt=str(D/'补取三依赖原逻辑源.json')),ensure_ascii=False))
