from pathlib import Path
import concurrent.futures,datetime,json,subprocess
R=Path(__file__).parent;B=r'C:\Users\linkang\bin\logcli\logcli.exe'
def z(d):return d.isoformat(timespec='seconds').replace('+00:00','Z')
def pull(start,end,kind,expression,depth=0):
 args=[B,'--addr=http://47.254.84.111:3100','--org-id=1090-x3-9a0d24f0','--timezone=UTC','--output=jsonl','--quiet','query','--from='+z(start),'--to='+z(end),'--limit=1000','--forward',expression]
 p=subprocess.run(args,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=110);name=kind+'_'+start.strftime('%m%d_%H%M%S')+'_'+end.strftime('%m%d_%H%M%S');(R/(name+'.jsonl')).write_bytes(p.stdout);(R/(name+'.stderr')).write_bytes(p.stderr)
 lines=p.stdout.splitlines();receipt={'name':name,'from':z(start),'to':z(end),'exit_code':p.returncode,'lines':len(lines),'query':expression,'complete':p.returncode==0 and len(lines)<1000}
 (R/(name+'.receipt.json')).write_text(json.dumps(receipt,indent=2),encoding='utf-8');print(receipt,flush=True)
 if len(lines)>=1000 and depth<8:
  mid=start+(end-start)/2;return pull(start,mid,kind,expression,depth+1)+pull(mid,end,kind,expression,depth+1)
 return [receipt]
base=datetime.datetime(2026,11,20,16,tzinfo=datetime.timezone.utc);stop=datetime.datetime(2026,11,23,11,tzinfo=datetime.timezone.utc)
queries={'prepare':'{env="prod",type="app/v1",module="PlayService"} |= "PrepareGiftCouponReq"','coupon_states':'{env="prod",type="app/v1",module="PlayService"} |~ "GiftCouponPack|CancelGiftCouponReq"'}
jobs=[]
for kind,q in queries.items():
 s=base
 while s<stop:
  e=min(s+datetime.timedelta(hours=8),stop);jobs.append((s,e,kind,q));s=e
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:results=[x for r in pool.map(lambda t:pull(*t),jobs) for x in r]
(R/'loki_receipts.json').write_text(json.dumps(results,indent=2),encoding='utf-8');print('DONE',len(results),sum(x['lines'] for x in results),all(x['complete'] for x in results),flush=True)
