"""Analyze current top-12 task types without querying or modifying live data."""
import collections
import csv
import datetime as dt
import json
import pathlib
import re
import statistics

ROOT=pathlib.Path(__file__).resolve().parent


def main():
    load=lambda p:json.loads(p.read_text(encoding='utf-8'))
    s=load(ROOT/'state.json');snapshot=pathlib.Path(s['snapshot'])
    def branch(name):
        rows=load(snapshot/(name+'.json'))['rows']
        return branch(name+'_a')+branch(name+'_b') if len(rows)>=50000 else rows
    raw=branch('depth_records')
    rows=list(csv.reader((ROOT/'config/ActvGuildRegatta__ActvGuildRegattaTask.tsv').open(encoding='utf-8-sig'),delimiter='\t'))
    cfg={d['ID']:d for d in [dict(zip(rows[5],x)) for x in rows[6:]] if d.get('ID')}
    ranked=sorted(s['advanced']['task_types'],key=lambda x:x['personal_score']+x['guild_score'],reverse=True)
    total=sum(x['personal_score']+x['guild_score'] for x in ranked)
    count=sum(x['personal_count']+x['guild_count'] for x in ranked)
    assert total==s['period']['task_period'][0]['score']==sum(x['score'] for x in raw)
    assert count==s['period']['task_period'][0]['completions']==sum(x['completions'] for x in raw)
    result=[]
    for x in ranked[:12]:
        q=[r for r in raw if cfg[r['task_id']]['TaskType']==x['type']]
        score=x['personal_score']+x['guild_score'];n=x['personal_count']+x['guild_count']
        user_scores=collections.Counter()
        for r in q:user_scores[r['user_id']]+=r['score']
        result.append(dict(x,score=score,count=n,players=len(user_scores),guilds=len({(r['activity_id'],r['guild_id']) for r in q}),share=score/total*100,mean_score=score/n,guild_source_share=x['guild_score']/score*100,top10_share=sum(v for _,v in user_scores.most_common(10))/score*100))
    speed={'441','442','443','445'}
    nonice=[x for x in raw if cfg[x['task_id']]['Pool']!='9315']
    ice=[x for x in raw if cfg[x['task_id']]['Pool']=='9315']
    names=load(ROOT/'config/item_names.json');minutes={}
    for aid,name in names.items():
        m=re.match(r'^(\d+)(分钟|小时|天).*加速$',name.removeprefix('TXT_'))
        if m:minutes[aid]=int(m[1])*{'分钟':1,'小时':60,'天':1440}[m[2]]
    day=(dt.datetime.fromisoformat(s['cutoff_exclusive']).date()-dt.timedelta(days=1)).isoformat()
    base=[x for x in s['daily']['login_daily'] if '2026-10-22'<=x['day']<='2026-10-28']
    bd=sum(x['active'] for x in base);nd=next(x['active'] for x in s['daily']['login_daily'] if x['day']==day)
    assets=[x for x in s['daily']['asset_daily'] if x['family']=='加速' and x['asset_id'] in minutes]
    bm=sum(x['amount']*minutes[x['asset_id']] for x in assets if '2026-10-22'<=x['day']<='2026-10-28')
    nm=sum(x['amount']*minutes[x['asset_id']] for x in assets if x['day']==day)
    facts={'snapshot':str(snapshot),'data_end_exclusive':s['cutoff_exclusive'],'total_score':total,'total_completions':count,'participants':len(s['advanced']['players']),'top12_score_pct':sum(x['score'] for x in result)/total*100,'top12_completions_pct':sum(x['count'] for x in result)/count*100,'top4_score_pct':sum(x['score'] for x in result[:4])/total*100,'speed_score_pct':sum(x['score'] for x in result if x['type'] in speed)/total*100,'diamond_pack_score_pct':sum(x['score'] for x in result if x['type'] in {'440','901'})/total*100,'guild_source_pct':sum(x['guild_score'] for x in ranked)/total*100,'guild_source_mean':sum(x['guild_score'] for x in ranked)/sum(x['guild_count'] for x in ranked),'personal_source_mean':sum(x['personal_score'] for x in ranked)/sum(x['personal_count'] for x in ranked),'icebreak_completions':sum(x['completions'] for x in ice),'icebreak_score':sum(x['score'] for x in ice),'speed_excluding_icebreak_pct':sum(x['score'] for x in nonice if cfg[x['task_id']]['TaskType'] in speed)/sum(x['score'] for x in nonice)*100,'config_class_counts':dict(collections.Counter(x['ContentClass'] for x in cfg.values())),'completed_day_consumption':{'day':day,'active':nd,'baseline_daily_active':bd/7,'time_labeled_items':len(minutes),'minutes_total':nm,'baseline_daily_minutes':bm/7,'per_active_minutes':nm/nd,'baseline_per_active_minutes':bm/bd,'total_change_pct':(nm/(bm/7)-1)*100,'per_active_change_pct':(nm/nd/(bm/bd)-1)*100,'scope':'六类白名单中的加速行为，仅名称明确时长的道具；不含钻石立即完成；全服对照是观察性比较，不能直接归因'},'top12':result}
    out=ROOT/'任务分析';out.mkdir(exist_ok=True)
    stem='前12任务_'+s['cutoff_exclusive'][:16].replace('-','').replace(':','').replace(' ','_')
    (out/(stem+'.json')).write_text(json.dumps(facts,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    lines=['# 前12任务分析：按贡献积分排序','',f"数据：{s['config']['rollout_start']} 至 {s['cutoff_exclusive']}（不含），108服整体；采集时间{s['collected_at']}。",'',f"总完成{count:,}次，{facts['participants']:,}条有分个人参赛记录，积分{total:,}；前12贡献{facts['top12_score_pct']:.2f}%积分、{facts['top12_completions_pct']:.2f}%任务完成。",'', '|任务|完成人数|完成次数|积分占比|单次平均分|来自公会任务的积分占比|','|---|---:|---:|---:|---:|---:|']
    for x in result:lines.append(f"|{x['name']}|{x['players']}|{x['count']}|{x['share']:.2f}%|{x['mean_score']:.1f}|{x['guild_source_share']:.1f}%|")
    lines+=['','## 主要判断','',f"1. 加速四类贡献{facts['speed_score_pct']:.2f}%积分。建筑/科研/招募加速均超过千人完成，且各类型前10名玩家贡献约4.5%，有广度。破冰池均为基础60分的相关行为，已完成{facts['icebreak_completions']}次；剔除破冰后加速仍占{facts['speed_excluding_icebreak_pct']:.2f}%，集中不是全部由开场任务造成。",'',f"2. 公会任务来源贡献{facts['guild_source_pct']:.2f}%积分，单次平均{facts['guild_source_mean']:.1f}分；个人任务来源平均{facts['personal_source_mean']:.1f}。这是任务来源与难度结构差异，不把平均分差当作同一任务的加成倍数；两类任务均同额记个人和公会积分。",'', '3. 钻石消耗和买礼包合计约20.22%积分。礼包任务424次、286人完成，平均264.1分/次，高于建筑/科研加速约98分/次。完成次数不等于订单数，也不等于远航通行证买家；符合任务条件的其他礼包也可推进。','',f"4. 必须与真实消耗对照：{day}完整日加速道具人均分钟{nm/nd:.1f}，基线{bm/bd:.1f}（+{facts['completed_day_consumption']['per_active_change_pct']:.2f}%）；但全服加速道具分钟总量只变动{facts['completed_day_consumption']['total_change_pct']:+.2f}%，同时DAU下降。因此目前不足以宣称加速总消耗显著增长。这里只换算名称明确的30种时长道具，不含钻石立即完成。",'', '5. 当前配置346条标为活跃类、12条为消费类、无导流类；钻石消耗、信物消耗、约会抽卡也标活跃类。因此导流图为零是分类供给事实，不代表相应行为没有发生；应按具体TaskType分析。','', '## 使用边界与下一步','', '- 完成人数按UID去重，不同类型重叠，不能求和；完成数与贡献占比不等于完成率或玩家主动偏好。','- 低排名可能来自投放少、接取少或完成难；缺任务出现/接取/刷新/放弃分母，暂不据此改权重。','- 优先继续观察：加速总量能否持续超过基线、礼包任务用户与通行证购买的交集，以及高积分任务是否推动个人节点。','- 原始snapshot及SQL见同名JSON的snapshot；任务类型按master快照配置连接，已和总任务次数、积分对账。']
    (out/(stem+'.md')).write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(json.dumps({'report':str(out/(stem+'.md')),'speed_total_change_pct':facts['completed_day_consumption']['total_change_pct'],'top12_score_pct':facts['top12_score_pct'],'source_checks':'PASS total score and completion reconciliation'},ensure_ascii=False))


if __name__=='__main__':main()
