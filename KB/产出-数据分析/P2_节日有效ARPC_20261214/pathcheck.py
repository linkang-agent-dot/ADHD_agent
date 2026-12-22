from onepack import *
for t,e in [('xd','11-30'),('p8','08-19'),('p5','06-02')]:
 b=load('firstpath'+t+'.json')
 for complete in [0,1]:
  g=[r for r in b if not complete or dt.datetime.fromisoformat(r['fp'])+day<=dt.datetime.fromisoformat('2026-'+e+' 08:00:00')]
  y=[r for r in g if r['t2'] and dt.datetime.fromisoformat(r['t2'])-dt.datetime.fromisoformat(r['fp'])<day]
  print(t,len(g),len(y),sum(r['t2']<(r['dig'] or '9999') for r in y),sum(r['t2']==r['dig'] for r in y),med(r['used'] for r in g),sum(not r['used'] for r in g))
for cost in [1,2]:
 g=[r for r in R if r['cost']==cost]
 print(cost,[sum(r['need']<=v for r in g) for v in [8,10,12]],sum(r['lv']>=16 for r in g))
