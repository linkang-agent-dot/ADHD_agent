"""Read-only SS source/config API access with credential-safe curl stdin and owned E outputs."""
import argparse,json,os,subprocess
from pathlib import Path
from datetime import datetime
from urllib.parse import unquote,quote
ap=argparse.ArgumentParser();ap.add_argument('action',choices=['projects','entries','download','schema','me']);ap.add_argument('--project',default='State_of_Survival');ap.add_argument('--path',default='');ap.add_argument('--url',default='');ap.add_argument('--quiet',action='store_true');ap.add_argument('--max-bytes',type=int,default=4*2**20);ap.add_argument('--out',type=Path,required=True);a=ap.parse_args()
root=Path('E:/CompetitorRender/SSCity_01a1f316_20261120').resolve();out=a.out.resolve();assert out.is_relative_to(root) and not out.exists()
key=os.environ.get('GAMELAB_APP_KEY')
if not key and os.name=='nt':
 import winreg
 with winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Environment') as env:key=winreg.QueryValueEx(env,'GAMELAB_APP_KEY')[0]
assert key,'GAMELAB_APP_KEY unavailable';base='https://gamelab.tap4fun.com';params={}
if a.action=='schema':endpoint='/openapi.json'
elif a.action=='me':endpoint='/api/me'
elif a.action=='projects':endpoint='/api/projects'
elif a.action=='entries':endpoint='/api/projects/'+quote(a.project,safe='')+'/entries';params={'path':a.path} if a.path else {}
else:
 endpoint=a.url.removeprefix(base);assert endpoint.startswith('/api/game-files/'),'Only observed gamelab file URLs';decoded=unquote(endpoint).lower();assert not any(x in decoded for x in ['.apk','.xapk','.apks','.aab']),'No game APK downloads';assert 0<a.max_bytes<=4*2**20
out.parent.mkdir(parents=True,exist_ok=True);cmd=['curl.exe','-sS','--fail-with-body','--location','--connect-timeout','15','--max-time','50','-H','@-','-o',str(out),'-w','%{json}']
if a.action=='download':cmd+=['--max-filesize',str(a.max_bytes)]
if params:
 cmd+=['-G']
 for k,v in params.items():cmd+=['--data-urlencode',k+'='+v]
cmd.append(base+endpoint);r=subprocess.run(cmd,input='Authorization: Bearer '+key+'\n',capture_output=True,encoding='utf-8',errors='replace',timeout=55)
try:meta=json.loads(r.stdout)
except ValueError:meta={}
receipt={'at':datetime.now().astimezone().isoformat(),'endpoint':endpoint,'params':params,'http':meta.get('http_code'),'exit':r.returncode,'bytes':out.stat().st_size if out.exists() else 0,'seconds':meta.get('time_total'),'output':str(out),'error':r.stderr.strip()};out.with_suffix(out.suffix+'.receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(receipt,ensure_ascii=False));raise SystemExit(r.returncode)
