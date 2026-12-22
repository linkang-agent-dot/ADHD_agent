from pre import *
import re
root=P('..')
def load(p):return json.loads(P(p).read_text(encoding='utf8'))
bf=load(next(root.glob('X3_黑五_整体*/gt.json')))
pack={k:bf['mod_line'].get(v,v) for k,v in bf['pack_module'].items()}
sv=re.search(r'server_id IN \([^)]+\)',P('X3full.sql').read_text()).group()
xpred=P('X3full.sql').read_text().split('sum(if(')[1].split(',pay_price')[0]
def get(name,sql,x):
 path=P(name+'.json')
 if path.exists():return load(path)
 P(name+'.sql').write_text(sql,encoding='utf8')
 a=execute_sql(sql,'TRINO_HF' if x else 'TRINO_AWS')
 assert a and len(a)<50000
 path.write_text(json.dumps(a,default=str),encoding='utf8');print(name,len(a),flush=True)
 return a
def study(z):
 tag,d,item,reason,keyword=z
 x=tag.startswith('x');db='v1090' if x else 'v1041';a=date(d)
 def w(l,h):return f"partition_date between '{a+(l-1)*day}' and '{a+(h+1)*day}' and created_at>=timestamp '{a+l*day} 08:00:00' and created_at<timestamp '{a+h*day} 08:00:00'"+(' and '+sv if x else '')
 pred=xpred if tag=='xd' else 'iap_id in ('+','.join("'"+k+"'" for k,v in pack.items() if keyword in v)+')' if x else f"iap_id in (select iap_id from {db}.dim_iap where iap_type='混合-节日活动' and iap_id_name like '%{keyword}%')"
 cut=f"timestamp '{a} 08:00:00'"
 sql=f"""with orders as (select user_id,created_at ts,iap_id,pay_price v,created_at>={cut} as live,({pred}) as target from {db}.ods_user_order where {w(-28,7)} and pay_status=1 and pay_price>0 {"and actual_charge>0" if x else ''}),
 u as (select user_id,sum(if(not live,v,0)) hist,sum(if(live,v,0)) gross,sum(if(live and target,v,0)) rev,min(if(live and target,ts,null)) fp,min_by(iap_id,ts) filter(where live and target) sku,min_by(v,ts) filter(where live and target) price,count_if(live and target) cnt,count(distinct if(live and target,date(ts-interval '8' hour),null)) pd from orders group by 1 having count_if(live)>0),
 act as (select user_id,created_at ts,cast(change_count as bigint) qty from {db}.ods_user_asset where {w(0,7)} and reason_id='{reason}' and asset_id='{item}' and change_type='2')
 select user_id,hist,gross,rev,fp,sku,price,cnt,pd,count(distinct date(ts-interval '8' hour)) nd,min(ts) firstplay,max(ts) lastplay,sum(qty) used,sum(if(ts<fp,qty,0)) bef,sum(if(ts>=fp and ts<fp+interval '30' minute,qty,0)) aft,count(distinct if(ts>fp and date(ts-interval '8' hour)>date(fp-interval '8' hour),date(ts-interval '8' hour),null)) later from u left join act using(user_id) group by 1,2,3,4,5,6,7,8,9"""
 get('study'+tag,sql,x)
tasks=[('xd','11-23','Item_8501001','dig_keys','挖孔'),('p8','08-12','111111000','new_holedigging','挖孔'),('p5','05-26','111111000','new_holedigging','挖孔'),('xf','11-25','Item_9201070','FishingGame','钓鱼'),('pf','06-24','11112833','fishing_drop','钓鱼活动礼包'),('xs','11-30','Item_3791001','slot_machine','老虎机'),('ps','09-08','111130222','gacha_slots','老虎机')]
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(3) as pool:
  fs=[pool.submit(study,t) for t in tasks]
  for f in concurrent.futures.as_completed(fs):
   if f.exception():print(str(f.exception())[:250],flush=True)
