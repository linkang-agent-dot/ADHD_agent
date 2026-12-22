"""Frozen H/T rehearsal audit: named cells and semantic Reward groups."""
import collections,csv,io,json,os,subprocess,sys
from pathlib import Path
sys.path.insert(0,r'C:\ADHD_agent\KB\方法论\tools')
from x3_restore_inflight import Reader
O=Path(__file__).parent
W=Path(r'D:\X3Worktrees\main-upgrade-df-20261105-1358')
B='bdd72bf4a31df9b605b667151810b103e9fcb486';H='ef3fedabe6ca7e258ecf5afd08da5bc69e8e7304';T='ed2f1637a098764b609bc733af2d2f75a4850f0a';M='b6510d3d8d23d4d887a0beaa8347d198446d7a83'
R=Reader(['git','-C',str(W)],dict(os.environ,GIT_OPTIONAL_LOCKS='0'))
def parse(raw,p):
 if raw is None:return {}
 rs=list(csv.reader(io.StringIO(raw.decode('utf-8-sig')),delimiter='\t'))
 if p.endswith('i18n/Text__Text.tsv'):
  d={}
  for r in rs[3:]:
   if len(r)>=19:
    for key in r[0].split('|'):
     if key.strip(): d[key.strip()]={str(i):v for i,v in enumerate(r[3:19])}
  return d
 if p.endswith('Reward__Reward.tsv'):
  d=collections.defaultdict(collections.Counter)
  for r in rs[6:]:
   if len(r)>1 and r[0].isdigit():
    while r and not r[-1]:r.pop()
    d[r[1]][tuple(r[1:])]+=1
  return dict(d)
 if len(rs)<6:return {}
 fields=[v or '__empty_col_'+str(i) for i,v in enumerate(rs[5])];d={}
 assert len(fields)==len(set(fields)),p
 for r in rs[6:]:
  if r and r[0]:
   assert r[0] not in d,(p,r[0])
   assert not any(r[len(fields):]),p
   d[r[0]]=dict(zip(fields,r+['']*len(fields)))
 return d
paths=set()
for ref in (H,T):
 paths.update(subprocess.check_output(['git','-C',str(W),'diff','--name-only',B,ref,'--','gdconfig/tsv']).decode().splitlines())
issues=[];decisions=[];checks=0
for p in sorted(paths):
 b,h,t,m=[parse(R.get(ref+':'+p),p) for ref in (B,H,T,M)]
 for k in b.keys()|h.keys()|t.keys()|m.keys():
  bv,hv,tv,mv=[d.get(k) for d in (b,h,t,m)]
  if p.endswith('Reward__Reward.tsv') or hv is None or tv is None:
   expected=tv if hv==bv else hv if tv==bv or hv==tv else 'CONFLICT'
   checks+=1
   if expected=='CONFLICT' and p.endswith('Reward__Reward.tsv') and k in {str(i) for i in range(92501,92511)}:
    expected=tv;decisions.append({'table':p,'group':k,'decision':'formal T revision replaces old wine prototype; full group proof H_T_manual_resolution.json'})
   if mv!=expected:issues.append({'table':p,'row':k,'reason':'group/existence','B':str(bv)[:200],'H':str(hv)[:200],'T':str(tv)[:200],'M':str(mv)[:200]})
   continue
  if mv is None:issues.append({'table':p,'row':k,'reason':'missing'});continue
  for f in set(bv or {})|set(hv)|set(tv)|set(mv):
   bi,hi,ti,mi=[v.get(f,'') if v else '' for v in (bv,hv,tv,mv)]
   expected=ti if hi==bi else hi if ti==bi or hi==ti else None
   checks+=1
   if expected is None and p.endswith('ActvOnline__ActvOnline.tsv') and k=='109301' and f in ('ItemRecycle','列1'):
    expected=ti;decisions.append({'table':p,'row':k,'field':f,'decision':'formal 11-03 recycle revision'})
   if mi!=expected:issues.append({'table':p,'row':k,'field':f,'B':bi,'H':hi,'T':ti,'M':mi})
R.close()
out={'B':B,'H':H,'T':T,'M_tree':M,'tables':len(paths),'checks':checks,'decisions':decisions,'unexpected':issues,'passed':not issues}
(O/'M_named_threeway_audit.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'tables':len(paths),'checks':checks,'unexpected':len(issues),'decisions':len(decisions)},ensure_ascii=False));print(json.dumps(issues[:6],ensure_ascii=False)[:3000])
sys.exit(bool(issues))
