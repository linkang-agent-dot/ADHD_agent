from pre import *
import p2_festival_window_arpc as T
def calc(x):
 d,f,r,i=x;prepath='pre'+d+f+('new' if d=='05-25' else '')
 if not P(prepath+'.json').exists():return
 b=q(prepath,'')[0]
 if not b['st']:return
 a=dt.date.fromisoformat(b['st'][:10])
 if b['st'][11:13]=='08':return
 if b['st'][11:13]>'08':a+=day
 if dt.datetime.fromisoformat(b['en'])<dt.datetime.combine(a+7*day,dt.time(7)):return
 n='lower(d.iap_id_name)'
 inc=next(t[1] for t in T.ACTIVITY if t[0].startswith(f))
 pred='('+' or '.join(f"{n} like '%{k}%'" for k in inc)+')'
 w=f"partition_date between '{a-day}' and '{a+8*day}' and created_at>=timestamp '{a} 08:00:00' and created_at<timestamp '{a+7*day} 08:00:00'"
 sql=f"""with acts as (select user_id,count(distinct date(created_at-interval '8' hour)) nd from v1041.ods_user_asset where {w} and change_type='2' and reason_id='{r}' and asset_id='{i}' group by 1),
 ord as (select user_id,date(created_at-interval '8' hour) dd,sum(if(iap_id in (select d.iap_id from v1041.dim_iap d where d.iap_type='混合-节日活动' and {pred}),pay_price,0)) amt from v1041.ods_user_order where {w} and pay_status=1 and pay_price>0 group by 1,2),
 buyers as (select user_id,sum(amt) rev,sum(amt*amt) sq from ord group by 1)
 select count(*) den,count_if(rev>0) buy,sum(rev) revenue,sum(if(sq>0,rev*(1.0*rev*rev/sq-1)/6,0))/nullif(sum(rev),0) p,(select count(*) from acts) players,(select avg(nd) from acts) playdays from buyers"""
 try:print(d,f,q('data'+d+f,sql),flush=True)
 except Exception as e:print(d,str(e)[:160],flush=True)
with concurrent.futures.ThreadPoolExecutor(3) as pool:list(pool.map(calc,jobs))
