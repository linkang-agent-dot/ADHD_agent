from study import *
for t in ['p8','xd','p5']:
 s=P('study'+t+'.sql').read_text().split('act as (')[0]
 s+="""t as (select o.user_id,ts,v,iap_id,row_number() over(partition by o.user_id order by ts,iap_id) rn from orders o join u on o.user_id=u.user_id where live and target and u.hist>=500)
 select user_id,array_join(array_agg(concat(cast(iap_id as varchar),':',cast(v as varchar),':',cast(date_diff('second',fp,ts) as varchar)) order by rn),'|') chain from t join u using(user_id) group by 1"""
 get('seq'+t,s,t=='xd')
