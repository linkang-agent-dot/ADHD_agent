# 只读 Loki：折扣券相关告警/日志（生产 PlayService），原始 jsonl 存 scratchpad，汇总写本目录 l01_loki_discount.json
import concurrent.futures,datetime,json,subprocess,re,collections,sys
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
OUT=Path(__file__).parent;RAW=Path(r'C:\Users\linkang\AppData\Local\Temp\claude\0f011dc563f1abbd\5a9444a2-8527-493e-a161-dbcd2420d8c8\scratchpad\loki')
B=r'C:\Users\linkang\bin\logcli\logcli.exe'
def z(d):return d.isoformat(timespec='seconds').replace('+00:00','Z')
PAT='discount item|restore lost discount flag|NotifyDelivery underpaid|CouponRebate|ErrCodeGiftDiscount'
def pull(s,e,depth=0):
 args=[B,'--addr=http://47.254.84.111:3100','--org-id=1090-x3-9a0d24f0','--timezone=UTC','--output=jsonl','--quiet','query','--from='+z(s),'--to='+z(e),'--limit=1000','--forward','{env="prod",type="app/v1",module="PlayService"} |~ "'+PAT+'"']
 p=subprocess.run(args,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=170)
 lines=p.stdout.decode('utf-8','replace').splitlines();name=s.strftime('%m%d_%H%M')+'_'+e.strftime('%m%d_%H%M')
 (RAW/(name+'.jsonl')).write_text('\n'.join(lines),encoding='utf-8')
 r={'from':z(s),'to':z(e),'exit':p.returncode,'lines':len(lines),'err':p.stderr.decode('utf-8','replace')[-300:]}
 if len(lines)>=1000 and depth<6:
  m=s+(e-s)/2;return pull(s,m,depth+1)+pull(m,e,depth+1)
 r['complete']=p.returncode==0 and len(lines)<1000;r['rows']=lines;return [r]
base=datetime.datetime(2026,11,16,0,tzinfo=datetime.timezone.utc);stop=datetime.datetime(2026,11,24,12,tzinfo=datetime.timezone.utc)
jobs=[];s=base
while s<stop:
 e=min(s+datetime.timedelta(hours=12),stop);jobs.append((s,e));s=e
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:res=[x for r in pool.map(lambda t:pull(*t),jobs) for x in r]
cat=collections.Counter();samples=collections.defaultdict(list)
for r in res:
 for l in r.pop('rows'):
  try:line=json.loads(l).get('line','')
  except Exception:line=l
  for k in ['discount item','restore lost discount flag','NotifyDelivery underpaid','CouponRebate: failed','CouponRebate: cap','CouponRebate: player','ErrCodeGiftDiscount']:
   if k.lower() in line.lower():
    cat[k]+=1
    if len(samples[k])<5:samples[k].append(line[:600])
    break
summary={'window_utc':[z(base),z(stop)],'pattern':PAT,'chunks':res,'all_complete':all(r.get('complete') for r in res),'counts':cat,'samples':samples}
(OUT/'l01_loki_discount.json').write_text(json.dumps(summary,ensure_ascii=False,indent=1),encoding='utf-8')
print(json.dumps({'complete':summary['all_complete'],'counts':cat,'chunks':[(r['from'],r['lines'],r['exit']) for r in res]},ensure_ascii=False))
for k,v in samples.items():
 print('==',k);[print('  ',x[:400]) for x in v]
