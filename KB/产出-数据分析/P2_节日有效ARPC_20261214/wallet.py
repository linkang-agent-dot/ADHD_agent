from study import *
w=P('X3full.sql').read_text().split('from v1090.ods_user_order where ')[1].split(' group by')[0].replace("2026-11-24","2026-12-01").replace("2026-11-23 08:00:00","2026-11-30 08:00:00")
sql=f"""with a as (select user_id,iap_id,created_at>=timestamp '2026-11-23 08:00:00' live,sum(pay_price) amt from v1090.ods_user_order where {w} group by 1,2,3), b as (select user_id,live,array_join(array_agg(concat(iap_id,':',cast(amt as varchar))),',') items from a group by 1,2)
select * from b"""
get('wallet',sql,True)
get('catalog',"select iap_id,max(iap_id_name) nm,max(iap_type) cat,max(iap_type2) typ from v1090.dim_iap group by 1",True)
w2=P('X3full.sql').read_text().split('from v1090.ods_user_asset where ')[1].split(" and asset_id")[0]
get('lvhistory',f"""select user_id,array_join(array_agg(concat(cast(lv as varchar),':',cast(t as varchar))),'|') levels from (select user_id,try_cast(json_extract_scalar(attribute1,'$.levelId') as integer) lv,min(created_at) t from v1090.ods_user_activity where {w2} and activity_type='19' and json_extract_scalar(attribute1,'$.activityCfgID')='108502' group by 1,2) group by 1""",True)
get('shovelhistory',f"""select user_id,array_join(array_agg(concat(cast(t as varchar),'@',cast(qty as varchar))),'|') events from (select user_id,created_at t,sum(if(change_type='1',1,-1)*cast(change_count as bigint)) qty from v1090.ods_user_asset where {w2} and asset_id='Item_8501001' and reason_id<>'item_op_activity_close_item_recycle' group by 1,2) group by 1""",True)
