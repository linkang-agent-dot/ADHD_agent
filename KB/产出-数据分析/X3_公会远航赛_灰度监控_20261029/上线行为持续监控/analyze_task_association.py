"""Reproduce task association from retained read-only warehouse and Loki evidence."""
import collections
import csv
import datetime as dt
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'钻石加速_任务关联_20261031'

def load(name):return json.loads((OUT/(name+'.json')).read_text(encoding='utf-8'))['rows']
def table(path):
    rows=list(csv.reader(path.open(encoding='utf-8-sig'),delimiter='\t'))
    return [dict(zip(rows[5],row)) for row in rows[6:] if row and row[0]]
def kind(c):
    if c['TaskType']=='440' and c['Parameter1']=='1002':return 'diamond'
    return 'speed' if c['TaskType'] in ['441','442','443','445'] else 'other'

def main():
    cfg={x['ID']:x for x in table(ROOT/'config/ActvGuildRegatta__ActvGuildRegattaTask.tsv')}
    conf=json.loads((ROOT/'config/monitor.json').read_text(encoding='utf-8'))
    items={'Item_'+x['ID']:x for x in table(Path(conf['source_item_snapshot']))}
    tasks=load('task_completions');uids={x['user_id'] for x in tasks}
    assert len(tasks)==11701 and len(uids)==2481
    for x in tasks:
        x['info']=json.loads(x['attribute1']);x['cfg']=cfg[str(x['info']['taskCfgId'])];x['kind']=kind(x['cfg'])
    runtimes=collections.defaultdict(set)
    for x in tasks:runtimes[x['user_id']].add(x['activity_id'])
    assert max(map(len,runtimes.values()))==1
    groups=[];counts=[];verification={'tasks':len(tasks),'participants':len(uids),'uid_multi_instance':0,'checks':[]}
    for k in ['diamond','speed']:
        daily=load(k+'_uid_daily')
        for win in ['whole_window','oct30']:
            ts=[x for x in tasks if x['kind']==k and (win=='whole_window' or x['created_at'][:10]=='2026-10-30')]
            group={x['user_id'] for x in ts}
            assert all(x['cfg']['PreTrace']=='1' for x in ts)
            counts.append({'metric':k,'window':win,'tasks':len(ts),'users':len(group),'threshold_sum':sum(float(x['cfg']['Count']) for x in ts)})
            for label,ids in [('completed',group),('not_completed',uids-group),('all',uids)]:
                base=sum(x['quantity'] for x in daily if x['user_id'] in ids and '2026-10-22'<=x['day']<='2026-10-28')/7
                post=sum(x['quantity'] for x in daily if x['user_id'] in ids and x['day']=='2026-10-30')
                groups.append({'metric':k,'group_window':win,'group':label,'players':len(ids),'baseline_daily':base,'post':post,'increment':post-base,'growth_pct':100*(post/base-1) if base else None})
        old=load_previous('behavior_assets_daily_corrected')
        metric={'diamond':'钻石消耗','speed':'加速道具净分钟'}[k]
        row=next(x for x in groups if x['metric']==k and x['group']=='all')
        base=sum(x['quantity'] for x in old if x['cohort']=='participants' and x['metric']==metric and '2026-10-22'<=x['day']<='2026-10-28')/7
        post=sum(x['quantity'] for x in old if x['cohort']=='participants' and x['metric']==metric and x['day']=='2026-10-30')
        assert abs(base-row['baseline_daily'])<0.01 and abs(post-row['post'])<0.01
        verification['checks'].append(k+' independent UID totals equal previous corrected daily aggregate')
    reasons=collections.defaultdict(lambda:[0,0])
    for x in load('diamond_reason_daily'):
        z=reasons[(x['reason_id'],x['reason_sub_id'])]
        if '2026-10-22'<=x['day']<='2026-10-28':z[0]+=x['quantity']/7
        if x['day']=='2026-10-30':z[1]+=x['quantity']
    shops={(x['ShopType']+'_'+x['ID']):x for x in table(OUT/'Shop__ShopItemCfg.tsv')}
    reason_rows=[{'reason':key[0],'sub_id':key[1],'name':shops.get(key[1],{}).get('item 查询',key[0]),'baseline':v[0],'post':v[1],'increment':v[1]-v[0]} for key,v in reasons.items()]
    reason_rows.sort(key=lambda x:x['increment'],reverse=True)
    assets=load('case_assets');cases=[]
    assert len(assets)==len({json.dumps(x,sort_keys=True) for x in assets})
    for uid in ['681908','994402','2814863']:
        reqs=[]
        for x in load('accept_requests_'+uid):
            reqs.append((dt.datetime.fromisoformat(x['timestamp']).replace(tzinfo=None),json.loads(x['line'].split('GuildRegattaTaskOpReq:')[1])))
        for x in tasks:
            if x['user_id']!=uid or x['created_at'][:10]!='2026-10-30' or x['kind']=='other':continue
            bi=x['info'];end=dt.datetime.fromisoformat(x['created_at'])
            prior=[(at,r) for at,r in reqs if at<end and r['op']==0 and r['type']==bi['taskType'] and r['slot']==bi['slot'] and str(r['activityId'])==x['activity_id']]
            if not prior:continue
            start,req=max(prior,key=lambda x:x[0])
            aa=[q for q in assets if q['user_id']==uid and start<=dt.datetime.fromisoformat(q['created_at'])<=end]
            diamonds=[q for q in aa if q['asset_id']=='Item_1002' and q['change_type']=='2']
            speed=[q for q in aa if items.get(q['asset_id'],{}).get('Type')=='5' and items[q['asset_id']].get('SubType') in ['1','2','3','4','5']]
            minutes=sum(float(q['change_count'])*int(items[q['asset_id']]['UseParameter'].split('|')[0])/60*(1 if q['change_type']=='2' else -1) for q in speed)
            cases.append({'server':x['server_id'],'uid':uid,'request_time':str(start),'completion_time':str(end),'task_cfg_id':bi['taskCfgId'],'task_name':x['cfg']['备注'],'quest_id_request':req['questId'],'diamond':sum(float(q['change_count']) for q in diamonds),'speed_net_minutes':minutes,'diamond_deductions':diamonds,'speed_asset_rows':speed})
    data={'method':{'cohort_cutoff':'2026-10-31 10:00:00','cohort_n':2481,'servers':108,'baseline':'2026-10-22—2026-10-28 /7','post_day':'2026-10-30','task_window':'2026-10-29 07:00:00—2026-10-31 10:00:00 exclusive','groups':'Each group is fixed before vs after; groups defined by completing corresponding task on Oct30. Non-completers can include accepted or unfinished tasks; not an unexposed control.','diamond_task':'TaskType440 AND Parameter1=1002; type440 alone includes other assets','speed_task':'TaskType441/442/443/445; includes speed-up item and instant gem finish effective time','limit':'Observational association; one post full day; selected completers and other events confound causality. Do not interpret increment share as causal attribution.','thresholds':'PreTrace=1, one current task, no cross-instance UIDs; whole-window sum is behavior counted toward tasks, not incremental effect. Oct30 completion thresholds may span previous day.','cases':'Nearest preceding same UID/runtime/type/slot accept request matched to successful completion BI; questId absent in BI; no successful accept ACK captured. Windows represent corroborated cases, not exhaustive attribution.'},'counts':counts,'groups':groups,'diamond_reasons':reason_rows,'cases':cases,'verification':verification}
    (OUT/'关联分析.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    def group(k,g):return next(x for x in groups if x['metric']==k and x['group_window']=='oct30' and x['group']==g)
    lines=['# 钻石、加速与远航任务的关联核查','', '结论：加速增长高度集中在当天完成加速任务的玩家，且案例能串起接取请求、资源扣除、完成任务；钻石也有明确任务相关案例，但直接钻石任务完成者只覆盖整体增量的一小部分，不能把整体钻石增长归因为远航。','', '固定截至10/31 10:00有完成记录的2481人、108服。以同一批玩家10/22—28日均对比10/30完整日；钻石为实际正常扣除，加速为道具扣除减多余/失败返还的净分钟。','', '| 指标 | 10/30完成对应任务人数 | 该组上线前日均 | 该组10/30实际 | 该组增长 | 当天未完成对应任务者增长 | 该组占总增量 |','|---|---:|---:|---:|---:|---:|---:|']
    for k,title,unit in [('speed','加速','分钟'),('diamond','钻石','钻石')]:
        g=group(k,'completed');other=group(k,'not_completed');total=group(k,'all')
        lines.append(f"| {title} | {g['players']} | {g['baseline_daily']:,.2f}{unit} | {g['post']:,.0f}{unit} | +{g['growth_pct']:.2f}% | +{other['growth_pct']:.2f}% | {100*g['increment']/total['increment']:.2f}% |")
    lines+=['','占增量指按这批固定UID分摊观察到的总增量，不是任务的因果贡献。当天未完成对应任务者不等于没接过任务；参与者、接取行为本身也有活跃偏好。','', '## 钻石的去向','', '商店购买由上线前日均3007.28万钻石升到5774.76万，增加2767.49万，占整体3902.30万钻石增量的70.92%。科研/建筑/招募/治疗秒完成合计增加441.65万，占11.32%；这些用途可能与加速或其他任务交叉，不能和钻石任务完成人群贡献相加。远航购买参赛次数（guild_regatta）当天花费7.07万，仅占整体增量0.18%。','', '| 商店内容 | 日均基线→10/30（万钻石） | 增加（万钻石） |','|---|---:|---:|']
    for x in [x for x in reason_rows if x['reason']=='shopitem_buy_item'][:8]:lines.append(f"| {x['name']} | {x['baseline']/10000:.2f}→{x['post']/10000:.2f} | {x['increment']/10000:.2f} |")
    lines+=['','商店商品名来自master 18709a47684311989d6f72e32084910db951c6ae的Shop配置；VIP点数、材料票等购买增长本身不能证明为了远航，可能有其他活动或养成节奏共同驱动。','', '## 具体案例（北京时间）','', '| 服 / UID | 接取请求→完成记录 | 任务 | 期间实际消耗 |','|---|---|---|---|']
    for x in sorted(cases,key=lambda x:(x['uid'],x['request_time'])):
        lines.append(f"| {x['server']} / {x['uid']} | {x['request_time'][11:19]}→{x['completion_time'][11:19]} | {x['task_name']} | {x['diamond']:,.0f}钻石；{x['speed_net_minutes']:,.0f}分钟道具加速 |")
    lines+=['','1420服681908：科研、招募250分钟任务都对应恰好250分钟净道具扣除；5,000钻石任务期间购买12份永生玫瑰，共18,000钻石，存在超额消费。2880服2814863：5,000钻石任务期间购买海瑶碎片，恰好花5,000钻石。以上是具体时间关联，不能把超额部分全部解释为任务新增。','', '## 任务计入量与边界','', '10/29 07:00—10/31 10:00内，155人完成167次钻石任务，配置门槛合计111.5万钻石；2036人完成5675次加速任务，门槛合计251.961万分钟。这是完成任务对应的最低计入量，不是相对基线新增量。任务可能跨日，因此不把10/30完成的门槛全记成10/30发生的消耗。加速任务按有效加速计数，可包含钻石秒完成；道具净分钟不能直接与任务门槛求覆盖率。','', '配置全部为接取后计数，玩家同一时刻只有一个当前任务；本次2481 UID未跨实例重复。日志案例按同UID/实例/个人或公会类型/槽位，匹配完成前最近的op=0请求；没有成功接取ACK，BI也没有questId，因此保留为接取请求与成功完成相互印证的窗口，不冒充逐笔归因。','', '## 复跑与验证','', 'query_task_association.py只读查询并保存原始SQL/采集时间/行数，任一查询达到50000行拒绝发布；analyze_task_association.py本地重算。案例原始日志accept_requests_*.json，资源流水case_assets.json，详细组表、去向、窗口和验证在关联分析.json。独立UID汇总与此前corrected日增长数据完全对账，任务11701条/2481人，各查询均未达截断上限。此次未改游戏代码、配置、生产状态或监控HTML。','']
    (OUT/'关联分析.md').write_text('\n'.join(lines),encoding='utf-8')
    print(json.dumps({'groups':[x for x in groups if x['group_window']=='oct30'],'cases':len(cases),'verification':verification},ensure_ascii=False,indent=2))

def load_previous(name):return json.loads((ROOT/'行为增长对比_20261031'/(name+'.json')).read_text(encoding='utf-8'))['rows']

if __name__=='__main__':main()
