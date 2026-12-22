"""Inspect/cancel only Google's optional game sign-in, without retaining account UI/text."""
import argparse,json,os,re,subprocess
from pathlib import Path
ap=argparse.ArgumentParser(__doc__)
for k in ['job','serial']:ap.add_argument('--'+k,required=True)
ap.add_argument('--execute',action='store_true');ap.add_argument('--out',type=Path,required=True);a=ap.parse_args()
awm=str(Path(os.environ['LOCALAPPDATA'])/'awm/bin/awm.exe')
def call(*args):return subprocess.check_output([awm,*args],encoding='utf-8')
def own():
    s=json.loads(call('status',a.job,'--json'));assert s['state']=='running' and s['device']['serial']==a.serial
    d=next(d for d in json.loads(call('devices','--json')) if d['serial']==a.serial);assert d.get('job')==a.job
own();data=json.loads(call('device','ui',a.serial,'--json'));matches=[]
rid='com.google.android.gms.optional_games:id/signin_cancel_button'
def walk(v):
    if isinstance(v,dict):
        n={str(k).lower().replace('_','').replace('-',''):x for k,x in v.items()}
        if n.get('resourceid')==rid:
            matches.append({k:n.get(k) for k in ['resourceid','package','class','bounds','clickable','enabled']})
        for x in v.values():walk(x)
    elif isinstance(v,list):
        for x in v:walk(x)
walk(data)
receipt={'job':a.job,'serial':a.serial,'selector':rid,'matches':matches,'executed':False,'account_text_retained':False}
if a.execute:
    assert len(matches)==1 and matches[0]['package']=='com.google.android.gms'
    m=matches[0];assert str(m['clickable']).lower()=='true' and str(m['enabled']).lower()=='true'
    b=m['bounds']
    if isinstance(b,str):p=list(map(int,re.findall(r'\d+',b)))
    elif isinstance(b,dict):p=[b[k] for k in ['left','top','right','bottom']]
    elif isinstance(b,list):p=b
    else:assert False,'Unsupported native bounds shape'
    assert len(p)==4 and 0<=p[0]<p[2] and 0<=p[1]<p[3]
    own();call('device','tap',a.serial,str((p[0]+p[2])//2),str((p[1]+p[3])//2));receipt['executed']=True
assert not a.out.exists();a.out.parent.mkdir(parents=True,exist_ok=True)
a.out.write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(receipt,ensure_ascii=False))
