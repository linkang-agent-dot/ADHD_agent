from cross import *
def go(z):
 t,d,k,_=z;a=date(d)
 query((t+'five',d,k,5))
 sql=next(P().glob('data*弹珠*.sql')) if False else next(p for p in P().glob('*弹珠*.sql') if str(a)+' 08' in p.read_text(encoding='utf-8-sig') and 'with acts' in p.read_text(encoding='utf-8-sig'))
 s=sql.read_text(encoding='utf-8-sig').splitlines()[0].split('as (select ')[1][:-2]
 get('play'+t,'select '+s.replace(str(a+7*day),str(a+5*day)),False)
with concurrent.futures.ThreadPoolExecutor(2) as p:list(p.map(go,spec[4:6]))
