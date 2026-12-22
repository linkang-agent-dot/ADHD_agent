"""Bounded, credential-safe read-only health check under this D task's explicit daytime authorization."""
import json,os,subprocess
from datetime import datetime
from pathlib import Path
A=Path(__file__).resolve().parent.parent/'美术资产/交付暂存/D主城特效_20261120/01a1f788'
key=os.environ.get('GAMELAB_APP_KEY')
if not key:
    import winreg
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Environment') as env:key=winreg.QueryValueEx(env,'GAMELAB_APP_KEY')[0]
assert key
stamp=datetime.now().strftime('%Y%m%d_%H%M%S');rows=[]
for name,endpoint in [('me','/api/me'),('projects','/api/projects')]:
    out=A/('gamelab_'+stamp+'_'+name+'.json');assert not out.exists()
    r=subprocess.run(['curl.exe','-sS','--fail-with-body','--connect-timeout','10','--max-time','25','--max-filesize',str(2*2**20),'-H','@-','-o',str(out),'-w','%{http_code}','https://gamelab.tap4fun.com'+endpoint],input='Authorization: Bearer '+key+'\n',capture_output=True,encoding='utf-8',errors='replace',timeout=30)
    row=dict(at=datetime.now().astimezone().isoformat(),endpoint=endpoint,http=r.stdout,exit=r.returncode,error=r.stderr,output=str(out));rows.append(row)
    if r.returncode:break
(A/('gamelab_'+stamp+'_receipt.json')).write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(rows,ensure_ascii=False))
