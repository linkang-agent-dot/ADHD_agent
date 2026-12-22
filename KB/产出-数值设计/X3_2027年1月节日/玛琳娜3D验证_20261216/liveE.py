src=open('parktest.py',encoding='utf-8-sig').read().split(' def take')[0].replace('Summer.html','MarinaE.html').replace('1000,height=740','640,height=480')
exec(src+"""
 for a,wait in [('bat',1250),('toss',1250),('wink',1800),('hit',3900)]:
  pg.evaluate('(a)=>document.getElementById(a).click()',a)
  pg.wait_for_timeout(wait)
  print(a,pg.locator('#line').inner_text(),errors,flush=True)
  assert not errors
 b.close()
srv.shutdown()
""")
