"""Produce family × warehouse R-tier modes, preserving raw counts and missing-data states."""
from pathlib import Path
from collections import defaultdict,Counter
import json
from decimal import Decimal
ROOT=Path(__file__).resolve().parent
DATA=Path(r'C:\ADHD_agent\KB\产出-数据分析\X3_多倍券_SKU购买力对照_20261109')
gt=json.loads((DATA/'ground_truth.json').read_text(encoding='utf-8'))
proposal=json.loads((ROOT.parent/'proposed_config_rows.json').read_text(encoding='utf-8'))
raw=json.loads((ROOT/'rlevel_sku_counts.json').read_text(encoding='utf-8'))
audit=json.loads((ROOT/'rlevel_audit.json').read_text(encoding='utf-8'))['data']
assert not any(r['records'] or r['users'] for r in audit if r['section']=='duplicate_audit')
assert len({r['partition_date'] for r in audit if r['section']=='daily_distribution'})==30
ids=list(map(str,gt['selected_ids']));catalog={str(r['id']):r for r in gt['catalog'] if str(r['id']) in ids}
new={r['OriginalPackID']:r['NewPackID'] for r in proposal['ProposedCouponPackMapping']}
families=defaultdict(list)
for sku in ids:families[catalog[sku]['family']].append(sku)
counts={(r['rlevel'],r['iap_id']):int(r['orders']) for r in raw['data']}
assert len(counts)==len(raw['data'])
assert all(int(r['orders'])==int(r['distinct_orders']) for r in raw['data'])
assert sum(counts.values())==5884
assert sum(Decimal(str(r['gmv'])) for r in raw['data'])==Decimal('30576.16')
for sku in ids:
    assert sum(v for (rl,s),v in counts.items() if s==sku)==catalog[sku]['sales30']['orders'],sku
tiers=[('xiaoR','小R'),('zhongR','中R'),('daR','大R'),('chaoR','超R')]
assert set(r['rlevel'] for r in raw['data'])<=set(x[0] for x in tiers)|{'unclassified'}
records=[]
for family,skus in families.items():
    skus.sort(key=lambda s:(float(catalog[s]['price']),s))
    for code,label in tiers+[('unclassified','未分级')]:
        n=sum(counts.get((code,s),0) for s in skus)
        top=max(counts.get((code,s),0) for s in skus)
        tied=[s for s in skus if counts.get((code,s),0)==top]
        if n:
            winner=tied[0];status='observed' if len(tied)==1 else 'positive_tie_lower_price_proposal'
        elif len(skus)==1:
            winner=skus[0];status='single_tier_no_orders'
        else:
            winner=None;status='no_orders_no_default'
        records.append(dict(family=family,rlevel_code=code,rlevel=label,
            default_original_sku=winner,default_new_sku=new[winner] if winner else None,
            price_usd=catalog[winner]['price'] if winner else None,
            winning_orders=top,family_r_orders=n,share=top/n if n else None,
            status=status,tied_skus=tied if n and len(tied)>1 else [],
            sku_orders=[dict(original_sku=s,new_sku=new[s],price_usd=catalog[s]['price'],orders=counts.get((code,s),0)) for s in skus]))
totals=Counter()
for r in raw['data']:totals[r['rlevel']]+=int(r['orders'])
out=dict(status='只读统计建议，未写业务配置或代码',window_start='2026-10-10',window_end_inclusive='2026-11-08',timezone='UTC+8',
    definition='按订单当日dl_user_rlevel_all_info归类；分母=同族、同R、19候选SKU内有效支付订单；按订单数而非人数或GMV选择最大档',
    rlevel_join='LEFT JOIN on user_id + partition_date；未匹配单独unclassified，不推断非R',
    source_tables=['iceberg.v1090.ods_user_order','iceberg.v1090.dl_user_rlevel_all_info'],
    query_timestamp=raw['queried_at'],datasource='TRINO_HF',orders=5884,gmv_usd=30576.16,rlevel_orders=dict(totals),
    main_rows=40,unclassified_rows=10,records=records,
    no_sample_policy='单档族仍唯一档位，但占比null；多档族缺样本不虚构最大档。运行时未分级建议最低价，尚未落配置。',
    positive_tie_policy='本轮没有正订单并列；未来并列时优先低价为建议规则，非本轮用户额外拍板。')
(ROOT/'rlevel_default_mapping.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
def render(rows):
    lines=['|类|R级|默认SKU（原 → 新）|价格|最大档订单 / 同类同R订单|占比|说明|','|---|---|---|---:|---:|---:|---|']
    for r in rows:
        sku=f"{r['default_original_sku']} → {r['default_new_sku']}" if r['default_original_sku'] else '—'
        price=f"${r['price_usd']:.2f}" if r['price_usd'] is not None else '—'
        share=f"{r['share']:.2%}" if r['share'] is not None else '—'
        note={'observed':'单档族' if len(r['sku_orders'])==1 else '', 'single_tier_no_orders':'该R级无订单；仅此一档','no_orders_no_default':'无样本，不虚构默认'}.get(r['status'],'并列时低价（建议）')
        lines.append(f"|{r['family']}|{r['rlevel']}|{sku}|{price}|{r['winning_orders']} / {r['family_r_orders']}|{share}|{note}|")
    return '\n'.join(lines)
main=[r for r in records if r['rlevel_code']!='unclassified'];unknown=[r for r in records if r['rlevel_code']=='unclassified']
text='''# 多倍券：类 × R 级默认档（30天订单）

这张表用于确定专区初次打开时默认显示哪一档；原入口明确传入SKU时仍优先定位原档，玩家可以继续手动切档。

**结论**：治疗、通用加速、异国美酒、海妖驯养在四个R级中都以最低价候选档成交最多；传奇信物小/中R默认$9.99、大/超R默认$19.99；地牢药水小/中/大R默认$2.99，超R默认$1.99。推荐页的加速保留三档切换。

口径：2026-10-10—2026-11-08完整30天，UTC+8，X3全部有效支付服，`pay_status=1 AND actual_charge>0`，与ground_truth同窗同条件。采用**下单当天**数仓R级（xiaoR/zhongR/daR/chaoR），不自行重造付费金额阈值；这用于展示推荐，不是活动因果评估的开场前固定分层。

每个格子的占比 = 该默认原SKU订单数 ÷ 同类同R级在**已批准19个候选SKU内**的订单总数；不是该SKU的GMV占比、不是去重买家占比，也不把候选外高价包混进分母。表中“原→新”明确统计依据与未来购买SKU的关系。

## 主表：10类 × 4个R级

'''+render(main)+'''

单档族的100%只说明候选集中只有这一档，不证明其他未纳入档位没有需求。小R船只养成0单，但本族只有一个候选SKU，因此仍显示唯一档；占比记“—”，不写100%。少量订单格子已给出分子/分母，未加未经授权的样本门槛去改写最大档。

## 未分级订单（单列，不等同非R）

69 / 5884单（1.17%）未匹配下单当天R快照。保留在这里并计入总量对账，不塞入小R或非R；这些是缺分级的有效付费订单。运行时无R级/新玩家建议最低价兜底，**这是建议，未当成用户拍板写入配置**。该档无样本的多档族不虚构占比或统计默认。

'''+render(unknown)+'''

## 数据与核对

- 补查80个非零R×SKU聚合格；对全部19原SKU逐一与ground_truth.sales30.orders相等。总计5884单、$30576.16，与原报告完全对上，未因R表关联放大订单。
- R快照覆盖完整30天；每日user_id无重复、无多标签。已分级5815单（98.83%）：小R1848、中R2629、大R872、超R466；未分级69。
- 主表40行，未分级附表10行；无正订单并列冠军。未来同数时低价优先仅为建议，不伪称本轮用户额外确认。
- 数据文件：[完整映射及各档订单](rlevel_default_mapping.json)、[原始聚合](rlevel_sku_counts.json)、[SQL](rlevel_sku_counts.sql)、[R快照唯一性](rlevel_audit.json)。权限与字段分别保存在permissions/columns文件。RAG指标参考服务本轮超时，采用既有X3 R级KB并直接验证授权数据表，未借用外网定义。
- 只补KB数据和方案。尚未改业务TSV、代码、协议、活动；价值折钻/总敞口以及导表编译实机门禁仍沿主方案执行。
'''
(ROOT/'R级默认档表.md').write_text(text,encoding='utf-8')
print(json.dumps(dict(main_rows=len(main),unclassified_rows=len(unknown),orders=sum(totals.values()),unclassified=totals['unclassified'],positive_ties=sum(r['status']=='positive_tie_lower_price_proposal' for r in records)),ensure_ascii=False))
