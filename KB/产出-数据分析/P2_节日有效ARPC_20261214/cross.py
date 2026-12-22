from study import *
spec=[('cup6','06-10','猜酒杯',5),('cup7','07-26','猜酒杯',5),('cup10','10-04','猜酒杯',5),('cup12','12-01','猜酒杯',5),('mar6','06-18','弹珠',7),('mar10','10-23','弹珠',7),('merge','09-22','掉落合成',7),('treasure','09-22','深海探宝',7),('dig11','11-02','挖孔',7)]
def query(z):
 tag,d,k,n=z;a=date(d)
 pred=f"d.iap_id_name like '%{k}%'" if tag!='treasure' else "(d.iap_id_name like '%深海探宝%' or d.iap_id_name like '%云上探宝%')"
 sql=f"""with daily as (select user_id,date(created_at-interval '8' hour) dt,sum(pay_price) gross,sum(if(iap_id in (select d.iap_id from v1041.dim_iap d where d.iap_type='混合-节日活动' and {pred}),pay_price,0)) amt from v1041.ods_user_order where partition_date between '{a-day}' and '{a+(n+1)*day}' and created_at>=timestamp '{a} 08:00:00' and created_at<timestamp '{a+n*day} 08:00:00' and pay_status=1 and pay_price>0 group by 1,2)
 select user_id,sum(gross) gross,sum(amt) rev,count_if(amt>0) pd,sum(amt*amt) sq from daily group by 1"""
 get('cross'+tag,sql,False)
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(3) as pool:list(pool.map(query,spec))
