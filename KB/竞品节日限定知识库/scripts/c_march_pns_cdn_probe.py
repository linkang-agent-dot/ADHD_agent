"""Bounded source-only checks against exact manifest filenames and configured official CDNs."""
import argparse, hashlib, json, subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from datetime import datetime

DEST=Path(r'E:\CompetitorRender\C_01a1f6a7_20261120\sources')
OLD=Path(r'D:\gamelab_cache\pns_night_01a1f316_20261119')

def probe(spec):
    label,url,expected=spec
    target=DEST/'cdn_probe'/label
    target.parent.mkdir(parents=True,exist_ok=True)
    if target.exists():raise RuntimeError('Evidence already exists: '+str(target))
    run=subprocess.run(['curl.exe','-sS','--connect-timeout','5','--max-time','18','--max-filesize',str(4*1024**2),'-o',str(target),'-w','%{json}',url],capture_output=True,encoding='utf-8',errors='replace',timeout=23)
    meta=json.loads(run.stdout or '{}')
    data=target.read_bytes() if target.exists() else b''
    result={'url':url,'file':str(target),'http':meta.get('http_code'),'exit':run.returncode,'bytes':len(data),'seconds':meta.get('time_total'),'md5':hashlib.md5(data).hexdigest(),'expected_md5':expected,'error':run.stderr}
    result['matched']=meta.get('http_code')==200 and bool(expected) and result['md5'].lower()==expected.lower()
    target.with_suffix(target.suffix+'.receipt.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False),flush=True)
    return result

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--revision',required=True);args=ap.parse_args()
    config=json.loads((OLD/'ztmslg_2022_server_live.json').read_text(encoding='utf-8'))
    row=json.loads((DEST/'pns_tail_dlc_plan.json').read_text(encoding='utf-8'))['plans'][0]
    entry=row['matches'][0]
    specs=[]
    for cdn in ['cdn','cdn2']:
        for kind,name in [('guid',entry['guidName']),('native',row['manifest_filename'])]:
            specs.append((args.revision+'_'+cdn+'_'+kind+'.bundle',config[cdn].rstrip('/')+'/'+name,entry['md5']))
        specs.append((args.revision+'_'+cdn+'_Version.txt',config[cdn].rstrip('/')+'/Version.txt',None))
    with ThreadPoolExecutor(max_workers=3) as pool:results=list(pool.map(probe,specs))
    (DEST/f'cdn_probe_{args.revision}.json').write_text(json.dumps({'at':datetime.now().astimezone().isoformat(),'results':results},ensure_ascii=False,indent=2),encoding='utf-8')
    print('MATCHED',sum(r['matched'] for r in results))

if __name__=='__main__':main()
