from fetch import *
queries['gold_topup']=s+f""" SELECT s.cohort,{age} d,coalesce(shop_type,'') shop_type,count(*) orders,count(DISTINCT concat(f.server_id,'_',user_id)) buyers,sum(pay_price) rev
FROM v1090.ods_user_token_money_charge f JOIN s ON f.server_id=s.server_id
WHERE {part} AND {window} AND pay_status=1 AND pay_price>0 GROUP BY 1,2,3 ORDER BY 1,2,3"""
run('gold_topup')
