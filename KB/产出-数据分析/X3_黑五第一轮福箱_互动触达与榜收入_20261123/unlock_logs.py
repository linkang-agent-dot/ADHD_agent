import json,sys,shutil,subprocess
from datetime import datetime,timedelta,timezone
from concurrent.futures import ThreadPoolExecutor,as_completed
from query import ROOT
sys.stdout.reconfigure(encoding='utf-8')
exe=shutil.which('logcli');assert exe
players=json.loads((ROOT/'rank_reach_summary.json').read_text(encoding='utf-8'))['rows']
opens=json.loads((ROOT/'bf_opens.json').read_text(encoding='utf-8'))
uid={r['user_id'] for r in players};srv='|'.join(sorted({r['sid'] for r in opens if r['user_id'] in uid}))
expression='{env="prod",type="app/v1",module="PlayService",serverid=~"'+srv+'"} |= "HeroClubInteractLayerUnlock success, heroCfgID:1047,"'
folder=ROOT/'unlock_logs';folder.mkdir(exist_ok=True)
def run(a,b):
    args=[exe,'query','--addr=http://47.254.84.111:3100','--org-id=1090-x3-9a0d24f0','--from='+a.isoformat().replace('+00:00','Z'),'--to='+b.isoformat().replace('+00:00','Z'),'--limit=1000','--output=jsonl','--quiet',expression]
    r=subprocess.run(args,capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=180)
    name=a.strftime('%Y%m%d')
    (folder/(name+'.jsonl')).write_text(r.stdout,encoding='utf-8')
    (folder/(name+'.stderr.txt')).write_text(r.stderr,encoding='utf-8')
    n=len(r.stdout.strip().splitlines()) if r.stdout.strip() else 0
    print(name,'exit',r.returncode,'lines',n,'sample',r.stdout[:800] if n else r.stderr[:180],flush=True)
    return dict(day=name,exit=r.returncode,lines=n,from_time=a.isoformat(),to_time=b.isoformat())
a=datetime(2026,11,13,tzinfo=timezone.utc);end=datetime.now(timezone.utc);jobs=[]
while a<end:
    b=min(a+timedelta(days=1),end);jobs.append((a,b));a=b
res=[]
with ThreadPoolExecutor(max_workers=3) as pool:
    fs=[pool.submit(run,a,b) for a,b in jobs]
    for f in as_completed(fs):
        try:res.append(f.result())
        except Exception as e: print('ERROR',str(e),flush=True)
(folder/'queries.json').write_text(json.dumps({'query':expression,'days':res},ensure_ascii=False,indent=2),encoding='utf-8')
