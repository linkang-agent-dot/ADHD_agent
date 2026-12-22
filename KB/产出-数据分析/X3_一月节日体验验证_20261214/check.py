from report import *
a,b=[{r['uid']:int(r['days1']) for r in read(k+'.json') if int(r['days1'])} for k in ['an','bf']]
for d in [a,b]:
 for s in [d.keys() & a.keys() & b.keys(),d.keys()-(a.keys() & b.keys())]:
  print(len(s),sum(d[u] for u in s)/len(s),collections.Counter(d[u] for u in s))
for k in ['an','bf']:
 if not Path(k+'lv.json').exists():continue
 lv={r['uid']:r for r in read(k+'lv.json') if int(r['lv'] or 0)>=16}
 print(k,len(lv),collections.Counter((r['reach'],int(r['lv'])>=21) for r in lv.values()))
 if k=='bf':
  t=[r for r in read('bf.json') if r['uid'] in lv and int(lv[r['uid']]['lv'])<21]
  print(len(t),collections.Counter(int(r['days1']) for r in t))
