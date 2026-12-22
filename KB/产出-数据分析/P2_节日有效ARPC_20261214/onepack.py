from compareall import *
def read(k):
 return {r['user_id']:[z.split(':') for z in r['ev'].split('|') if z] for r in load('first_'+k+'.json')}
o=read('orders');a=read('steps');l=read('complete');R=[]
for u,s in o.items():
 steps=a[u];ts=[int(t) for t,k,q,ty,bal in steps if k=='buy_gift' and q=='8'];grant=min(ts,key=abs)
 t2=int(s[1][0]) if len(s)>1 else 10**12
 end=min(1800001,t2)
 v=[(int(t),int(n),int(c),b=='true') for t,n,c,b in l.get(u,[]) if max(grant,0)<=int(t)<end and int(c)>0]
 n=0;cnt=0;win=False;needed=None;tot=0;actual=0
 for t,h,c,z in v:
  tot+=c
  if tot<=8:cnt+=1;win|=z
  if z and not needed:needed=tot
  actual+=int(z)
 spend=[int(q) for t,k,q,ty,b in steps if int(t)>=max(grant,0) and int(t)<end and k=='dig_keys']
 fp=dt.datetime.fromisoformat(x[u]['fp'])
 R.append(dict(hi=u in A,grant=grant,avail=fp<dt.datetime(2026,11,29,8),n=cnt,win=win,actual=actual>0,obs=len(v),need=needed or 99999,cost=v[0][2] if v else 0,lv=v[0][1] if v else 0,rep=t2<86400000,fast=t2<1800000,again=len(s)>1,big=any(float(r[2])>=49 for r in s[1:]),valid=spend==[i[2] for i in v],free=any(k=='buy_free_gift' and int(t)<end and int(t)>grant for t,k,q,ty,b in steps),last=v[-1][0]/1000 if v else 0,rest=x[u]['rev']-.99))
def stat(s):
 z=[r for r in s if r['avail']];return [len(s),med(r['n'] for r in s),med(r['obs'] for r in s),sum(r['win'] for r in s),sum(r['actual'] for r in s),sum(r['free'] for r in s),sum(r['fast'] for r in s),sum(r['rep'] for r in z),len(z),sum(r['again'] for r in s),sum(r['big'] for r in s),round(med(r['rest'] for r in s),2)]
if __name__=='__main__':
 print('grant',max(abs(r['grant']) for r in R),sum(r['valid'] for r in R))
 for g in [R,[r for r in R if r['hi']]]:
  print(stat(g),C(r['n'] for r in g),C(r['cost'] for r in g))
  for k in ['win','actual']:
   for val in [True,False]:print(k,val,stat([r for r in g if r[k]==val]))
  for cost in [1,2,3]:
   z=[r for r in g if r['cost']==cost]
   if z:print('cost',cost,stat(z))
  print('budgets',[sum(r['need']<=b for r in g) for b in [8,10,12,16,20,30]])
  for val in [True,False]:
   z=[r for r in g if r['avail'] and not r['fast'] and r['win']==val]
   print('fixed',val,stat(z))

