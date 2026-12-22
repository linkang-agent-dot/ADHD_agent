"""Fixed-cohort, task-specific actual behavior growth; no game/config/UI mutations."""
import collections
import csv
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'其他任务_行为增长关联_20261031'

def read(path):return json.loads(path.read_text(encoding='utf-8'))
def rows(name):return read(OUT/(name+'.json'))['rows']
def tsv(path):
    a=list(csv.reader(path.open(encoding='utf-8-sig'),delimiter='\t'))
    return [dict(zip(a[5],x)) for x in a[6:] if x and x[0]]
def save(name,obj):(OUT/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

def main():
    cfg={x['ID']:x for x in tsv(ROOT/'config/ActvGuildRegatta__ActvGuildRegattaTask.tsv')}
    tasks=read(ROOT/'钻石加速_任务关联_20261031/task_completions.json')['rows']
    ids={x['user_id'] for x in tasks};assert len(ids)==2481 and len(tasks)==11701
    groups=collections.defaultdict(set);tasks_day=collections.Counter()
    for x in tasks:
        if x['created_at'][:10]!='2026-10-30':continue
        c=cfg[str(json.loads(x['attribute1'])['taskCfgId'])]
        key='Item_'+c['Parameter1'] if c['TaskType']=='440' else c['TaskType']
        groups[key].add(x['user_id']);tasks_day[key]+=1
    metric_defs=[('招募完成水手','招募水手','420','兵量','assets','assets'),('治疗完成水手','治疗水手','432','兵量','assets','assets'),('公会仓库捐献折银币','公会仓库捐献','466','折银币','assets','assets'),('购买4.99美元以上礼包','≥$4.99礼包订单','901','订单','orders','orders'),('4.99美元以上礼包付费额','符合价位订单金额','901','美元','orders','orders'),('参与击败海兽','海兽胜利参与','451','玩家参与记录','battle','battle'),('约会抽卡','约会抽卡（含免费）','800','抽数','draw','draw')]
    data=[];checks=[]
    def calc(metric,title,key,unit,source,z,compare=None):
        indexed={x['user_id']:x for x in z};assert len(indexed)==len(z)
        assert set(indexed)<=ids
        sets=[]
        for label,uidset in [('completed',groups[key]),('not_completed',ids-groups[key]),('all',ids)]:
            b=sum(indexed[u]['baseline'] for u in uidset if u in indexed)
            p=sum(indexed[u]['post'] for u in uidset if u in indexed)
            ninc=sum(indexed.get(u,{}).get('post',0)>indexed.get(u,{}).get('baseline',0) for u in uidset)
            sets.append({'group':label,'players':len(uidset),'baseline_daily':b,'post':p,'increment':p-b,'growth_pct':(p/b-1)*100 if b else None,'players_increased':ninc,'players_increased_pct':ninc/len(uidset)*100 if uidset else None})
        for col in ['baseline_daily','post','increment']:
            assert abs(sets[0][col]+sets[1][col]-sets[2][col])<0.001
        if compare:
            prev=read(ROOT/'行为增长对比_20261031'/('behavior_'+compare+'_daily_corrected.json'))['rows']
            prev=[x for x in prev if x['cohort']=='participants' and x['metric']==metric]
            b=sum(x['quantity'] for x in prev if '2026-10-22'<=x['day']<='2026-10-28')/7
            p=sum(x['quantity'] for x in prev if x['day']=='2026-10-30')
            assert abs(sets[2]['baseline_daily']-b)<0.001 and abs(sets[2]['post']-p)<0.001
            checks.append(metric+' equals previous corrected daily aggregate')
        item={'metric':metric,'title':title,'task_key':key,'unit':unit,'data_source':source,'completed_tasks_on_oct30':tasks_day[key],'groups':sets,'small_sample':len(groups[key])<15}
        data.append(item);return item
    for metric,title,key,unit,source,compare in metric_defs:
        z=[x for x in rows(source+'_uid_totals') if x['metric']==metric]
        calc(metric,title,key,unit,source,z,compare)
    # PiecesID can be shared by different hero qualities (51001 is 2/3/4).
    # Assets alone cannot recover actual hero quality at star-up; retain an
    # explicitly all-quality proxy. Universal exchange uses unambiguous IDs.
    calc('英雄升星信物','全品质信物用于升星（代理）','444','信物枚数','assets_uid_totals',
         [x for x in rows('assets_uid_totals') if x['metric']=='英雄升星信物'],'assets')
    hero=rows('hero_quality_uid_totals')
    for reason,title in [('hero_exchange_piece','史诗/传奇万能信物兑换')]:
        z=collections.defaultdict(lambda:{'baseline':0,'post':0})
        for x in hero:
            if x['reason_id']==reason:
                z[x['user_id']]['baseline']+=x['baseline'];z[x['user_id']]['post']+=x['post']
        calc(reason,title,'444','信物枚数','hero_quality_uid_totals',[dict(user_id=u,**v) for u,v in z.items()])
    conf=read(ROOT/'config/monitor.json');items={'Item_'+x['ID']:x for x in tsv(Path(conf['source_item_snapshot']))}
    extra=rows('other_consumable_uid_totals')
    for metric in sorted({x['metric'] for x in extra}):
        calc(metric,items[metric]['Name'],metric,'道具原始数量','other_consumable_uid_totals',[x for x in extra if x['metric']==metric])
    covered={'420','432','440','444','451','466','800','901','441','442','443','445'}
    unmeasured=collections.defaultdict(list)
    for x in cfg.values():
        if x['TaskType'] not in covered and len(unmeasured[x['TaskType']])<1:unmeasured[x['TaskType']].append(x['备注'])
    method={'cohort':'Fixed 2481 UIDs with completed cfg109401 task by cutoff; excludes2105947; 108 deployed servers; includes zero behavior UIDs','task_window':'2026-10-29 07:00:00 <= t < 2026-10-31 10:00:00 Beijing','baseline':'2026-10-22 to2026-10-28 full days /7','post':'2026-10-30 00:00:00 to2026-10-31 00:00:00 Beijing; formal starts08:00','grouping':'Completed corresponding task on Oct30 vs remaining participants; same fixed group before and after, not randomized/unexposed controls','growth_denominator':'Each fixed subgroup own baseline actual quantity; not daily DAU; all-group uses same2481 including zeros','missing_rows':'Only absent nonzero behavior UID/metric rows imputed zero after source query cap check and seven independent aggregate controls; not treating failed queries as zero','hero':'Hero__Hero@master18709a47684311989d6f72e32084910db951c6ae PiecesID qualities3,4 plus universal52002,52003; star_up vs exchange separate to avoid inventory double counting','consumables':'TaskType440 split by Parameter1; normal deductions only, excluded GM/recycle; consumption not acquisition','scope':'Remaining common behavior tasks from prior top12 and nine non-diamond consumption items; remaining13 task types not yet matched to actual behavior; not reported as no effect','causal_limit':'One post full day; selection on completing behavior task and concurrent activities; association does not establish incremental causal effect.'}
    method['hero']='Upgrade proxy uses all-quality hero_star_up token consumption; actual upgraded quality unavailable from asset_id because hero PiecesID can be shared across quality2/3/4 (e.g.51001). Task-specific quality3/4 star-up growth unverified. Universal exchange52002/52003 is unambiguous and reported separately; never add exchange and star-up as net inventory consumption.'
    save('其他任务增长.json',{'method':method,'metrics':data,'unmeasured_task_types':dict(unmeasured),'verification':checks})
    def pct(v):return '无基线/无完成者' if v is None else f'{v:+.1f}%'
    def line(x):
        a,b,c=x['groups'];note='（小样本）' if x['small_sample'] and a['players'] else ''
        return f"|{x['title']}|{a['players']}{note}|{pct(a['growth_pct'])}|{pct(b['growth_pct'])}|{pct(c['growth_pct'])}|"
    main=[x for x in data if not x['metric'].startswith('Item_')]
    extra=[x for x in data if x['metric'].startswith('Item_')]
    lines=['# 其他远航任务与实际行为增长','', '**结论：礼包购买、招募、捐献、海兽参与的增长集中在对应任务完成者；治疗和约会只在完成者群体增长，全部参与者没有同步增长。信物升星仅能提供全品质代理，不能精确判断任务限定品质。部分具体道具消耗也明显增加。**','', '本轮是既有监控的逐项定量跟进，不是全活动付费复盘或新界面。固定108服、2481名截至10/31 10:00有任务完成记录的玩家；同一批玩家、同一分组回看10/22—28日日均，对比10/30完整日。分组按10/30是否完成对应任务；未完成者可能接过/放弃/尚未完成，不是未接触任务的随机对照。','', '## 主要行为：礼包和招募增长最清楚，其他项目需区分局部与整体','', '窗口/服段：108服；基线10/22—28日均，观察10/30全日；各组分母固定为表内玩家，增长率分母为该组自身基线行为量，零行为者保留。','', '| 对应真实行为 | 当天完成对应任务人数 | 完成者自身增长 | 其余参与者增长 | 全部2481人增长 |','|---|---:|---:|---:|---:|']
    lines.extend(line(x) for x in main)
    lines+=['', '礼包：171人组符合价位订单数约420→806，其他2310人828→803；金额增长45.4%低于订单增长91.8%，显示订单向较低价位移动，不能仅看单数当等比例付费拉深。这些是全游戏符合任务价位的有效订单，不是远航通行证收入。','', '招募：294人组完成兵量64.90万→105.93万，+63.2%；组外+3.4%，支持明显的定向行为增长。统计包含训练和晋升完成量，不等于净新增兵力。','', '公会仓库捐献：330人组折银币709.03万→945.57万，+33.4%；组外下降3.7%，所以全部参与者仅+3.7%。海兽：157人组玩家胜利参与记录9748→14449，+48.2%；组外基本持平，全部参与者+3.3%。包含集结自动/离线参与，不当独立击杀数或新增活跃。','', '治疗和约会：对应任务完成者分别+24.9%和+361.7%，全部参与者仍-13.6%和-18.6%。这能说明任务完成者消费集中，不能据此说任务让整体增长，也不能证明任务阻止了多大跌幅。约会81人组日均600→2771抽，基数小，含免费抽取，不当付费抽取。','', '英雄信物：实际被升星英雄的品质不能仅凭资产ID识别。Hero.PiecesID存在跨品质复用（如51001同时用于格蕾丝品质2/3/4），因此按PiecesID筛成史诗/传奇的升星结果已撤回。保留全品质信物升星消耗代理：信物任务152人组+16.1%，组外+0.3%，全体+1.3%，不能据此单独认定史诗/传奇升星任务效果。万能兑换的52002/52003可明确识别史诗/传奇，同组+113.2%、全体+9.3%。兑换与升星分开，不能相加当净库存消耗。','', '## 指定道具：驯养经验、高级木板等增长明显；有小样本','', '窗口/服段/分母与上表一致：108服，10/22—28日日均对10/30，固定2481人；按TaskType440且Parameter1等于具体道具分组。统计实际扣除，不是获得量，也不把不同道具数量相加。','', '| 对应消耗道具 | 当天完成该道具任务人数 | 完成者自身增长 | 其余参与者增长 | 全部2481人增长 |','|---|---:|---:|---:|---:|']
    lines.extend(line(x) for x in extra)
    lines+=['', '驯养经验110人组由日均2277.34万→17393.11万，+663.7%，组外-5.4%，整体+28.4%。高级木板63人组+551.7%，组外也+35.3%，整体+50.7%；后者存在广泛同步增长，不能把全部增量解释为任务驱动。','', '低温蜡烛24人组+2315.0%，但自身基线仅95.91万、观察日2316.26万，需结合低基数读；神秘金属仅11人完成，标小样本，不凭高百分比改任务投放。异国美酒也仅22人完成。','', '同游票在配置有任务，但10/30没有对应完成者；全体消耗+41.0%不能据此归给该任务，也不能把未完成当未接取。','', '## 范围、来源与未核项','', '本轮覆盖此前主要任务剩余7类（礼包、招募、治疗、捐献、英雄信物、海兽、约会）及9种非钻石指定道具；钻石/加速见上一份关联分析。其余13种任务尚未逐一建立真实行为计量，不以任务积分代替增长。未核列表：'+ '；'.join(f'{k}：{v[0]}' for k,v in unmeasured.items())+'。','', '来源①：行为增长对比_20261031/日增长分析.md、对应*_corrected.json与钻石加速_任务关联_20261031/task_completions.json（冻结10:00窗）；②：master18709a4任务/Item/Hero快照，TriggerMeta的招募/治疗/信物/捐献/充值/约会触发，HeroMeta.Star.cs升星与万能兑换，UnionMeta.Warehouse.Msg.cs捐献，DateMemoryMeta.cs抽数（本轮为本地代码调用链复核，未另做线上二进制对照）；③：本目录*_uid_totals.json，均保留真实SQL、查询时间、完整返回行，未达50000上限；八项原始UID汇总（含全品质升星代理）与此前corrected每日汇总完全对账。','', '局限：对应行为增长后更容易完成任务，存在反向选择；同期活动、自然节奏也有影响。当前只有主上线后一个完整自然日，结论是关联，未验证因果新增量。完整日口径与前轮一致；今天未完的数据不对全天基线报涨跌。','', '复跑query_other_task_association.py会重用冻结corrected SQL中已校正的指标定义，并取UID基线/观察日；新日期需同时修改冻结窗与来源，不能默默切换state。英雄数据通过hero_quality_uid_totals.json独立补查；其中hero_star_up按PiecesID识别品质的分支作废，仅hero_exchange_piece分支用于精确史诗/传奇兑换，原SQL保留以便审计；analyze_other_task_association.py仅重算本地JSON。','']
    (OUT/'其他任务增长分析.md').write_text('\n'.join(lines),encoding='utf-8')
    print(json.dumps({'metrics':len(data),'reconciled':checks,'unmeasured_types':len(unmeasured),'summary':[{'name':x['title'],'n':x['groups'][0]['players'],'completed_pct':x['groups'][0]['growth_pct'],'other_pct':x['groups'][1]['growth_pct'],'all_pct':x['groups'][2]['growth_pct']} for x in data]},ensure_ascii=False,indent=2))

if __name__=='__main__':main()
