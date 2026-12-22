"""Combine verified behavior growth with task-completer increment shares."""
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'任务行为增长总表_20261031'

def read(path):return json.loads(path.read_text(encoding='utf-8'))
def pct(v):return '—' if v is None else f'{v:+.1f}%'

def main():
    OUT.mkdir(exist_ok=True)
    other=read(ROOT/'其他任务_行为增长关联_20261031/其他任务增长.json')
    first=read(ROOT/'钻石加速_任务关联_20261031/关联分析.json')
    assert first['method']['cohort_n']==2481
    metrics=[]
    for key,title,unit in [('diamond','钻石消耗','钻石'),('speed','加速道具净分钟','分钟')]:
        gs=[x for x in first['groups'] if x['metric']==key and x['group_window']=='oct30']
        metrics.append({'title':title,'unit':unit,'metric':key,'groups':gs})
    metrics+=other['metrics']
    for m in metrics:
        by={x['group']:x for x in m['groups']};a=by['completed'];b=by['not_completed'];c=by['all']
        assert a['players']+b['players']==c['players']==2481
        for x in [a,b,c]:x['increment']=x['post']-x['baseline_daily']
        assert abs(a['increment']+b['increment']-c['increment'])<0.001
        share=100*a['increment']/c['increment'] if c['increment']>0 else None
        m['increment_share_pct']=share
        m['increment_share_status']='overall_decline_not_reported_as_growth_contribution' if c['increment']<=0 else 'no_completed_task_players' if a['players']==0 else 'valid_observed_increment_share'
        m['signed_increment_ratio_pct']=100*a['increment']/c['increment'] if c['increment'] else None
    assert len(metrics)==20
    method={'window':'10/22—28 seven-day daily mean vs10/30 full day, Beijing; formal starts08:00; fixed cutoff10/31 10:00','scope':'108 deployed servers, fixed2481 participants with completed task, excludes2105947; overall means these2481, not all active players on108servers','group':'Completed corresponding task on10/30 vs other fixed participants, not unexposed/randomized controls','contribution':'(task-completer Oct30 actual minus same players baseline daily mean)/(all2481 Oct30 actual minus all2481 baseline daily mean). This is observed increment share, not causal attribution or task-score contribution.','negative':'For overall decline, do not publish signed negative denominator as positive growth contribution; retain absolute subgroup increments and raw signed ratio in JSON for audit.','over100':'Other participants decrease and offset some task-completer increase; therefore >100% is valid. Never add rates across different metrics/resources.','limits':'All-quality star-up proxy; universal exchange separately exact; generic speed-up items cannot be split into actual task destinations; 13 further task types remain unmeasured.'}
    obj={'method':method,'metrics':metrics,'unmeasured_task_types':other['unmeasured_task_types']}
    (OUT/'增长与贡献率.json').write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    lines=['# 远航任务行为增长与增量贡献率总表','', '**同口径汇总20项：加速增量几乎全部集中在对应任务完成者；礼包订单和招募也有广泛增长。驯养经验等项目的完成者增量超过整体净增量，是因为其他参与者在下降。治疗、约会等整体下降项目不报正向增长贡献率。**','', '窗口/服段/分母：108个开启服，固定截至10/31 10:00有完成记录的2481名参与玩家；10/30完整日对10/22—28七日日均。表中“全部”仅指这2481人，不能等同108服全体活跃玩家。任务组=10/30完成对应任务的人，分组前后固定，零行为也保留。','', '增长贡献率=任务组实际行为增量÷全部参与者同一行为增量。不是任务积分贡献、不是因果新增率。超过100%表示组外下降抵消部分增量；整体下降的项目标“—”，并在下表列实际增减。不同道具/行为的贡献率不能相加。','', '| 行为 | 任务组人数 | 任务组增长 | 其他参与者增长 | 全部参与者增长 | 增长贡献率 |','|---|---:|---:|---:|---:|---:|']
    for m in metrics:
        a,b,c=m['groups'];share='—（整体下降）' if m['increment_share_pct'] is None else f"{m['increment_share_pct']:.1f}%"+('（无完成者）' if a['players']==0 else '')
        n=str(a['players'])+('（小样本）' if 0<a['players']<15 else '')
        lines.append(f"|{m['title']}|{n}|{pct(a['growth_pct'])}|{pct(b['growth_pct'])}|{pct(c['growth_pct'])}|{share}|")
    lines+=['','## 整体下降项目：完成者仍增加，但未扭转全部参与者下降','', '窗口/服段与上表相同。数量差值=10/30实际量−10/22—28日均，不把不同单位求和。','', '| 行为 | 单位 | 任务组增减 | 其他参与者增减 | 全部参与者增减 |','|---|---|---:|---:|---:|']
    for m in metrics:
        if m['increment_share_pct'] is not None:continue
        a,b,c=m['groups'];lines.append(f"|{m['title']}|{m['unit']}|{a['increment']:+,.2f}|{b['increment']:+,.2f}|{c['increment']:+,.2f}|")
    lines+=['','## 读数边界与未核项','', '信物升星只保留全品质代理（任务组+16.1%、全部+1.3%）：同一PiecesID跨品质共享，无法从资产ID精确判被升星英雄品质；旧+46.6%/-0.5%断言已撤回。史诗/传奇万能兑换可用52002/52003精确识别，与升星分列避免两道消耗相加。','', '加速为道具扣减减多余/失败返还的净分钟，任务组按四种加速任务合并；通用加速用途缺字段，不能伪拆四种实际用途。礼包金额指全游戏符合任务价位的有效订单金额，不是远航专属收入；海兽是玩家胜利参与记录，含自动参与；训练/晋升完成量不是净新增兵力。','', '同游票无10/30完成者，0%只指这批“完成者”没有观察到增量，不代表没人接取或活动完全没影响。神秘金属11人小样本；低温蜡烛24人、异国美酒22人且基线低，百分比大不能直接据此改配置。','', '仍未量化真实行为的13类：'+ '；'.join(v[0] for v in other['unmeasured_task_types'].values())+'。这些标未核，不当无增长。','', '来源：①前轮已核真实行为日增长与两份关联分析；②冻结master18709a4任务/Item/Hero配置及已核触发链，Hero.PiecesID跨品质歧义已显式处理；③对应原始数仓SQL和六份UID结果。此脚本只合并已核数字，不重新取数或修改生产、监控界面。结果经20项增量分解复核。当前只有一个上线后完整日，任务完成分组存在自选择，不能将增量贡献率解读为因果贡献。','']
    report=OUT/'增长与贡献率总表.md';report.write_text('\n'.join(lines),encoding='utf-8')
    verify={'checks':['20 metrics','all cohorts fixed2481','subgroup increments sum to total','positive-total share formula only','negative-total rows retain raw changes','all-quality star-up proxy kept'],'report_sha256':hashlib.sha256(report.read_bytes()).hexdigest(),'source_jsons':{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [ROOT/'其他任务_行为增长关联_20261031/其他任务增长.json',ROOT/'钻石加速_任务关联_20261031/关联分析.json']}}
    (OUT/'verification.json').write_text(json.dumps(verify,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'report':str(report),'verified':verify},ensure_ascii=False,indent=2))

if __name__=='__main__':main()
