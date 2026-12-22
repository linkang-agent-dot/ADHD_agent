from report import *
sets=[{r['uid']:r for r in read(k+'.json') if int(r['days1'])} for k in ['an','bf']]
s=sets[0].keys() & sets[1].keys()
for k,d,dt in zip(['an','bf'],sets,['2026-09-28','2026-11-23']):
 lv={r['uid']:r for r in read(k+'lv.json')}
 print(len(s-lv.keys()),collections.Counter(lv[u]['firstplay'] for u in s if u in lv))
 z=[u for u in s if u in lv and lv[u]['firstplay']==dt];print(len(z),sum(int(d[u]['days1']) for u in z)/len(z),sum(int(d[u]['days1'])==1 for u in z))
