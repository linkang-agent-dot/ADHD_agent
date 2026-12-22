"""Score-depth records and selectable hourly consumption, read-only ODS."""
import concurrent.futures
import datetime as dt
import json
from collections import defaultdict
from pathlib import Path

ROOT=Path(__file__).resolve().parent


def with_type_players(advanced, records, task_names):
    """Count each UID once per behavior, across owners and activity instances."""
    users=defaultdict(lambda: {'all':set(), 'personal':set(), 'guild':set()})
    for row in records:
        behavior=str(task_names.get(str(row['task_id']),{}).get('TaskType','unknown'))
        uid=str(row['user_id']);owner='personal' if str(row['owner'])=='1' else 'guild'
        users[behavior]['all'].add(uid);users[behavior][owner].add(uid)
    assert len({str(x['user_id']) for x in records})==advanced['cohorts']['participants']
    result=dict(advanced);result['task_types']=[]
    for row in advanced['task_types']:
        counts=users[str(row['type'])]
        enriched=dict(row,players=len(counts['all']),personal_players=len(counts['personal']),guild_players=len(counts['guild']))
        assert 0 < enriched['players'] <= advanced['cohorts']['participants']
        if str(row['type'])=='440':enriched['name']='消耗指定道具'
        result['task_types'].append(enriched)
    result['definitions']=dict(advanced.get('definitions',{}),contribution_average='人均=该类型完成打点总积分或总次数÷所选去重UID分母；个人/公会两段使用同一分母。该类型玩家跨任务归属和活动实例取并集，不相加。全服活跃选项表示总贡献按108服登录活跃人数均摊；按该类型玩家作分母时，各类型人均不相加；占比仍按原始总量。')
    return result


def collect(cfg, end, out, run_query, families):
    sv=','.join("'"+s+"'" for s in cfg['servers'])
    reasons=','.join("'"+s.replace("'","''")+"'" for values in families.values() for s in values)
    begin=cfg['rollout_start']
    def scope(alias,start=begin,finish=end):
        return f"{alias}.partition_date BETWEEN '{start[:10]}' AND '{finish[:10]}' AND {alias}.created_at>=TIMESTAMP '{start}' AND {alias}.created_at<TIMESTAMP '{finish}' AND {alias}.server_id IN ({sv}) AND {alias}.user_id<>'2105947'"
    task_where=scope('t')+" AND t.activity_type='20' AND json_extract_scalar(t.attribute1,'$.activityCfgID')='109401'"
    cohorts="WITH participants AS (SELECT DISTINCT t.user_id FROM v1090.ods_user_activity t WHERE "+task_where+"), active AS (SELECT DISTINCT l.user_id FROM v1090.ods_user_login l WHERE "+scope('l')+") "
    queries={
        'depth_records':"SELECT t.activity_id,t.user_id,json_extract_scalar(t.attribute1,'$.unionId') guild_id,json_extract_scalar(t.attribute1,'$.league') league,json_extract_scalar(t.attribute1,'$.taskCfgId') task_id,json_extract_scalar(t.attribute1,'$.taskType') owner,count(*) completions,sum(TRY_CAST(json_extract_scalar(t.attribute1,'$.finalScore') AS bigint)) score,max(TRY_CAST(json_extract_scalar(t.attribute1,'$.personalScore') AS bigint)) personal_score FROM v1090.ods_user_activity t WHERE "+task_where+" GROUP BY 1,2,3,4,5,6",
        'consume_hourly':cohorts+"SELECT date_format(a.created_at,'%Y-%m-%d %H:00') hour,a.asset_id,a.reason_id,sum(CAST(a.change_count AS bigint)) total_amount,sum(CASE WHEN p.user_id IS NOT NULL THEN CAST(a.change_count AS bigint) ELSE 0 END) participant_amount,sum(CASE WHEN l.user_id IS NOT NULL THEN CAST(a.change_count AS bigint) ELSE 0 END) active_amount FROM v1090.ods_user_asset a LEFT JOIN participants p ON p.user_id=a.user_id LEFT JOIN active l ON l.user_id=a.user_id WHERE "+scope('a')+f" AND a.change_type='2' AND a.reason_id IN ({reasons}) GROUP BY 1,2,3",
        'consume_cohorts':cohorts+"SELECT 'participants' cohort,count(*) users FROM participants UNION ALL SELECT 'active',count(*) FROM active",
    }
    def split_query(name,sql,alias,start=begin,finish=end):
        try:
            return run_query(name,sql,out)
        except RuntimeError as exc:
            if 'API cap' not in str(exc):raise
            lo=dt.datetime.fromisoformat(start);hi=dt.datetime.fromisoformat(finish)
            if (hi-lo).total_seconds()<60:raise
            mid=(lo+(hi-lo)/2).strftime('%Y-%m-%d %H:%M:%S.%f')
            left=sql.replace(f"{alias}.created_at<TIMESTAMP '{finish}'",f"{alias}.created_at<TIMESTAMP '{mid}'")
            right=sql.replace(f"{alias}.created_at>=TIMESTAMP '{start}'",f"{alias}.created_at>=TIMESTAMP '{mid}'")
            return split_query(name+'_a',left,alias,start,mid)+split_query(name+'_b',right,alias,mid,finish)
    data={}
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        fs={pool.submit(split_query,n,q,'a' if n=='consume_hourly' else 't') if n!='consume_cohorts' else pool.submit(run_query,n,q,out):n for n,q in queries.items()}
        for f in concurrent.futures.as_completed(fs):data[fs[f]]=f.result()
    # Split ranges can divide an hour. Merge those pieces before plotting.
    hours={}
    for x in data['consume_hourly']:
        key=(x['hour'],x['asset_id'],x['reason_id'])
        if key not in hours:hours[key]=dict(x)
        else:
            for amount in ['total_amount','participant_amount','active_amount']:hours[key][amount]+=x[amount]
    data['consume_hourly']=list(hours.values())
    controls={x['cohort']:x['users'] for x in data['consume_cohorts']}
    tasks=json.loads((ROOT/'config/task_names.json').read_text(encoding='utf-8'))
    players={};guilds={};by_type=defaultdict(lambda:{'personal_score':0,'guild_score':0,'personal_count':0,'guild_count':0})
    for x in data['depth_records']:
        pk=(x['activity_id'],x['user_id']);gk=(x['activity_id'],x['guild_id'])
        person=players.setdefault(pk,{'activity_id':pk[0],'id':pk[1],'score':0,'observed_score':0,'tasks':0,'league':x['league']})
        person['score']=max(person['score'],x['personal_score'] or 0)
        person['observed_score']+=x['score'] or 0;person['tasks']+=x['completions']
        guild=guilds.setdefault(gk,{'activity_id':gk[0],'id':gk[1],'score':0,'tasks':0,'league':x['league']})
        guild['score']+=x['score'] or 0;guild['tasks']+=x['completions']
        behavior=tasks.get(x['task_id'],{}).get('TaskType','unknown')
        b=by_type[behavior];prefix='personal' if x['owner']=='1' else 'guild'
        b[prefix+'_score']+=x['score'] or 0;b[prefix+'_count']+=x['completions']
    names={'441':'建筑加速','442':'科研加速','443':'招募加速','445':'治疗加速','420':'招募水手','432':'治疗水手','440':'消耗钻石','275':'英雄送礼','292':'升级好感','670':'升级英雄装备','646':'船只装备升级','444':'消耗英雄信物','332':'增长声望','143':'采集','410':'完成情报','451':'击败海兽','331':'拜访点赞','262':'升级建筑','800':'约会抽卡','311':'售卖赚金币','621':'黑市鉴定','4003':'海妖集结','901':'购买礼包','469':'公会帮助','466':'捐献公会银币'}
    behavior_rows=[dict(v,type=k,name=names.get(k,'未映射类型 '+k)) for k,v in by_type.items()]
    assert sum(x['score'] for x in guilds.values())==sum(x['observed_score'] for x in players.values())==sum(x['personal_score']+x['guild_score'] for x in behavior_rows)
    discrepancies=[dict(x) for x in players.values() if x['score']!=x['observed_score']]
    assert len({x['user_id'] for x in data['depth_records']})==controls['participants']
    for x in data['consume_hourly']:
        assert 0<=x['participant_amount']<=x['total_amount'] and 0<=x['active_amount']<=x['total_amount']
    reason_names={'hero_level_up':'英雄升级','hero_skill_up':'英雄技能升级','hero_star_up':'英雄升星','hero_break':'英雄突破','hero_equip_upgrade':'英雄装备升级','hero_equip_season_enchantment_upgrade':'英雄装备附魔','hero_fusion':'英雄融合','ship_assembly_upgrade_level_up':'船只部件升级','ship_assembly_upgrade_star_up':'船只部件升星','ship_assembly_skill_upgrade':'船只技能升级','ship_equip_upgrade':'船只装备升级','ship_upgrade_cost':'船只升级','mecha_level_upgrade':'海妖升级','mecha_skill_upgrade':'海妖技能升级','mecha_driver_upgrade':'驾驶员升级','mecha_driver_up_skill_cost':'驾驶员技能升级','mecha_skill_awaken_upgrade':'海妖觉醒升级','mecha_skill_awaken_unlock':'海妖觉醒解锁','UpgradeBuilding':'建筑升级','UnlockBuilding':'建筑解锁','tech_research':'科研研究','start_recruit_soldier':'招募水手','soldier_enhance':'水手强化','UpgradeSoldierEquip':'士兵装备升级','speed_up':'使用加速','tech_speed_up_research':'科研加速','FinishUpgradeBuilding':'立即完成建筑','finish_recruit_soldier':'立即完成招募','speed_up_cure_soldier':'治疗加速'}
    result={'begin':begin,'end':end,'cohorts':controls,'hourly':data['consume_hourly'],'players':list(players.values()),'guilds':list(guilds.values()),'task_types':behavior_rows,'thresholds':json.loads((ROOT/'config/score_depth.json').read_text(encoding='utf-8')),'reason_names':reason_names,'score_discrepancies':discrepancies,'definitions':{'participant':'本观察窗内有过任务完成记录的UID；非全部登船玩家','denominator':'按本轮快照固定观察窗内去重人数；参与分母用参与人群消耗，全服活跃分母用有登录人群消耗；总量不除人数','history':'参与人群回看整个观察窗，未来新增参与者会补齐该人群的历史消耗','depth':'个人为max(personalScore)，公会为完成打点finalScore之和；同额双记不再将两者相加；按实例隔离统计，不含零分玩家/公会','thresholds':'青铜基础奖励组9351/9321参考门槛，实际配置快照；不当成所有段位毕业门槛'}}
    (out/'advanced_verification.json').write_text(json.dumps({'passed':True,'hourly_rows':len(result['hourly']),'player_instances':len(players),'guild_instances':len(guilds),'sum_score':sum(x['score'] for x in guilds.values()),'score_discrepancy_count':len(discrepancies),'cohorts':controls},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    return with_type_players(result,data['depth_records'],tasks)
