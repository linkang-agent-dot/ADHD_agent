from api import *
import concurrent.futures
spec="""01-20 钓鱼 fishing_drop 11112833
03-27 挖孔 holedigging_cost 11119904
03-23 推币机 coin_pusher 11112725
04-13 挖孔 holedigging_cost 11119904
05-25 挖孔 new_holedigging 111111000
06-10 猜酒杯 color_guess_cost 111140001
06-17 弹珠GACHA marble_gacha 11112649
06-24 钓鱼 fishing_drop 11112833
07-14 挖孔 holedigging_cost 11119904
07-26 猜酒杯 color_guess_cost 111140001
08-12 挖孔 new_holedigging 111111000
08-19 异族大富翁 monopoly_monster_dice 11112765
09-07 老虎机 gacha_slots 111130222
09-22 掉落合成 dropmerge_energy_cost 111111531
09-22 探宝 treasure_dive_dig 111140031
10-04 猜酒杯 color_guess_cost 111140001
10-21 探宝 treasure_dive_dig 111140031
10-22 弹珠GACHA pinball_stage 111140052
11-02 挖孔 holedigging_cost 11119904
11-18 异族大富翁 monopoly_monster_dice 11112765
11-30 猜酒杯 color_guess_cost 111140080"""
jobs=[x.split() for x in spec.splitlines()]
day=dt.timedelta(days=1)
date=lambda d:dt.date.fromisoformat('2026-'+d)
def pre(x):
 d,f,r,i=x;a=date(d)
 try:
  rows=q('pre'+d+f+('new' if d=='05-25' else ''),f"""select min(created_at) st,max(created_at) en,count(distinct user_id) n from v1041.ods_user_asset where partition_date between '{a-2*day}' and '{a+11*day}' and change_type='2' and reason_id='{r}' and asset_id='{i}'""")
  print(d,f,rows,flush=True)
 except Exception as e:print(str(e)[:120])
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(3) as pool:list(pool.map(pre,jobs))
