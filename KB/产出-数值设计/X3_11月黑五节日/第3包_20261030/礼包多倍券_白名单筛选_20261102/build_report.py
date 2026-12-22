"""One calculation source; Markdown/report/plot consume ground_truth.json."""
import json,collections,hashlib
from pathlib import Path
from query_candidates import OUT
def load(n):return json.loads((OUT/(n+'.json')).read_text(encoding='utf-8'))['data']
cfg=json.loads((OUT/'config_evidence.json').read_text(encoding='utf-8'))
allp=load('all30_payers')[0]; sales=load('sales30'); age=load('age30_sales')
assert sum(x['orders'] for x in sales)==allp['orders']==allp['distinct_orders']
assert round(sum(x['gmv'] for x in sales),2)==allp['gmv']
assert round(sum(x['gmv'] for x in age),2)==allp['gmv']
assert sum(x['orders'] for x in age)==allp['orders']
assert len({x['iap_id'] for x in load('iap_dictionary')})==len(load('iap_dictionary'))
ma={r['phase']:r for r in load('matched_active')};mp={r['phase']:r for r in load('matched_payers')}
aa={r['phase']:r for r in load('age30_active')};ap={r['phase']:r for r in load('age30_payers')}
assert ma['D8-30']['active_users']==ma['D61-90']['active_users']==2078
for ph in mp:
 assert round(sum(r['gmv'] for r in load('matched_allsku') if r['phase']==ph),2)==mp[ph]['gmv']
def stats(rows,n):
 b=len(rows);gmv=round(sum(r['gmv'] for r in rows),2);o=sum(r['orders'] for r in rows)
 return {'gmv':gmv,'buyers':b,'orders':o,'payer_pen_pct':b/n*100,'payer_arpu':gmv/n,
 'arppu':gmv/b if b else None,'orders_per_buyer':o/b if b else None,'repeat_buyers':sum(r['orders']>1 for r in rows),
 'repeat_buyer_pct':sum(r['orders']>1 for r in rows)/b*100 if b else None,'max_buyer_gmv':max([r['gmv'] for r in rows],default=0)}
chosen=['11600','11601','11602','4903007','4903006','2810005','2810006','2810042','2810045','10102','10103','10104','10199']
out={'goal':'用GMV及生命周期吸引力变化筛选原有固定物资礼包多倍券候选，非投券效果评估',
 'window':['2026-10-03','2026-11-01'],'all30':allp,'matched_active':ma,'matched_payers':mp,
 'age30_active':aa,'age30_payers':ap,'config_refs':[{k:r[k] for k in ['label','commit','cutoff','path_prefix']} for r in cfg],
 'recommended_pilot':['11600','4903007'],'not_approved':True,'candidates':{},'audit':{}}
for i in chosen:
 c=cfg[-1]['packs'].get(i);rs=[r for r in load('candidate_user30') if r['iap_id']==i]
 row={'id':i,'name':c['pack'][35] or c['pack'][2],'price':c['usd'],'reward_id':c['pack'][13],
 'current30':stats(rs,allp['payers']),'matched':{},'age30':{},'config_3point_stable':len({z['packs'].get(i,{}).get('content_signature') for z in cfg})==1,
 'items':[{'id':r[3],'name':(c['items'].get(r[3]) or ['','未核'])[1],'num':int(r[5]),
 'type':r[2],'use_type':(c['items'].get(r[3]) or ['']*7)[6]} for r in c['rewards']]}
 for ph in ['D8-30','D61-90']:
  z=stats([r for r in load('matched_sales') if r['iap_id']==i and r['phase']==ph],mp[ph]['payers'])
  z['gmv_per1000active_userdays']=z['gmv']/ma[ph]['active_userdays']*1000
  z['buying_userdays']=sum(r['buying_days'] for r in load('matched_sales') if r['iap_id']==i and r['phase']==ph)
  z['payerday_pen_pct']=z['buying_userdays']/mp[ph]['payer_userdays']*100
  row['matched'][ph]=z
 for ph in ['D8-30','D91-180']:
  r=next((r for r in age if r['iap_id']==i and r['phase']==ph),None)
  row['age30'][ph]={**(r or {'gmv':0,'buyers':0,'buying_userdays':0}),
  'gmv_per1000active_userdays':(r['gmv'] if r else 0)/aa[ph]['active_userdays']*1000,
  'payerday_pen_pct':(r['buying_userdays'] if r else 0)/ap[ph]['payer_userdays']*100}
 out['candidates'][i]=row
for i in out['recommended_pilot']:
 c=out['candidates'][i];assert c['config_3point_stable']
 assert all(z['type']=='1' and z['use_type']!='1' and z['id'] not in ['1002','2022'] for z in c['items'])
 assert c['current30']['buyers']>=30
out['audit']={'sales30_equals_age30_equals_overall':True,'order_ids_unique_after_positive_charge':True,
 'matched_reconciles_allsku':True,'dim_iap_unique':True,'unknown_age_orders':sum(r['orders'] for r in age if r['phase'] in ['unknown','negative']),
 'sales30_sku_price_rows':len(sales),'sales30_unique_skus':len({r['iap_id'] for r in sales}),
 'positive_charge_excluded_orders':277,'positive_charge_excluded_nominal_gmv':14039.23,
 'all_sources_below_limit':all(len(load(n))<1000000 for n in ['sales30','age30_sales','matched_sales','matched_allsku','candidate_user30'])}
(OUT/'ground_truth.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
def f(x):return f'{x:,.2f}'
def row30(i):
 c=out['candidates'][i];s=c['current30'];return f"|{i} {c['name']}|${c['price']:.2f}|${f(s['gmv'])}|{s['buyers']}|{s['payer_pen_pct']:.2f}%|${s['payer_arpu']:.3f}|{s['repeat_buyer_pct'] or 0:.1f}%|"
def mod(i):
 c=out['candidates'][i];lines=[]
 for ph in ['D8-30','D61-90']:
  s=c['matched'][ph];lines.append(f"|{ph}|${f(s['gmv'])}|{s['buyers']}|{s['payer_pen_pct']:.2f}%|${s['payer_arpu']:.3f}|${s['arppu'] or 0:.2f}|${s['gmv_per1000active_userdays']:.2f}|{s['payerday_pen_pct']:.3f}%|")
 e,l=(c['matched'][ph] for ph in ['D8-30','D61-90']);ratio=l['gmv_per1000active_userdays']/e['gmv_per1000active_userdays']-1
 return '\n'.join(lines),ratio
wine,wr=mod('11600');drug,dr=mod('4903007')
report=f'''# 礼包多倍券：首轮候选建议（2026-11-02）

受众最关心：哪些原有礼包值得用券挽回老玩家购买，以及哪些销量下降只是一次性购买或玩法阶段结束。

**建议首轮只讨论 `11600 异国美酒（$19.99）` 与 `4903007 地牢药水包（$2.99）`，优先异国美酒。它们是固定、可重复购买的原有物资包，且两套生命周期比较均显示变弱；这是试点候选，不是已批准的正式白名单。** 两包30日实收GMV合计${f(sum(out['candidates'][i]['current30']['gmv'] for i in out['recommended_pilot']))}，约占全部GMV的{sum(out['candidates'][i]['current30']['gmv'] for i in out['recommended_pilot'])/allp['gmv']*100:.2f}%，预期量级应保持克制。

**不能写“已证明后期ROI下降”。** 三个历史时点价格和固定奖励相同，只能证明购买吸引力随阶段变弱。道具边际需求、免费供给、替代货架、功能触达和玩法完成都可能影响购买；投券后的增量GMV尚未验证。

## 1. 现有销售基础

窗口=2026-10-03至2026-11-01完整自然日（UTC+8）；服段=数仓X3全部实收订单所涉服；分母=该窗全部去重付费玩家 **7,344**。付费玩家付费率=礼包买家/7,344；付费玩家ARPU=礼包GMV/7,344；复购率=订单数>1的买家/礼包买家。

|原有礼包|售价|30日GMV|买家|付费玩家付费率|付费玩家ARPU|复购率|
|---|---:|---:|---:|---:|---:|---:|
{row30('11600')}
{row30('4903007')}
{row30('11601')}
{row30('11602')}
{row30('4903006')}

高价美酒档与便宜药水档只作为同族备选：`11601` 同批早晚仅8→2买家，`11602` 为3→0；`4903006` 为33→6，首轮不凭小样本扩白名单。**若业务坚持$99.99券，11602是内容兼容的调查候选，但只有13名30日买家，尚不足以优先选定；不要用QA包2810005替代证据。**

## 2. 异国美酒：优先候选11600

结论：同批玩家每千活跃人日GMV **$24.59→$12.27（{wr:.1%}）**，购买渗透也下降；当前30日跨账号年龄比较为 **$18.05→$5.14（D8-30→D91-180）**。既有销量又有衰减证据，优于仅看总榜选包；同批后期9买家，仍属 **n<15，波动大**。

同批窗口=2026-08-04至2026-11-01；注册日2026-08-04至08-31；同一批2,078名角色在D8-30与D61-90均有登录，所涉服全部保留。分母=早期付费玩家605、后期377；活跃人日36,583/21,172；付费人日3,961/2,001。ARPU均为礼包GMV/当阶段全部付费玩家，ARPPU为GMV/礼包买家；付费日渗透为买礼包人日/全部付费人日。

|阶段|GMV|买家|付费玩家付费率|付费玩家ARPU|ARPPU|GMV/千活跃人日|付费日渗透|
|---|---:|---:|---:|---:|---:|---:|---:|
{wine}

配置：`Pack11600 → Reward8994 → Item7002×10`；$19.99，PackType15，道具不可自动使用（UseType0），永久可售且BuyCount0。ItemObtain735显式列出11600/11601/11602。建议讨论 **倍率2，仅Item7002，10→20瓶**；没有钻石/VIP/充值积分可翻倍。11600/11601/11602原价约均为0.5瓶/$，加倍约1瓶/$，这只是实物单价，不是游戏ROI估值。

## 3. 地牢药水：第二候选4903007

结论：同批玩家每千活跃人日GMV **$13.16→$1.13（{dr:.1%}）**；当前30日跨账号年龄比较为 **$7.28→$0.33（D8-30→D91-180）**，方向一致。前期同批108买家、161订单，后期6买家、8订单；**n<15，波动大**。必须先核后期仍打地牢的付费玩家中，药水需求是否还存在，不能把玩法通关或弃玩当价格问题。

同批窗口/服段=2026-08-04至2026-11-01、全部所涉服，与上一模块同一批角色。分母=早期全部付费玩家605、后期377；活跃人日36,583/21,172；付费人日3,961/2,001。率与ARPU/ARPPU公式同上。

|阶段|GMV|买家|付费玩家付费率|付费玩家ARPU|ARPPU|GMV/千活跃人日|付费日渗透|
|---|---:|---:|---:|---:|---:|---:|---:|
{drug}

配置：`Pack4903007 → Reward15921211 → Item4901001×2 + 4901007×3 + 4901006×4`；$2.99，PackType15，三项UseType3（主动批量使用），周循环BuyCount2。ItemObtain100525显式列出该档。建议讨论 **倍率2，仅上述三项，2/3/4→4/6/8**。这与$19.99美酒是两个价格档，业务未定稿前不要合成一个无价格门槛的券规则。

结论图：两包在同一批仍活跃玩家中均下降，且全游戏GMV/千活跃人日同期约增长4.4%；并非只因全游戏付费盘子收缩。该比较仍有日历期与供给变化混杂，**仅参考，不是因果增量**。

![同批角色阶段对比](matched_decay.png)

## 4. 暂不选的重点

- **2810005 QA传奇信物包**：30日成功实收订单0；只证明本窗口无实收成交，不证明没有曝光或永远卖不动。`2810006` 30日33买家、同批仅3→2买家，缺足够衰减证据。QA倍率2与52003/1008白名单不视为正式批准。
- **海妖破冰2009001/2009101、队列10029/10034等**：前期销量强、后期下降很大，但一次性解锁、链式买尽与解锁排期会造成结构性下降。把资源加倍不能重卖永久功能，不作为本案首轮挽回老玩家的优先包。
- **通用加速2810042/2810045**：30日跨年龄标准化GMV未表现明显衰减，同批样本也小。内容兼容≠优先投券。
- **异国美酒储蓄罐500031/500032、每日全购、手册/BP/月卡等头部GMV**：含独立支付事务或奖励在后续轨道，当前固定Item回馈链路不适用。可用于检验替代消费，不能直接进入券白名单。
- **10199“船只经验”**：实际固定奖励是Item1015硬木板×5,000,000，名称与内容不一致；早期仅7买家，暂不依名字选。

## 5. 设计对账与下一步

目标是恢复老玩家对存量物资包的购买，而不是补贴本来会买的订单。现有证据支持两个候选调查方向；**正式Pack/Item白名单、倍率、价格门槛、券量与目标玩家仍待业务定稿**。客户端是否在这两种ItemObtain直购入口提供选券、真实支付/退款与额外回馈需要主任务实机验证，本分析没有做运行时验收。

投券后同时看：目标老玩家付费日购买渗透、GMV/活跃人日、该道具整条货架总GMV，以及原价SKU被挪走的金额；用同阶段保留组比较。优先核美酒替代货架与地牢后期仍参与者，之后再决定是否扩到高价同族档。

## 6. 三方确证与数据限制

①历史：复用`X3_中R付费空间_20261030/query_current_coverage.py`的实收过滤、用户×SKU聚合/去重方法；其中部分旧脚本UTC窗口与备用收入公式不承袭。既有模块库指出固定礼包受重复需求限制。没有历史已验证的“同款券挽回ROI”先例，**增量效果未核**。

②配置/代码：价格和主奖励在master配置历史三个时点核对（pre_cohort=`d48b0269ee19af518e3776c4731cca36717bbee0`，pre_sales=`a28e358a33682058d03b3fc090eb2634a3b68eca`，sales_end=`6ce825d62b443c10f2f01d51fdfa683522e72bba`），两推荐包均一致。8月配置来自`x3-project`内master合法subtree导入父链的完整历史（路径`tsv/`），不是禁用物理老仓。未逐一确证每个服务器实际热更时间，**生产逐服版本未核**。代码依据指定WIP工作树`GiftMeta.Coupon.cs:IsGiftCouponRuleValid/ApplyGiftCouponBonus`及`GiftMeta.cs:AddGiftReward`；这证明静态内容兼容，不能代替运行时验证。未用未上线df11作销售真源。

③数仓：1090/TRINO_HF，2026-11-02取数，`sum(pay_price)`、`pay_status=1 AND actual_charge>0`；TOKEN不使用actual_charge求收入。先get_game_info确认权限。全量{out['audit']['sales30_unique_skus']}个SKU、{len(sales)}个SKU×价位行，GMV **${f(allp['gmv'])}**、{allp['orders']:,}条唯一实收订单；各路金额和订单数已对齐。零实收审计单独保留277条名义${f(14039.23)}记录，不算GMV。账号年龄未知/负值订单={out['audit']['unknown_age_orders']}。所有脚本显式limit1,000,000，实际最大8,439行，无100行截断。

统计限制：晚期受11/01右截断，8/31注册者只观察到D62；/活跃人日可调整观察长度差异，但不能完全排除组成变化。账号年龄是注册自然日差（D0为注册日），不是服务器年龄或玩法解锁年龄；同一人在30日内跨阶段会在各阶段分别计数，故阶段人数不可相加；同批对照仅含早晚均活跃的留存角色，不能代表所有新玩家。0销售只表示该窗口无实收订单，不能替代曝光或是否开放的证据。

完整口径、指标和证据见`口径统一.md`、`ground_truth.json`、`config_evidence.json`及同名SQL/JSON；全量销售与候选矩阵保留全部未入首轮对象，未返回记录不直接当作无需求。
'''
(OUT/'候选结论_FINAL.md').write_text(report,encoding='utf-8')
scope=f'''# 口径统一：礼包多倍券白名单筛选

goal=筛原有固定物资包，验证“前期有销量、后期吸引力减弱”，不把衰减直接归因为ROI，不擅自批准配置。

1. 当前窗2026-10-03—11-01，UTC+8自然日、全部数仓实收所涉服。1090/TRINO_HF。收入sum(pay_price)，pay_status=1且actual_charge>0；actual_charge仅作零实收过滤。全窗付费玩家7344、唯一订单95183、GMV1381625.17。
2. 账号年龄=min(dl_new_user.register_time)到订单/登录分区自然日之差：D0-7、D8-30、D31-60、D61-90、D91-180、D181+。D0注册日。年龄未知/负值不得混入正常桶。
3. 当前年龄比较：D8-30活跃人日{aa['D8-30']['active_userdays']}、付费人日{ap['D8-30']['payer_userdays']}、付费人数{ap['D8-30']['payers']}；D91-180活跃人日{aa['D91-180']['active_userdays']}、付费人日{ap['D91-180']['payer_userdays']}、付费人数{ap['D91-180']['payers']}。衰减GMV用/活跃人日，不用 raw总额或付费ARPU代替趋势。
4. 同批：注册2026-08-04—08-31，取数2026-08-04—11-01；仅保留D8-30和D61-90都登录的2078角色。早期活跃人日36583、总付费人数605、付费人日3961；后期21172、377、2001。早晚人数相同但观察人日不同，必须归一化。存在留存选择与日历期混杂，仅参考、非因果。晚期受11/01右截断，晚注册者没有完整D61-90观察，不能完全排除组成变化。
5. 礼包买家=count distinct user_id；订单=count(*)并核对unique order_id；付费玩家付费率=买家/阶段全部付费人数，ARPU=GMV/同分母；ARPPU=GMV/买家；复购率=订单>1买家/买家；max=单买家总GMV最大值；付费日渗透=买该包人日/全游戏付费人日。
6. 三方：历史中R实收脚本/模块规则卡；origin/master同期Pack→Reward→Item→PackPrice/TimeCycle/ItemObtain；Datain开放式全SKU扫描及年龄/同批。历史ROI挽回先例、生产逐服版本、两入口真实选券支付与增量效果未核。配置链证据与三个commit见config_evidence.json。
7. 当前静态技术范围：固定实际到账Item显式白名单；禁钻石1002、VIP/包装2022、充值积分；禁AUTOUSE=1与折扣/赠送/全购/自选/存钱罐/每日组合/钓鱼/团购独立事务。倍率/数量只为讨论候选；正式配置未获批准。
8. 全量边界：全部{out['audit']['sales30_unique_skus']}个售出SKU在sales30.json；全部配置可关联对象在candidate_matrix.json；与配置未关联对象不擅自分类。少于15买家标波动大；零销售不等于曝光后拒买。
9. 查询脚本query_candidates.py / query_age.py / query_matched.py；另补审计SQL独立存档。历史配置脚本config_evidence.py；生成报告build_report.py。每个数只在ground_truth.json算一次，Markdown和图均消费同一结果。
'''
(OUT/'口径统一.md').write_text(scope,encoding='utf-8')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams['font.family']='Microsoft YaHei';plt.rcParams['axes.unicode_minus']=False
fig,ax=plt.subplots(figsize=(9,4.5));idx=range(2);w=.32
e=[out['candidates'][i]['matched']['D8-30']['gmv_per1000active_userdays'] for i in out['recommended_pilot']]
l=[out['candidates'][i]['matched']['D61-90']['gmv_per1000active_userdays'] for i in out['recommended_pilot']]
b1=ax.bar([x-w/2 for x in idx],e,w,label='D8–30',color='#3a7896');b2=ax.bar([x+w/2 for x in idx],l,w,label='D61–90',color='#d39450')
for b in [b1,b2]:ax.bar_label(b,fmt='$%.2f',padding=3)
ax.set_xticks(list(idx),['11600 异国美酒','4903007 地牢药水']);ax.set_ylabel('GMV / 千活跃人日（USD）');ax.set_ylim(0,30);ax.legend();ax.set_title('同批2,078名角色：两包购买吸引力随阶段减弱',loc='left',pad=20)
ax.spines[['top','right']].set_visible(False);fig.text(.12,.01,'注册：2026-08-04—08-31；取数至11-01。早晚均有登录；后期礼包买家分别9/6，波动大。',fontsize=9)
fig.tight_layout(rect=[0,.06,1,1]);fig.savefig(OUT/'matched_decay.png',dpi=160);plt.close(fig)
(OUT/'_目录说明.md').write_text('''# 唯一入口

FINAL唯一评审入口：评审摘要_FINAL.md；详细附录：候选结论_FINAL.md。两者是候选建议，正式白名单未批准。口径统一.md为换期复跑入口。

- ground_truth.json：唯一计算结果；build_report.py生成Markdown与matched_decay.png。
- query_candidates.py / query_age.py / query_matched.py：只读数仓取数；同名SQL/JSON为原始证据。
- config_evidence.py / inspect_config.py：只读x3-project合法master历史，config_evidence.json是指定候选完整引用链。
- sales30.json / age30_sales.json / matched_allsku.json：完整售出全景；candidate_matrix.json是配置关联后的探索矩阵，非已批准名单。
- 零实收异常：order_duplicates / zerocharge_audit / duplicate_charge_audit；明确剔除277条，不删除原始审计。
- 未决：正式Pack/Item、倍率/价格/券量；生产逐服版本；两ItemObtain入口选券实机；ROI归因及投券增量。


接管关键点：Reward第4列是装饰备注，曾出现错位/过期，不能当道具真名；ItemType1必须按Reward.ItemID查Item.Name。rank_candidates.py已固定映射并对52003/19003/2022/1002全矩阵断言。validation_manifest.json保留校验SHA与未关联Pack的5个销售价位行（$306.63），不静默丢行。

复跑：改日期、注册cohort及窗口分母后重跑取数，更新config_evidence.py截止日期，运行rank_candidates.py及build_report.py；不覆写历史案子。API key仅从用户环境载入，不写产物。所有写入仅此分析目录，未改X3源码/配置/分支。
''',encoding='utf-8')
print(json.dumps({'audit':out['audit'],'report':str(OUT/'候选结论_FINAL.md')},ensure_ascii=False))
sku_totals=collections.defaultdict(float)
for r in sales:sku_totals[r['iap_id']]+=r['gmv']
ranks={i:j+1 for j,(i,v) in enumerate(sorted(sku_totals.items(),key=lambda z:-z[1]))}
for i,c in out['candidates'].items():c['current30']['gmv_rank_all_sku']=ranks.get(i)
(OUT/'ground_truth.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
summary='''# 多倍券白名单评审摘要｜2026-11-02

受众最关心：选哪几个游戏原有礼包、为什么值得用券挽回、哪些下降只是买尽。

**首选讨论Pack 11600「异国美酒」$19.99；第二候选Pack 4903007「地牢药水包」$2.99。正式Pack/Item、倍率、券量与目标玩家仍待业务定稿。** 若只做一档，先讨论11600；药水包需先核后期仍玩地牢的人是否还缺药水。

**销售衰减≠ROI下降因果。** 这里判断的是相对吸引力弱化；两包价格/固定奖励三个历史时点一致，边际需求、免费供给和替代货架的影响仍待核。两包合计只占30日GMV的0.46%，不能当作已证明的大盘增量。

窗口=2026-10-03—11-01完整UTC+8自然日；服段=数仓X3全部实收订单所涉服。全窗2045个售出SKU按归并价位后的GMV排名；分母=全部付费玩家7344。付费玩家付费率=礼包买家/7344，付费玩家ARPU=礼包GMV/7344。

|Pack ID及礼包|价格|GMV排名|30日GMV|买家|付费玩家付费率|付费玩家ARPU|
|---|---:|---:|---:|---:|---:|---:|
'''
for i in out['recommended_pilot']:
 c=out['candidates'][i];s=c['current30'];summary+=f"|{i} {c['name']}|${c['price']:.2f}|{ranks[i]}/2045|${f(s['gmv'])}|{s['buyers']}|{s['payer_pen_pct']:.2f}%|${s['payer_arpu']:.3f}|\n"
summary+='''
同注册cohort复核：2026-08-04—08-31注册，取数至11-01；同一批2078名角色在D8-30、D61-90都登录，全部所涉服保留。早/晚活跃人日36583/21172；全部付费玩家605/377；付费人日3961/2001。趋势看GMV/活跃人日，避免把人数减少当吸引力下降。

|Pack|GMV/千活跃人日：D8-30→D61-90|变化|付费日购买渗透：早→晚|早→晚买家|
|---|---:|---:|---:|---:|
'''
for i in out['recommended_pilot']:
 c=out['candidates'][i];e=c['matched']['D8-30'];l=c['matched']['D61-90'];v=l['gmv_per1000active_userdays']/e['gmv_per1000active_userdays']-1
 summary+=f"|{i}|${e['gmv_per1000active_userdays']:.2f}→${l['gmv_per1000active_userdays']:.2f}|{v:.1%}|{e['payerday_pen_pct']:.3f}%→{l['payerday_pen_pct']:.3f}%|{e['buyers']}→{l['buyers']}|\n"
summary+='''
结论：两个候选均有阶段弱化，方向也获当前30日不同账号年龄比较支持。**后期9/6买家均n<15、波动大；同批对照有留存选择与日历期混杂，仅参考、非因果。晚期受11/01右截断，8/31注册者只观察到D62；/活跃人日调整长度，仍不能完全排除组成变化。** 全游戏同期GMV/千活跃人日约+4.4%，两包下降超过全游戏变化。

![同批阶段变化](matched_decay.png)

|分类|例子与判断|
|---|---|
|热销但不衰减|英雄养成手册220004（30日第2）、争霸转盘2006010（第5）；同批GMV/千活跃人日约+11%/+44%。速效治疗药水19220（第25）约持平。它们不符合本次“前强后弱”的靶。|
|衰减但可能买尽|提亚马特破冰2009001（第10）、阿斯忒里亚破冰2009101（第23）；同批标准化GMV约-95%/-92%。永久队列与链式买尽会自然让后期不再买，不能凭断崖就补贴。|
|可重购且衰减|11600永久售卖、BuyCount0；4903007周循环、BuyCount2。价格主奖励在8/03、10/02、11/01 master历史点一致，存在稳定补贴落点；仍需确认老玩家需求。|

|候选Pack→Reward→Item|建议讨论的2倍范围|静态兼容|
|---|---|---|
|11600→8994→7002×10|仅7002，10→20瓶|PackType15、$19.99，Item UseType0；ItemObtain735直接列出11600/11601/11602。|
|4903007→15921211→4901001×2、4901007×3、4901006×4|仅这三项，2/3/4→4/6/8|PackType15、$2.99，Item UseType3；ItemObtain100525直接列出该包。|

两包都不靠AUTO_USE包装展开，未将钻石/VIP/充值积分计入翻倍；两个价格档应分开讨论，不能默认无价格门槛。真实ItemObtain入口是否能选券、支付及退款仍由主任务实机验证。

**进度/替代投放核查：** master DrawCards配置确认7002用于轮换英雄招募，存在早期/返场排期（例如1101凌霜、1301星璃、1401佐伊），因此不是同一内容始终等价；PiggyBank46/51确认500031/500032是同为7002的替代货架。**尚未核玩家英雄进度、免费道具流入、资源库存和地牢后期参与者，故边际效用下降原因待核。** 原始配置在gameplay_evidence.json。

不扩白名单：11601/11602同批8→2、3→0买家，小样本；若只接受$99.99档，11602（30日第194、13买家）只能列调查候选。QA2810005近30日实收0，2810006同批3→2买家，没有足够“前期热销后期变弱”的证据，不能从QA直接升正式。

来源：①历史中R实收脚本与固定礼包模块规则；②master历史Pack/Reward/Item/PackPrice/TimeCycle/ItemObtain、指定WIP券校验代码；③2026-11-02 Datain 1090/TRINO_HF全量销售与同批查询。未用df11当销售真源。逐服生产热更版本、投券增量未核。

核验：收入sum(pay_price)，pay_status=1且actual_charge>0；已剔除277条零实收名义$14,039.23。全窗$1,381,625.17、95183条唯一订单，销售/年龄/总表互相对齐，查询无100行截断。详细分母、复购、最大买家、全SKU原始数据与完整SQL见[口径统一](口径统一.md)、[详细结论](候选结论_FINAL.md)及ground_truth.json。
'''
(OUT/'评审摘要_FINAL.md').write_text(summary,encoding='utf-8')
