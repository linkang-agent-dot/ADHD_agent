from night import *
d=B/'trial'/'2026-12-17'; info=get(d/'snapshot.json')
cached=B/'scan'/info['sha'][:10]
assert get(cached/'scan.json')['sha']==info['sha']
shutil.copytree(cached,d/'assets-check',dirs_exist_ok=True)
sources(d,info)
print('inputs',len(get(d/'review-diffs.json')['files']),flush=True)
with cf.ThreadPoolExecutor(3) as ex:
 for f in cf.as_completed([ex.submit(assess,d,k,info,750) for k in fixed.NAMES]):
  v=f.result();print(v['status'],len(v.get('checks',[])),flush=True)
report(d)
