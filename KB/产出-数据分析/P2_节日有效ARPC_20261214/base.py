from api import *
sys.path.insert(0,r'C:\ADHD_agent\KB\方法论\tools')
import p2_festival_window_arpc as t
raw=json.loads(next(P('..').glob('X3_节日持续*/p2_raw.json')).read_text(encoding='utf8'))
days=collections.defaultdict(set);forms=collections.defaultdict(lambda:collections.defaultdict(dict))
for wk,us in raw.items():
 for u,s in us.items():
  for x in s.split(','):
   i,f,v=x.split('|');d=dt.date.fromisoformat(wk)+dt.timedelta(days=int(i)-1)
   if float(v)>0:
    days[d].add(u)
    if f in [a[0] for a in t.ACTIVITY]:forms[f][d][u]=float(v)
out=[]
for f,ds in forms.items():
 runs=[]
 for d in sorted(ds):
  if not runs or (d-runs[-1][-1]).days>3:runs.append([])
  runs[-1].append(d)
 for run in runs:
  if (run[-1]-run[0]).days!=6:continue
  den=len(set.union(*(days[d] for d in run)));b=collections.defaultdict(list)
  for d in run:
   for u,v in ds[d].items():b[u].append(v)
  R=sum(map(sum,b.values()))
  if R<5000:continue
  p=sum(sum(a)*(sum(a)**2/sum(v*v for v in a)-1)/6 for a in b.values())/R
  out.append([str(run[0]),f,len(b),den,R,R/den/7,p])
out.sort();P('base.json').write_text(json.dumps(out))
print(len(out),collections.Counter(r[1] for r in out),flush=True)
print(' '.join(r[0][5:]+r[1] for r in out),flush=True)
