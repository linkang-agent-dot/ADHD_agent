"""Fixed-participant before/after daily actual behavior, not task completions."""
import concurrent.futures
import csv
import datetime as dt
import json
import pathlib
import sys

ROOT=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from monitor import query,quote


def main():
    state=json.loads((ROOT/'state.json').read_text(encoding='utf-8'))
    cfg=state['config'];cutoff=state['cutoff_exclusive'];hour=int(cutoff[11:13])
    end=cutoff;begin=cfg['baseline_start']+' 00:00:00'
    out=ROOT/'行为增长对比_20261031';out.mkdir(exist_ok=True)
    sv=quote(cfg['servers'])
    def w(alias,start=begin):
        return f"{alias}.partition_date BETWEEN '{start[:10]}' AND '{end[:10]}' AND {alias}.created_at>=TIMESTAMP '{start}' AND {alias}.created_at<TIMESTAMP '{end}' AND {alias}.server_id IN ({sv}) AND {alias}.user_id<>'2105947'"
    cohort="participants AS (SELECT DISTINCT t.user_id FROM v1090.ods_user_activity t WHERE "+w('t',cfg['rollout_start'])+" AND t.activity_type='20' AND json_extract_scalar(t.attribute1,'$.activityCfgID')='109401')"
    source=pathlib.Path(cfg['source_item_snapshot']);r=list(csv.reader(source.open(encoding='utf-8-sig'),delimiter='\t'));items=[dict(zip(r[5],x)) for x in r[6:]]
    speed=[];donate=[];pieces=[]
    for x in items:
        aid='Item_'+x.get('ID','')
        if x.get('Type')=='5' and x.get('SubType') in ['1','2','3','4','5'] and x.get('UseParameter'):
            speed.append((aid,{'1':'通用加速道具','2':'建筑专用加速','3':'招募专用加速','4':'科研专用加速','5':'治疗专用加速'}[x['SubType']],int(x['UseParameter'].split('|')[0])/60))
        if x.get('GuildDonateCoin') and float(x['GuildDonateCoin'])>0:donate.append((aid,float(x['GuildDonateCoin'])))
        if '信物' in x.get('Name',''):pieces.append(aid)
    values=','.join(f"('{aid}','{name}',{minutes})" for aid,name,minutes in speed)
    dvals=','.join(f"('{aid}',{num})" for aid,num in donate)
    refunds="a.change_type='1' AND a.reason_id IN ('speed_up_return','speed_up_failed_return')"
    valid="a.reason_id NOT IN ('igame','del_item','item_op_activity_close_item_recycle','cfg:cap:recycle','cfg:apply:recycle')"
    speedcond=f"sp.asset_id IS NOT NULL AND ((a.change_type='2' AND {valid}) OR ({refunds}))"
    diamond="a.asset_id='Item_1002' AND a.change_type='2' AND "+valid
    recruit="a.asset_id LIKE 'SoldierID_%' AND a.reason_id IN ('finish_recruit_soldier','Soldier_Training','Soldier_Upgrade') AND a.change_type='1'"
    cure="a.asset_id LIKE 'HospitalSoldierID_%' AND a.reason_id='finish_cure_soldier' AND a.change_type='2'"
    donation="dn.asset_id IS NOT NULL AND a.reason_id='union_warehouse_donate' AND a.change_type IN ('1','2')"
    piece=f"a.asset_id IN ({quote(pieces)}) AND a.reason_id='hero_star_up' AND a.change_type='2'"
    exchange="a.asset_id IN ('Item_52001','Item_52002','Item_52003') AND a.reason_id='hero_exchange_piece' AND a.change_type='2'"
    condition=' OR '.join('('+x+')' for x in [speedcond,diamond,recruit,cure,donation,piece,exchange])
    metric=f"CASE WHEN {speedcond} THEN sp.metric WHEN {diamond} THEN '钻石消耗' WHEN {recruit} THEN '招募完成水手' WHEN {cure} THEN '治疗完成水手' WHEN {donation} THEN '公会仓库捐献折银币' WHEN {piece} THEN '英雄升星信物' WHEN {exchange} THEN '万能信物兑换' END"
    qty=f"CAST(a.change_count AS double)*CASE WHEN {speedcond} THEN sp.minutes*(CASE WHEN a.change_type='2' THEN 1 ELSE -1 END) WHEN {donation} THEN dn.coin*(CASE WHEN a.change_type='2' THEN 1 ELSE -1 END) ELSE 1 END"
    # The daily per-UID stage prevents counting one multi-resource operation as
    # several people and preserves the fixed participant cohort including zeros.
    def aggregate(body):
        return f"WITH {cohort}, e AS ({body}), u AS (SELECT day,user_id,metric,sum(quantity) quantity,sum(early_quantity) early_quantity FROM e GROUP BY 1,2,3) SELECT u.day,c.cohort,u.metric,count_if(u.quantity>0) users,sum(u.quantity) quantity,count_if(u.early_quantity>0) early_users,sum(u.early_quantity) early_quantity FROM u LEFT JOIN participants p ON p.user_id=u.user_id CROSS JOIN UNNEST(IF(p.user_id IS NULL,ARRAY['all'],ARRAY['all','participants'])) c(cohort) GROUP BY 1,2,3"
    asset_body=f"WITH speed(asset_id,metric,minutes) AS (VALUES {values}), donation(asset_id,coin) AS (VALUES {dvals}), a AS (SELECT CAST(a.created_at AS date) day,a.user_id,{metric} metric,{qty} quantity,CASE WHEN hour(a.created_at)<{hour} THEN {qty} ELSE 0 END early_quantity FROM v1090.ods_user_asset a LEFT JOIN speed sp ON sp.asset_id=a.asset_id LEFT JOIN donation dn ON dn.asset_id=a.asset_id WHERE {w('a')} AND ({condition})) SELECT day,user_id,x.metric,quantity,early_quantity FROM a CROSS JOIN UNNEST(IF(metric IN ({quote([x[1] for x in speed])}),ARRAY[metric,'加速道具净分钟'],ARRAY[metric])) x(metric)"
    order_body=f"SELECT CAST(o.created_at AS date) day,o.user_id,'购买4.99美元以上礼包' metric,CAST(1 AS double) quantity,CASE WHEN hour(o.created_at)<{hour} THEN CAST(1 AS double) ELSE 0 END early_quantity FROM v1090.ods_user_order o WHERE {w('o')} AND o.pay_status=1 AND o.actual_charge>0 AND o.pay_price>=4.99"
    order_body+=f" UNION ALL SELECT CAST(o.created_at AS date) day,o.user_id,'4.99美元以上礼包付费额' metric,CAST(o.pay_price AS double) quantity,CASE WHEN hour(o.created_at)<{hour} THEN CAST(o.pay_price AS double) ELSE 0 END early_quantity FROM v1090.ods_user_order o WHERE {w('o')} AND o.pay_status=1 AND o.actual_charge>0 AND o.pay_price>=4.99"
    draw_body=f"SELECT CAST(e.created_at AS date) day,e.user_id,'约会抽卡' metric,TRY_CAST(json_extract_scalar(e.event_paramter,'$.drawCardNum') AS double) quantity,CASE WHEN hour(e.created_at)<{hour} THEN TRY_CAST(json_extract_scalar(e.event_paramter,'$.drawCardNum') AS double) ELSE 0 END early_quantity FROM v1090.ods_user_event e WHERE {w('e')} AND e.event_name='DateDrawCard'"
    battle_body=f"SELECT CAST(b.created_at AS date) day,b.user_id,'参与击败海兽' metric,CAST(count(DISTINCT ROW(b.created_at,b.battle_role,b.battle_detail)) AS double) quantity,CAST(count(DISTINCT CASE WHEN hour(b.created_at)<{hour} THEN ROW(b.created_at,b.battle_role,b.battle_detail) END) AS double) early_quantity FROM v1090.ods_user_battle b WHERE {w('b')} AND b.battle_type='1' AND b.battle_object_type=2 AND b.battle_result=1 AND b.battle_role IN (3,4) GROUP BY 1,2"
    login=f"WITH {cohort} SELECT CAST(l.created_at AS date) day,c.cohort,count(DISTINCT l.user_id) active,count(*) logins,count_if(hour(l.created_at)<{hour}) early_logins,count(DISTINCT CASE WHEN hour(l.created_at)<{hour} THEN l.user_id END) early_active FROM v1090.ods_user_login l LEFT JOIN participants p ON p.user_id=l.user_id CROSS JOIN UNNEST(IF(p.user_id IS NULL,ARRAY['all'],ARRAY['all','participants'])) c(cohort) WHERE {w('l')} GROUP BY 1,2"
    controls=f"WITH {cohort}, b AS (SELECT DISTINCT l.user_id FROM v1090.ods_user_login l WHERE {w('l')} AND l.created_at<TIMESTAMP '2026-10-29 00:00:00') SELECT count(*) participants,count_if(b.user_id IS NOT NULL) baseline_seen FROM participants p LEFT JOIN b ON b.user_id=p.user_id"
    queries={'behavior_assets_daily':aggregate(asset_body),'behavior_orders_daily':aggregate(order_body),'behavior_draw_daily':aggregate(draw_body),'behavior_battle_daily':aggregate(battle_body),'behavior_logins_daily':login,'fixed_cohort_controls':controls}
    prefix=queries['behavior_assets_daily'].split(' SELECT u.day,c.cohort')[0]
    individual=prefix+", metrics AS (SELECT DISTINCT metric FROM u), z AS (SELECT p.user_id,m.metric,coalesce(sum(CASE WHEN CAST(u.day AS varchar) BETWEEN '2026-10-22' AND '2026-10-28' THEN u.quantity ELSE 0 END),0)/7.0 baseline,coalesce(sum(CASE WHEN CAST(u.day AS varchar)='2026-10-30' THEN u.quantity ELSE 0 END),0) post FROM participants p CROSS JOIN metrics m LEFT JOIN u ON u.user_id=p.user_id AND u.metric=m.metric GROUP BY 1,2) SELECT metric,count(*) players,count_if(post>baseline) increased,count_if(post<baseline) decreased,count_if(post=baseline) unchanged,approx_percentile(baseline,0.5) median_baseline,approx_percentile(post,0.5) median_post,sum(baseline) baseline_total,sum(post) post_total FROM z GROUP BY 1"
    queries['individual_assets_growth']=individual
    (out/'method.json').write_text(json.dumps({'state_snapshot':state['snapshot'],'participant_cutoff':end,'baseline':['2026-10-22','2026-10-28'],'transition_day':'2026-10-29','full_post_day':'2026-10-30','partial_day':end[:10],'same_hour_cutoff':hour,'speed_net':'道具扣减减多余返还和失败退回；通用加速不能按用途强分','participants':'截至快照参与任务完成的固定UID集合，回看同一批玩家基线及上线后，每日固定人数包含零行为者','donation':'仓库捐献数量乘Item.GuildDonateCoin，不误用科研捐献奖励公会贡献','hero_pieces':'升星与万能兑换分开，以免转换后升星在库存口径重复统计；升星项含全品质','battle':'PVE/RallyMonster/Win/进攻集结角色3或4，battle_id全为0，按每玩家时间+角色+战斗详情自然键去重的胜利参与记录，不当成全服独立击杀数','draw':'DateDrawCard.drawCardNum，包含免费抽取','limits':'只有一个主上线完整日，非随机对照；当前参与者可能有先天活跃偏好'},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        futures={pool.submit(query,n+'_corrected',q,out):n for n,q in queries.items()}
        for f in concurrent.futures.as_completed(futures):
            rows=f.result();print(json.dumps({'name':futures[f],'rows':len(rows),'sample':rows[:2]},ensure_ascii=False),flush=True)


if __name__=='__main__':main()
