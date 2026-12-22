"""Bounded fourteen catalogued SS source candidates to resolve ten static CAB gaps; E only."""
import hashlib,importlib.util,json,re,shutil,subprocess,zlib
from datetime import datetime
from pathlib import Path
E=Path('E:/CompetitorRender/SS_01a1f6a7_20261120');U=Path('E:/CompetitorRender/SSCity_01a1f316_20261120/官方DLC_0554')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
plan=read(E/'来源证据/Night20_精确索引与缓存计划.json');rows=[r for r in read(U/'bundle_rows_GR.json') if r['id'] in plan['uncached_logical_ids']]
assert len(rows)==14 and sum(r['size'] for r in rows)<13*2**20 and all(not r['vfs'] for r in rows)
assert shutil.disk_usage('D:/').free>=5*2**30 and shutil.disk_usage(E).free>2*2**30
module_path=Path(__file__).with_name('ss_city_dlc_assemble_01a1f316_20261120.py');spec=importlib.util.spec_from_file_location('verified_ss_assembler',module_path);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
records=[]
for b in rows:
    assert re.fullmatch('[0-9a-f]{32}',b['hash']) and b['group']=='G'
    p=E/'静态引用补源/physical/G'/b['hash'];receipt=p.with_suffix('.receipt.json');p.parent.mkdir(parents=True,exist_ok=True)
    url=f"https://ss-global-cdn.akamaized.net/assets/bundle/1.27.200.5155/G/Android/{b['hash']}"
    if receipt.exists():
        record=read(receipt);assert record['accepted'] and record['url']==url and sha(p)==record['sha256']
    else:
        assert not p.exists()
        run=subprocess.run(['curl.exe','-sS','--fail-with-body','--location','--proto','=https','--proto-redir','=https','--connect-timeout','15','--max-time','45','--max-filesize',str(b['size']+1024),'-D',str(p.with_suffix('.headers.txt')),'-o',str(p),'-w','%{json}',url],capture_output=True,encoding='utf-8',errors='replace')
        try:meta=json.loads(run.stdout)
        except ValueError:meta={}
        raw=p.read_bytes() if p.exists() else b'';accepted=run.returncode==0 and meta.get('http_code')==200 and len(raw)==b['size'] and zlib.crc32(raw)==b['crc']
        record={'at':datetime.now().astimezone().isoformat(),'catalog':b,'url':url,'path':str(p),'http':meta.get('http_code'),'exit':run.returncode,'actual_bytes':len(raw),'crc32':zlib.crc32(raw),'sha256':hashlib.sha256(raw).hexdigest(),'accepted':accepted,'error':run.stderr[:400]};receipt.write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf-8')
        print(json.dumps({'id':b['id'],'http':record['http'],'bytes':len(raw),'accepted':accepted},ensure_ascii=False),flush=True)
        if not accepted:
            (E/'静态引用补源/阻塞回执.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf-8');raise SystemExit(2)
    raw=p.read_bytes();assert len(raw)==b['size'] and zlib.crc32(raw)==b['crc'];bundle,proof=module.unwrap(raw)
    target=E/'静态引用补源/logical/G'/f"{b['id']}.unity3d";target.parent.mkdir(parents=True,exist_ok=True)
    if target.exists():assert target.read_bytes()==bundle
    else:target.write_bytes(bundle)
    records.append({'catalog':b,'source_path':str(p),'physical_receipt':str(receipt),'path':str(target),'sha256':sha(target),'original_member_CRC_verified':True,**proof})
out=E/'静态引用补源/原逻辑补源.json';out.write_text(json.dumps({'at':datetime.now().astimezone().isoformat(),'records':records,'count':len(records),'new_APK_downloaded':False,'source_UnityFS_payload_unchanged':True,'qualified_count':0},ensure_ascii=False,indent=2),encoding='utf-8');print('DONE',out,flush=True)
