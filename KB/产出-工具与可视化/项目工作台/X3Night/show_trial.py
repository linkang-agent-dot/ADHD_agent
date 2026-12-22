from night import *
d=B/'trial/2026-12-17'
fixed.compare_static(d)
data=report(d)
data['source']=(d/'index.html').as_uri()
if NOW().date().isoformat()==d.name:
 cache=B.parent/'cache.json';v=get(cache);assert v.get('now')
 print(v['night'].get('title'))
 if not v['night'].get('day','')>d.name:
  write(B/'latest.json',data)
  v['night']=data;write(cache,v)
  write(B.parent/'项目看板.html',txt(B.parent/'view.htm').replace('/*DATA*/',json.dumps(v,ensure_ascii=False).replace('<',r'\u003c')))

