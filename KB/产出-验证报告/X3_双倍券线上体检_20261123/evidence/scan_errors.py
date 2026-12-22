from pathlib import Path
R=Path(__file__).parent
s=(R/'scan_loki.py').read_text(encoding='utf-8-sig');exec(compile(s[:s.index('base=datetime')],str(R/'scan_loki.py'),'exec'))
base=datetime.datetime(2026,11,20,16,tzinfo=datetime.timezone.utc);stop=datetime.datetime(2026,11,23,11,tzinfo=datetime.timezone.utc);jobs=[]
s=base
while s<stop:
 e=min(s+datetime.timedelta(hours=8),stop);jobs.append((s,e,'coupon_errors','{env="prod",type="app/v1",module="PlayService"} |~ "Coupon pack|Gift coupon|coupon pack|gift coupon"'));s=e
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:results=[x for r in pool.map(lambda t:pull(*t),jobs) for x in r]
(R/'loki_error_receipts.json').write_text(json.dumps(results,indent=2),encoding='utf-8');print('DONE',len(results),sum(x['lines'] for x in results),all(x['complete'] for x in results),flush=True)
