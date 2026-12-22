from study import *
s=P('grantsxd.sql').read_text()
s=s.split('select sku,reason_id')[0]+"""select iap_id,qty,count(distinct o.user_id) n from orders o join act a on o.user_id=a.user_id and a.ts between o.ts-interval '2' second and o.ts+interval '5' second where o.live and o.target and reason_id='buy_gift' and iap_id in ('208501','208502','208503','208504') group by 1,2 order by n desc"""
print(get('chainx',s,True)[:7])
s=P('studyxd.sql').read_text().split('act as (')[0].rstrip(', \n')+""" select o.user_id,max(v) maxv,sum(if(v>=49.99,v,0)) largeamt from orders o join u on u.user_id=o.user_id where hist>=500 and live and not target group by 1"""
get('otherx',s,True)
