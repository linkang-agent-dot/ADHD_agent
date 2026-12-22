from study import *
def check(k):
 s=P('study'+k+'.sql').read_text().split(' select user_id,hist,gross')[0]
 sql=s+""", buys as (select user_id,ts,row_number() over(partition by user_id order by ts,iap_id) rn from orders where live and target),
 b as (select user_id,ts t2 from buys where rn=2)
 select user_id,min(ts) dig,min(t2) t2,min(fp) fp, sum(if(ts<coalesce(t2,timestamp '2027-01-01 00:00:00') and ts<fp+interval '30' minute,qty,0)) used from u left join b on u.user_id=b.user_id left join act using(user_id) where hist>=500 and price=0.99 and (ts>=fp or ts is null) group by 1"""
 sql=sql.replace("left join act using(user_id)","left join act on act.user_id=u.user_id and act.ts>=u.fp").replace("select user_id,min(ts)","select u.user_id,min(ts)")
 get('firstpath'+k,sql,k=='xd')
with concurrent.futures.ThreadPoolExecutor(3) as pool:list(pool.map(check,['xd','p8','p5']))

