from compareall import *
import math
prev={u:money([u],False)[0] for u in A}
def hero(u):
 c=prev[u];return (c['英雄系']+c['英雄皮肤'])/c.total()
def seq(t):
 return {r['user_id']:[(k,float(v),int(l)) for k,v,l in [it.split(':') for it in r['chain'].split('|')]] for r in load('seq'+t+'.json')}
def analysis(t):
 b=seq(t);assert all(abs(sum(y[1] for y in a)-U[t][u]['rev'])<.1 for u,a in b.items())
 print(t,'dists')
 for group0 in [list(b.values()),[a for a in b.values() if a[0][1]<=3],[a for a in b.values() if a[0][1]>=9]]:
  print(rnd([len(group0),mean(len(a) for a in group0),med(len(a) for a in group0),mean(len(a)>1 for a in group0),mean(any(p[2]<=1800 for p in a[1:]) for a in group0),mean(any(p[1]>=49 for p in a[1:]) for a in group0),mean(any(p[1]>=99 for p in a) for a in group0),mean(sum(p[1] for p in a[1:]) for a in group0)]))
 m=C();n=C()
 for a in b.values():
  for k,v,l in a:m[k]+=v
  n.update(set(k for k,v,l in a))
 print('top',[(k,round(v),n[k]) for k,v in m.most_common(6)])
 print('consumption',[(k,round(sum(v for a in b.values() for _,v,_ in a if k<=v<h)/m.total(),3)) for k,h in [(0,5),(5,20),(20,49),(49,99),(99,99999)]])
 return b
def levels():
 lv={r['user_id']:r['levels'] for r in load('lvhistory.json') if r['user_id'] in A}
 sh={r['user_id']:r['events'] for r in load('shovelhistory.json') if r['user_id'] in A}
 for u in A:
  r=x[u];fp=r['fp'] or '9999';z=[(int(k),v) for k,v in [s.split(':',1) for s in lv.get(u,'').split('|') if s]]
  r['prelv']=max([k for k,v in z if v<fp]+[0]);r['lv']=max([k for k,v in z]+[0])
  events=[(v,int(k)) for v,k in [s.split('@') for s in sh.get(u,'').split('|') if s] if v<fp];r['bal']=sum(k for v,k in events)
  r['gap']=min([(dt.datetime.fromisoformat(fp)-dt.datetime.fromisoformat(v)).total_seconds() for v,k in events if k<0]+[1e12]) if r['fp'] else None
if __name__=='__main__':
 for t in ['xd','p8','p5']:analysis(t)
 levels()
 for g in [Z,L,H,{u for u in A if x[u]['rev']}, {u for u in A if x[u]['sku']=='208501'}]:
  print(len(g),rnd([med(x[u][k] or 0 for u in g) for k in ['prelv','lv','bal','used','gap']]),C(x[u]['prelv'] for u in g).most_common(5),[sum(x[u]['bal']<=k for u in g) for k in [-1,0,2]],sum(0<(x[u]['gap'] or 0)<=300 for u in g))
 print('prior',[(len(g),round(med(hero(u) for u in g),3),round(med(x[u]['hist'] for u in g))) for g in [Z,L,H]])
 for key in ['xd','xf','xs']:
  for lo,hi in [(500,1000),(1000,2000),(2000,1e9)]:
   g=sorted([u for u in A if lo<=x[u]['hist']<hi],key=hero)
   print(key,lo,[(len(a),round(mean(U[key].get(u,{}).get('rev',0)>0 for u in a),3)) for a in (g[:len(g)//2],g[len(g)//2:])])
