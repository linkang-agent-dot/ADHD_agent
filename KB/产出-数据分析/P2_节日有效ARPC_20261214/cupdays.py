from cross import *
def run(z):
 t,d,_,n=z;a=date(d)
 sql=next(P().glob('data'+('11-30' if t=='cup12' else d)+'猜*.sql')).read_text(encoding='utf-8-sig').splitlines()[0].split('as (select ')[1][:-2]
 get('play'+t,'select '+sql.replace(str(a+7*day),str(a+5*day)),False)
with concurrent.futures.ThreadPoolExecutor(3) as p:list(p.map(run,spec[:4]))
