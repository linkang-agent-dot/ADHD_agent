from night import *
import importlib.util,tempfile
spec=importlib.util.spec_from_file_location('weekly',KB/'方法论/tools/x3_commit_review_scan.py')
w=importlib.util.module_from_spec(spec);spec.loader.exec_module(w)
c=fixed.catalog()
body='\n'.join(k+' | 未核 | 本轮测试范围未含此项' for l in c.values() for k in l)
assert w.complete_review(body) and not w.complete_review(body[4:]) and not w.complete_review(body+'\n'+body.splitlines()[1])
with tempfile.TemporaryDirectory() as tmp:
 d=Path(tmp);write(d/'checklist.json',c)
 i=dict(sha='0'*40,day='2026-12-17')
 write(d/'assets-check/scan.json',dict(sha=i['sha'],staticVideos=['risk'],unmatched=[],videos=[]))
 for role in c:
  checks=[dict(item=k,basis='测试版本:123',actual='样例证据',verdict='未核') for k in c[role]]
  v=dict(i,summary='自测',status='partial',checks=checks)
  validate(d,role,i,v)
  for x in [dict(v,status='pass'),dict(v,checks=checks[1:]),dict(v,checks=checks[:-1]+checks[:1]),dict(v,checks=[dict(ch,basis='') for ch in checks])]:
   try:validate(d,role,i,x)
   except ValueError:continue
   raise AssertionError('gate did not reject '+role)
  print(role,len(checks),'OK')
 print('weekly validation OK')

