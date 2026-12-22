import sys,json,subprocess,datetime,concurrent.futures
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
P=Path(__file__).resolve().parent
NOW=datetime.datetime.now().astimezone().replace(microsecond=0)
def query(name,start,end,expr):
    args=['logcli','query','--addr=http://47.254.84.111:3100','--org-id=1090-x3-9a0d24f0','--from='+start.isoformat(),'--to='+end.isoformat(),'--limit=1000','--output=jsonl','--quiet',expr]
    cp=subprocess.run(args,capture_output=True,encoding='utf-8',errors='replace',timeout=120)
    if cp.returncode:raise RuntimeError(cp.stderr[:1000])
    lines=cp.stdout.splitlines()
    if len(lines)>=1000:
        mid=start+(end-start)/2
        if (end-start).total_seconds()<2:raise RuntimeError('1000 records within 2 seconds')
        return query(name+'a',start,mid,expr)+query(name+'b',mid,end,expr)
    (P/(name+'.jsonl')).write_text(cp.stdout,encoding='utf-8')
    (P/(name+'.meta.json')).write_text(json.dumps(dict(start=start.isoformat(),end=end.isoformat(),expr=expr,rows=len(lines),exit=cp.returncode),ensure_ascii=False,indent=2),encoding='utf-8')
    print(name,len(lines),flush=True)
    return [json.loads(s) for s in lines]
def claims():
    jobs=[]
    for day in [13,14,15,16]:
        start=datetime.datetime(2026,11,day,tzinfo=NOW.tzinfo)
        if day==13:start=start.replace(hour=8)
        end=min(start.replace(hour=0)+datetime.timedelta(days=1),NOW)
        jobs.append(('claim_'+str(day),start,end,'{env="prod",type="app/v1",module="PlayService"} |= "GetCardBookReward bookCfgID:1081002"'))
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        fs=[pool.submit(query,*j) for j in jobs]
        for f in concurrent.futures.as_completed(fs):f.result()
    print('CUTOFF',NOW.isoformat(),flush=True)
def recent():
    start=datetime.datetime(2026,11,16,10,tzinfo=NOW.tzinfo)
    jobs=[]
    while start<NOW:
        end=min(start+datetime.timedelta(minutes=10),NOW)
        expr='{env="prod",type="bi/v1",tbName="user_asset"} |~ "Card_112326|Card_112327|Card_112328|Card_112329|Card_112330|Card_112331"'
        jobs.append(('recent_cards_'+start.strftime('%H%M'),start,end,expr));start=end
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        fs=[pool.submit(query,*j) for j in jobs]
        for f in concurrent.futures.as_completed(fs):f.result()
    print('CUTOFF',NOW.isoformat(),flush=True)
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='orders':
        query('all_orders_live',datetime.datetime(2026,11,16,10,tzinfo=NOW.tzinfo),datetime.datetime(2026,11,16,11,18,tzinfo=NOW.tzinfo),'{env="prod",type="bi/v1",tbName="user_order"} |~ "2081001|2081002|2081003|2081004|2081005|2081006|2081007"')
    else:
        {'claims':claims,'recent':recent}[sys.argv[1] if len(sys.argv)>1 else 'claims']()
