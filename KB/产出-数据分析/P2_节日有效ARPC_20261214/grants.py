from study import *
for t in ['p8','xd']:
 s=P('study'+t+'.sql').read_text()
 sql=s.split(' select user_id,hist,gross')[0].replace("change_type='2'","change_type='1'").replace("created_at ts,cast(change_count as bigint) qty","created_at ts,cast(change_count as bigint) qty,reason_id").replace("reason_id='new_holedigging' and ","").replace("reason_id='dig_keys' and ","")
 sql+="""select sku,reason_id,count(*) n,approx_percentile(qty,0.5) qty, count(distinct user_id) buyers from u join act using(user_id) where hist>=500 and fp is not null and ts between fp-interval '2' second and fp+interval '5' second group by 1,2 order by n desc"""
 print(get('grants'+t,sql,t=='xd')[:7])
