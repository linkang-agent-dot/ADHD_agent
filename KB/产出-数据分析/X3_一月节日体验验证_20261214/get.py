import sys,pathlib,json,datetime,concurrent.futures
P=pathlib.Path
sys.path.insert(0,str(next(P('..').glob('X3_节日持续*')).resolve()))
from fetch import FESTS,q
def run(name,sql):
 p=P(name+'.json')
 if p.exists():return json.loads(p.read_text(encoding='utf8'))
 P(name+'.sql').write_text(sql,encoding='utf8')
 try:
  a=q(sql,49000)
  print(name,len(a),flush=True)
  if a:p.write_text(json.dumps(a,default=str),encoding='utf8')
  return a
 except Exception as e:print(name,str(e)[:300],flush=True)
def where(f,s,n):
 d=datetime.date.fromisoformat('2026-'+s)
 return f"""partition_date between '{d-datetime.timedelta(days=1)}' and '{d+datetime.timedelta(days=n)}' and created_at>=timestamp '{d} 08:00:00' and created_at<timestamp '{d+datetime.timedelta(days=n)} 08:00:00' and try_cast(server_id as integer) in ({FESTS[f]['sv']}) and user_id<>'2105947'"""
def job(x):
 name,f,s,n,id,reason=x
 w=where(f,s,n)
 r="and reason_id='"+reason+"'" if reason else "and reason_id <> 'item_op_activity_close_item_recycle'"
 return run(name,f"""with a as (select user_id u, date(created_at-interval '8' hour) d,count(*) c from v1090.ods_user_asset where {w} and asset_id='Item_{id}' and change_type='2' {r} group by 1,2),
 b as (select user_id u,max(date(created_at-interval '8' hour)) lastlogin from v1090.ods_user_login where {w} group by 1)
 select coalesce(a.u,b.u) uid,count(d) days1,count_if(c>=2) days2,count_if(c>=3) days3,max(d) lastplay,max(lastlogin) lastlogin from a full join b on a.u=b.u group by 1""")
jobs=[('bf','黑五','11-23',7,8501001,'dig_keys'),('an','周年','09-28',7,8501001,'dig_keys'),('fish','黑五','11-25',7,9201070,'FishingGame'),('slot','黑五','11-30',7,3791001,'')]
def scan(f):
 F=FESTS[f]
 run(f,f"""select reason_id,asset_id,min(date(created_at-interval '8' hour)) st,max(date(created_at-interval '8' hour)) en,count(distinct user_id) users from v1090.ods_user_asset where {where(f,F['start'][5:10],F['days'])} and change_type='2' and asset_id like 'Item_%' and reason_id<>'item_op_activity_close_item_recycle' group by 1,2 having count(distinct user_id)>1200 order by 5 desc""")
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(3) as pool:
  list(pool.map(job,jobs));list(pool.map(scan,FESTS))
