from pre import *
import re
def cohort(x):
 tag,date0,rea,aid=x
 a=dt.date.fromisoformat('2026-'+date0);x3=tag=='X3';db='v1090' if x3 else 'v1041'
 filt=''
 if x3:
  s=next(P('..').glob('X3_黑五_挖孔*/sql/c05*')).read_text(encoding='utf8')
  filt=' and '+re.search(r'server_id IN \([^)]+\)',s)[0]
 pay=" and pay_status=1 and pay_price>0"+(" and actual_charge>0" if x3 else "")
 pred="iap_id in ("+','.join("'"+str(i)+"'" for i in [*range(208501,208508),*range(208511,208526),208561,208562])+")" if x3 else "iap_id in (select iap_id from v1041.dim_iap where iap_type='混合-节日活动' and iap_id_name like '%挖孔%')"
 def wh(l,h):return f"partition_date between '{a+(l-1)*day}' and '{a+(h+1)*day}' and created_at>=timestamp '{a+l*day} 08:00:00' and created_at<timestamp '{a+h*day} 08:00:00'"+filt
 sql=f"""with hist as (select user_id,sum(pay_price) prior from {db}.ods_user_order where {wh(-28,0)} {pay} group by 1),
 lg as (select user_id,count(distinct date(created_at-interval '8' hour)) ld from {db}.ods_user_login where {wh(-28,0)} group by 1),
 cur as (select user_id,sum(pay_price) total,sum(if({pred},pay_price,0)) rev,count(distinct if({pred},date(created_at-interval '8' hour),null)) pd from {db}.ods_user_order where {wh(0,7)} {pay} group by 1),
 act as (select user_id,count(distinct date(created_at-interval '8' hour)) nd from {db}.ods_user_asset where {wh(0,7)} and asset_id='{aid}' and reason_id='{rea}' and change_type='2' group by 1)
 select case when coalesce(prior,0)=0 then 0 when prior<50 then 1 when prior<200 then 2 when prior<500 then 3 when prior<1000 then 4 else 5 end tier,case when coalesce(ld,0)<14 then 0 when ld<26 then 1 else 2 end freq,count(*) n,sum(total) gross,sum(rev) rev,count_if(rev>0) buyers,count_if(pd>=2) repeaters,count(nd) players,sum(coalesce(nd,0)) days from cur left join hist using(user_id) left join lg using(user_id) left join act using(user_id) group by 1,2"""
 P(tag+'.sql').write_text(sql,encoding='utf8')
 a=execute_sql(sql,'TRINO_HF' if x3 else 'TRINO_AWS')
 if a:P(tag+'.json').write_text(json.dumps(a,default=str));print(tag,len(a),flush=True)
with concurrent.futures.ThreadPoolExecutor(3) as pool:list(pool.map(cohort,[('X3','11-23','dig_keys','Item_8501001'),('P211','11-02','holedigging_cost','11119904'),('P208','08-12','new_holedigging','111111000'),('P203','03-27','holedigging_cost','11119904')]))
