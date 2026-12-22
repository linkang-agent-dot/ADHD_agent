from study import *
from statistics import median as med,mean
C=collections.Counter
U={k:{r['user_id']:r for r in load('study'+k+'.json')} for k,*_ in tasks}
x=U['xd'];cat={r['iap_id']:r for r in load('catalog.json')}
W={True:{},False:{}}
for r in load('wallet.json'):
 W[r['live']][r['user_id']]={k:float(v) for k,v in [s.split(':') for s in r['items'].split(',')]}
group=lambda k:pack.get(k,cat.get(k,{}).get('cat') or '未分类')
def money(s,live=True):
 m=C();sk=C()
 for u in s:
  for k,v in W[live].get(u,{}).items():m[group(k)]+=v;sk[k]+=v
 return m,sk
A={u for u,r in x.items() if r['hist']>=500}
B={u for u in A if x[u]['nd']>=6}
Z={u for u in B if x[u]['rev']==0}
L={u for u in B if 0<x[u]['rev']<10}
H={u for u in B if x[u]['rev']>=10}
def stats(a):
 b=[r for r in a if r['rev']];n=len(a)
 return [n,len(b),len(b)/n,mean(r['rev'] for r in b),med(r['rev'] for r in b),med(r['price'] for r in b),mean(r['cnt']>=2 for r in b),mean(r['pd']>=2 for r in b),mean(r['rev'] for r in a)/7,mean(r['price'] for r in b),sum(r['rev'] for r in b)/sum(r['gross'] for r in a)]
def rnd(a):return [round(v,3) for v in a]
def behavior(a):
 b=[r for r in a if r['rev']]
 return rnd([len(b),mean(not r['bef'] for r in b),med(r['bef'] for r in b),med(r['aft'] for r in b),mean(r['aft']>0 for r in b),mean(r['later']>0 for r in b),med(r['used'] or 0 for r in b),mean(r['price']>=49 for r in b)])
if __name__=='__main__':
 for k,v in U.items():
  a=[r for r in v.values() if r['hist']>=500]
  print(k,rnd(stats(a)),behavior(a))
  print('6+',rnd(stats([r for r in a if r['nd']>=6])))
 for s in [A,B,Z,L,H]:
  m,sk=money(s);print('set',len(s),round(m.total()),[(k,round(v)) for k,v in m.most_common(7)])
  if s==Z:print([(cat.get(k,{}).get('nm'),round(v)) for k,v in sk.most_common(10)])
 print('diff',sum(abs(sum(W[True][u].values())-r['gross'])>.01 for u,r in x.items()))
 for k in ['xf','xs']:
  print(k,[(len(s),sum(U[k].get(u,{}).get('rev',0)>0 for u in s),round(sum(U[k].get(u,{}).get('rev',0) for u in s))) for s in [Z,L,H]])
 print('first',C(x[u]['sku'] for u in B-Z).most_common(10))
