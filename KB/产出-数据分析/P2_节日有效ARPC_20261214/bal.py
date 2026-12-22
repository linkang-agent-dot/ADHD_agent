from study import *
def run(t):
 s=P('study'+t+'.sql').read_text()
 s=s.split(' select user_id,hist,gross')[0].replace('created_at ts,cast(change_count as bigint) qty','created_at ts,cast(change_count as bigint) qty,try_cast(balance as bigint) bal')
 s+=""" select user_id,max_by(bal,ts) filter(where ts<coalesce(fp,timestamp '2027-01-01 00:00:00')) rem,max_by(qty,ts) filter(where ts<coalesce(fp,timestamp '2027-01-01 00:00:00')) cost,max_by(ts,ts) filter(where ts<coalesce(fp,timestamp '2027-01-01 00:00:00')) lastdig from u join act using(user_id) where hist>=500 group by 1"""
 get('bal'+t,s,t=='xd')
with concurrent.futures.ThreadPoolExecutor(3) as pool:list(pool.map(run,['xd','p8','p5']))
