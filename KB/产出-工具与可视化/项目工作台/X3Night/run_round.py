from night import *
d=B/'trial'/NOW().date().isoformat();d.mkdir(exist_ok=True,parents=True)
info=snapshot(d)
print(info['sha'],len(info['commits']),flush=True)
context(d,info);sources(d,info);fixed.prep(d,info)
print('inputs',len(get(d/'review-diffs.json')['files']),flush=True)
with cf.ThreadPoolExecutor(3) as ex:
 for f in cf.as_completed([ex.submit(assess,d,k,info,950) for k in fixed.NAMES]):
  v=f.result();print(v['status'],len(v.get('checks',[])),flush=True)
report(d)
