import sys
execpart=open('parktest.py',encoding='utf-8-sig').read().split(' def take')[0].replace('Summer.html','MarinaE.html')
exec(execpart+"""
 def take(n,act,t,angle=None):
  pg.evaluate('([a,t,v])=>{window.freeze=t;window.angle=v;if(a)document.getElementById(a).click();window.drawE(performance.now())}',[act,t,angle])
  pg.screenshot(path='E'+n+'.jpg',quality=93)
  print(n,errors,flush=True)
 take('hit','hit',1.99);take('swing','hit',2.55);take('load','hit',1.36)
 take('bat','bat',2.05)
 take('side','near',1.32,.83)
 take('shut','near',2.41)
 if 'full' in sys.argv:
  take('old','compare',1.32)
  take('new','compare',1.32)
  take('other','near',1.32,-.83)
  take('toss','toss',1.2)
  take('wave','reset',1.87)
  pg.set_viewport_size(dict(width=390,height=844))
  take('mobilehit','hit',1.99);take('mobile','bat',1.4);take('mobileface','near',1.4)
 b.close()
srv.shutdown()
""")


