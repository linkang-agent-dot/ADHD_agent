"""Stage and submit one bounded official-source probe without a device or installs."""
import argparse,hashlib,json,os,re,subprocess,sys,zlib
from pathlib import Path
R=Path(__file__).resolve().parent.parent
A=R/'美术资产/交付暂存/D主城特效_20261120/01a1f788'
E=Path('E:/CompetitorRender/DCityFX_01a1f788_20261120')
ap=argparse.ArgumentParser();g=ap.add_mutually_exclusive_group();g.add_argument('--closure',action='store_true');g.add_argument('--default',action='store_true');g.add_argument('--retry-default',action='store_true');args=ap.parse_args()
label='default_retry' if args.retry_default else ('default' if args.default else ('closure' if args.closure else 'root'))
P=E/(label+'_fetch_input');P.mkdir(exist_ok=True)
d=json.loads((A/'scope.json').read_text(encoding='utf-8'))
r=next(x for x in d['records'] if x.get('skin_id')=='40001')
selected=json.loads((A/'closure_cache_inventory.json').read_text(encoding='utf-8'))['missing'] if args.closure else r['root_bundles']
if args.default:
    candidate=json.loads((A/'default_city_candidate.json').read_text(encoding='utf-8'))
    roots=[Path('D:/gamelab_cache/last_war/city_dlc_20261119/original_cdn'),Path('D:/gamelab_cache/last_war/city_dlc_20261119/half_01a1f316/original_cdn'),E/'root_fetch_result/out',E/'closure_fetch_result/out']
    selected=[];existing=[]
    for b in candidate['closure']:
        p=next((q/b['name'] for q in roots if (q/b['name']).is_file() and (q/b['name']).stat().st_size==b['size'] and zlib.crc32((q/b['name']).read_bytes())==b['crc']),None)
        if p:existing.append(dict(b,path=str(p)))
        else:selected.append(b)
    (A/'default_cache_inventory.json').write_text(json.dumps(dict(existing=existing,missing=selected),indent=2),encoding='utf-8')
if args.retry_default:
    failures={x['name'] for x in json.loads((E/'default_fetch_result/out/receipt.json').read_text()) if not x['accepted']}
    selected=[x for x in json.loads((A/'default_cache_inventory.json').read_text())['missing'] if x['name'] in failures]
(P/'sources.json').write_text(json.dumps(selected),encoding='utf-8')
code='''import json,subprocess,hashlib,zlib
from pathlib import Path
out=Path('out');out.mkdir(exist_ok=True)
results=[]
for b in json.loads(Path('sources.json').read_text()):
 p=out/b['name'];url='https://lastwar-cdn.akamaized.net/hotupdate/com.fun.lastwar.gp/Android/'+b['name']
 r=subprocess.run(['curl','-sS','--fail-with-body','-L','--connect-timeout','10','--max-time','30','--max-filesize',str(b['size']+1024),'-o',str(p),'-w','%{http_code}',url],capture_output=True,encoding='utf-8',errors='replace')
 data=p.read_bytes() if p.exists() else b''
 results.append(dict(name=b['name'],url=url,http=r.stdout,exit=r.returncode,bytes=len(data),sha256=hashlib.sha256(data).hexdigest(),crc=zlib.crc32(data),accepted=r.returncode==0 and len(data)==b['size'] and zlib.crc32(data)==b['crc'],error=r.stderr))
(out/'receipt.json').write_text(json.dumps(results,indent=2))
print(json.dumps(results))
raise SystemExit(0 if all(x['accepted'] for x in results) else 2)
'''
(P/'fetch.py').write_text(code,encoding='utf-8',newline='\n')
AWM=str(Path.home()/'AppData/Local/awm/bin/awm.exe')
jobfile=A/('remote_source_job.json' if label=='root' else 'remote_'+label+'_job.json')
assert not jobfile.exists(),'Inspect existing job; do not duplicate'
env=dict(os.environ);temp=E/'awm_temp';temp.mkdir(exist_ok=True);env.update(TEMP=str(temp),TMP=str(temp))
cmd=[AWM,'run','--dir',str(P),'--no-git','--worker','mac13','--workspace','d-cityfx-source-01a1f788-'+label,'--output','out/**','--timeout','3m','--detach','--','python3','fetch.py']
p=subprocess.run(cmd,capture_output=True,encoding='utf-8',errors='replace',env=env)
ids=re.findall(r'\b\d{8}-\d{6}-[0-9a-f]{6}\b',p.stdout+'\n'+p.stderr)
(A/('remote_'+label+'_submission.json')).write_text(json.dumps(dict(command=cmd,exit=p.returncode,stdout=p.stdout,stderr=p.stderr),indent=2),encoding='utf-8')
assert p.returncode==0 and ids,(p.stdout,p.stderr)
result=dict(job=ids[-1],input=str(P),devices_used=0,game_installs=0)
jobfile.write_text(json.dumps(result,indent=2),encoding='utf-8');print(json.dumps(result))
