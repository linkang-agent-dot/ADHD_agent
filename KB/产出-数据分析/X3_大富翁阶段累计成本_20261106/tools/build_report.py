"""只读已冻结SQL结果与钓鱼预算，生成唯一ground-truth与单文件对比页。"""
from pathlib import Path
import json,csv,html,datetime
R=Path(__file__).resolve().parents[1]
F=Path(r'C:\ADHD_agent\KB\产出-数值设计\X3_11月黑五节日\钓鱼优化_数值_20261105\单渔场图鉴阶段投放_20261106')
def read(p):return json.loads(p.read_text('utf-8'))
def save(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
def money(v):return f'${v:,.2f}'
def pct(v):return f'{v:.1%}'
c=read(R/'sources/cohort.json');f=read(F/'预期成本数据.json');mapping=read(F/'阶段迁移数据.json')
online=read(R/'evidence/stage_cost.json')['data'];tot=read(R/'evidence/cohort_totals.json')['data'][0]
skus=read(R/'sources/paid_sku.json');quality=read(R/'evidence/order_quality.json')['data'][0]
assert len(online)==len(f['stages'])==len(mapping['proposed_stages'])==12
assert quality['events']==quality['orders']==9866 and quality['blank_orders']==0
assert abs(sum(float(x['usd']) for x in skus)-tot['line_revenue'])<1e-6
assert not c['overlap'] and len(c['servers'])==82
src=read(R/'evidence/dice_sources.json')['data'];paid={x['iap_id'] for x in read(R/'evidence/orders_inventory.json')['data'] if float(x['usd'])>0}
assert not ({x['reason_sub_id'] for x in src if x['reason_id']=='buy_gift'}&paid-{x['iap_id'] for x in skus})
rows=[]
for o,fish,m in zip(online,f['stages'],mapping['proposed_stages']):
    assert o['threshold']==m['source_need'] and fish['unique_fish']==m['target_unique_fish']
    assert 0<=o['line_buyers']<=o['period_payers_reached']<=o['reached_users']
    assert abs(o['mean_usd']*o['reached_users']-o['revenue_before_reach'])<1e-6
    row={**o,'unique_fish':fish['unique_fish'],'fish_budget':fish['cash_budget_usd'],
         'cumulative_tokens':m['cumulative'].get('52003',0),'cumulative_atlas_cards':m['cumulative'].get('NEW_FISH_CARD',0),
         'zero_spend_fraction':1-o['line_buyers']/o['reached_users'],
         'paying_player_payrate':o['line_buyers']/o['period_payers_reached'],
         'arpu_period_payers_reached':o['revenue_before_reach']/o['period_payers_reached'],
         'arppu':o['revenue_before_reach']/o['line_buyers'],
         'repeat_rate':o['repeat_buyers']/o['line_buyers'],
         'small_sample':o['reached_users']<15}
    rows.append(row)
truth={'built_at':datetime.datetime.now().isoformat(),'online_window':c,'totals':tot,'stages':rows,
       'skus':skus,'order_quality':quality,'online_ref':(R/'sources/master_ref.txt').read_text('utf-8').strip(),
       'fish_ref':f['ref'],'fish_players':f['players'],'fish_assumptions':f['assumptions'],
       'method':{'online':'首次累计消耗1057+1058跨门槛时，窗口内32项直接供给SKU成功订单sum(pay_price)，零付费者保留。混合礼包整单计，不把其他内容价值扣掉。',
                 'fishing':'7日期末免费任务做满、32鱼、100%成功、无竿，逐轨迹整包事后最低预算E[min]，并非实测消费或预知未来的可执行保证价。',
                 'quantiles':'线上Trino approx_percentile；钓鱼沿用冻结模拟分位数，均为近似描述。',
                 'excluded':'跨期节日预购19400不向本期罗盘分摊；19401领取的30罗盘、前期库存与前期BP补领可被使用。相应历史购买成本未回溯。'}}
assert [x['cumulative_atlas_cards'] for x in rows if x['threshold'] in (350,700,1000,1500)]==[2,4,6,8]
save(R/'ground-truth.json',truth)
# HTML只消费落盘truth；下列格式化不会重新计算业务数值。
d=read(R/'ground-truth.json');rows=d['stages'];cards=[x for x in rows if x['threshold'] in (350,700,1000,1500)]
cardrows='\n'.join(f"<tr data-cards='{x['cumulative_atlas_cards']}'><td>{x['cumulative_atlas_cards']} 张</td><td>{x['threshold']} 次 / {x['unique_fish']} 种</td><td>{money(x['p50_usd'])}</td><td>{money(x['fish_budget']['p50'])}</td><td>{x['reached_users']:,}{' · 波动大' if x['small_sample'] else ''}</td></tr>" for x in cards)
mainrows='\n'.join(f"<tr data-stage='{x['threshold']}' class='{'small' if x['small_sample'] else ''}'><td>{x['cumulative_tokens']} 信物 / {x['cumulative_atlas_cards']} 卡</td><td>{x['threshold']}</td><td>{x['reached_users']:,}{' ⚠' if x['small_sample'] else ''}</td><td>{money(x['mean_usd'])}</td><td>{money(x['p50_usd'])}</td><td>{money(x['p90_usd'])}</td><td>{x['unique_fish']}</td><td>{money(x['fish_budget']['mean'])}</td><td>{money(x['fish_budget']['p50'])}</td><td>{money(x['fish_budget']['p90'])}</td></tr>" for x in rows)
auditrows='\n'.join(f"<tr><td>{x['threshold']}</td><td>{x['period_payers_reached']}</td><td>{x['line_buyers']}</td><td>{pct(x['zero_spend_fraction'])}</td><td>{money(x['revenue_before_reach'])}</td><td>{pct(x['paying_player_payrate'])}</td><td>{money(x['arpu_period_payers_reached'])}</td><td>{money(x['arppu'])}</td><td>{pct(x['repeat_rate'])}</td><td>{money(x['max_usd'])}</td><td>{money(x['end_line_mean_usd'])}</td><td>{money(x['all_game_mean_usd'])}</td></tr>" for x in rows)
skulist='\n'.join(f"<tr><td>{x['iap_id']}</td><td>{html.escape(x['name'])}</td><td>{x['kind']}</td><td>{x['event_count']}</td></tr>" for x in d['skus'])
points=[]
for i,x in enumerate(rows):
    px=62+i*76
    for key,color in [('online','#f8ae51'),('fish','#64c9ff')]:
        v=x['p50_usd'] if key=='online' else x['fish_budget']['p50'];py=285-v/600*240
        points.append((key,px,py))
graph='<svg viewBox="0 0 980 350" role="img" aria-label="12档阶段累计美元中位数对比，橙线大富翁线上实付，蓝线钓鱼方案预算">'
for v in [0,100,200,300,400,500,600]:
    y=285-v/600*240;graph+=f'<path d="M62 {y}H900" stroke="#34465d"/><text x="10" y="{y+5}">${v}</text>'
for key,color in [('online','#f8ae51'),('fish','#64c9ff')]:
    vals=[p for p in points if p[0]==key]
    graph+=f'<polyline points="'+ ' '.join(f'{x},{y}' for _,x,y in vals)+f'" fill="none" stroke="{color}" stroke-width="3"/>'
    for i,(_,x,y) in enumerate(vals):
        row=rows[i];v=row['p50_usd'] if key=='online' else row['fish_budget']['p50']
        graph+=f'<circle cx="{x}" cy="{y}" r="4" fill="{color}"><title>{row["threshold"]}次 / {row["unique_fish"]}种：{money(v)}</title></circle>'
for i,row in enumerate(rows):graph+=f'<text x="{62+i*76}" y="312" text-anchor="middle">{row["threshold"]}</text><text x="{62+i*76}" y="335" text-anchor="middle" fill="#64c9ff">{row["unique_fish"]}种</text>'
graph+='</svg>'
scope='2026-10-24 08:00—2026-10-29 07:59:59（北京时间），82服，万圣大富翁P2哈妮102812；排除常驻及其他期，活动窗无重叠。'
source='来源：①深海世界杯_框架回归/_monopoly_deep.py（普通+精准累计；本案不沿用其旧收入算法） ②ActvVoyage2812/OtherReward110、黑五2815/113及服务端ActivityMeta.Voyage.cs:625，master@'+d['online_ref'][:12]+' ③sql/stage_cost.sql、cohort_totals.sql及evidence同名JSON（2026-11-06取数）。'
page=f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>钓鱼与大富翁｜阶段累计美元成本</title><style>
:root{{color-scheme:dark}}*{{box-sizing:border-box}}body{{margin:0;background:#0c1522;color:#e5edf7;font:15px/1.75 system-ui,"Microsoft YaHei",sans-serif}}main{{max-width:1280px;margin:auto;padding:36px 22px 80px}}h1{{font-size:30px;line-height:1.35}}h2{{font-size:22px;margin:36px 0 12px}}h3{{font-size:18px}}p{{margin:12px 0}}.muted,.scope,.source{{color:#a8bad0;font-size:13px}}.bigcon,.vc,.note{{padding:18px 20px;border-radius:12px;background:#172b40;border-left:4px solid #64c9ff}}.warning{{background:#38291a;border-color:#f8ae51}}a{{color:#64c9ff}}.kpis{{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:20px 0}}.kpi{{background:#172638;padding:18px;border-radius:12px}}.kpi strong{{display:block;font-size:27px}}.table-wrap{{overflow:auto;border:1px solid #34465d;border-radius:12px}}table{{border-collapse:collapse;width:100%;white-space:nowrap;font-variant-numeric:tabular-nums;font-size:14px}}th,td{{padding:11px 13px;border-bottom:1px solid #2b3b50;text-align:right}}th:first-child,td:first-child{{text-align:left}}th{{background:#1c3046;color:#bcd3ed}}tr.small{{background:#392b1e}}svg{{width:100%;height:auto;background:#142235;border-radius:12px}}svg text{{fill:#a8bad0;font:13px sans-serif}}details{{margin:18px 0}}summary{{cursor:pointer;color:#64c9ff;font-weight:600}}code{{font-size:12px;overflow-wrap:anywhere}}.source{{overflow-wrap:anywhere}}@media(max-width:650px){{main{{padding:24px 14px}}h1{{font-size:25px}}.kpis{{grid-template-columns:repeat(2,1fr)}}}}
</style></head><body><main><p class="muted">X3 · 2026-11-06 · 数值方案对照线上历史 · 美元口径</p><h1>阶段奖搬过来后，钓鱼预算比大富翁线上到档实付低多少？</h1>
<p class="bigcon">同样推进到阶段累计8张纪念卡：钓鱼方案预算中位数 <b>$159.91</b>，万圣大富翁线上本期到档实付中位数约 <b>$506.85</b>（仅6人，波动大）。这版钓鱼阶段预算更低；<a href="#stages">看完整12档</a>。</p>
<div class="kpis"><div class="kpi"><span>线上实际掷骰玩家</span><strong>{d['totals']['dice_users']:,}</strong><small>82服 · 完整5天</small></div><div class="kpi"><span>阶段2张卡｜大富翁P50</span><strong>$39.96</strong><small>350次 · 221名到达者</small></div><div class="kpi"><span>阶段2张卡｜钓鱼预算P50</span><strong>$9.99</strong><small>16鱼种 · 5000条模拟轨迹</small></div><div class="kpi"><span>末档线上人数</span><strong>3 人</strong><small>1800次 · 不据此单独定价</small></div></div>
<p class="note warning">并排的是两种成本：大富翁为<b>玩家本期首次到档前的实际现金支出</b>；钓鱼为<b>按既定供给、整包买法算出的事后预算前沿</b>。线上有前期库存与预购补给，历史购买成本未分摊；钓鱼用7日期末供给，大富翁为5天。不能把差额直接当作该涨价的幅度。</p>
<h2 id="cards">先看纪念卡四个节点</h2><p class="scope">线上：{scope} 钓鱼：单渔场32种、7日期末免费任务做满、100%成功、不买竿；5000条轨迹。</p>
<div class="table-wrap"><table id="card-table"><thead><tr><th>阶段累计纪念卡</th><th>大富翁掷骰 / 钓鱼种类</th><th>大富翁实付P50</th><th>钓鱼预算P50</th><th>线上到档人数</th></tr></thead><tbody>{cardrows}</tbody></table></div>
<p class="muted">只对齐阶段奖励中的卡，不含成就礼包、兑换商店另得的卡；此表不是“账号总共拥有这些卡的最低价”。P50为中位数，线上分位数由approx_percentile近似；N&lt;15标波动大。</p>
<h2 id="curve">累计美元中位数曲线</h2><p class="vc">阶段2张卡的对应点为 <b>$39.96 / $9.99</b>；阶段6张为 <b>$216.91 / $74.92</b>。到更深档，线上实付和钓鱼预算的差距仍然明显。橙色=大富翁实付，蓝色=钓鱼预算；线上最后两点只有6人、3人。</p>
<p class="scope">{scope} 蓝线是同序12档钓鱼预算；横轴上行=掷骰次数，下行=鱼种数。鼠标停在点上可看美元值。</p>{graph}
<h2 id="stages">完整12档｜到达当时的累计成本</h2><p class="scope">线上：{scope} 钓鱼：7日期末供给、32鱼种、5000条轨迹。每档是各自到档人群，分母随阶段变化；线上零实付者保留。</p>
<div class="table-wrap"><table id="stage-table"><thead><tr><th>阶段累计奖励</th><th>大富翁次数</th><th>到档N</th><th>线上均值</th><th>线上P50</th><th>线上P90</th><th>钓鱼种类</th><th>预算均值</th><th>预算P50</th><th>预算P90</th></tr></thead><tbody>{mainrows}</tbody></table></div>
<p class="muted">阶段奖共40传奇万能信物+8张纪念卡；1000次同一门槛的两行奖励已合并。1500/1800次样本只有6/3人。各档人群不同，均值和分位数不要求随门槛严格递增。金额为支付整单，不减包中其他物品估值。</p>
<h2 id="design">设计对账与当前判断</h2><p>万圣组110与黑五组113的门槛、信物数量和纪念卡张数一致，仅角色卡ID不同。钓鱼迁入的是这一整条阶段奖，当前建议映射2/4/6/8/12/16/20/22/24/28/30/32种，仍未改配置。</p>
<p>“奖励一样”还没有形成“推进成本一样”：阶段2张卡，钓鱼预算P50为$9.99，对应线上为约$39.96；阶段6张卡为$74.92，对应约$216.91。下一步定阈值时，应把这两个有221人、18人样本的节点作为检查点；8张卡只有6人，先用来提示深度差异。</p>
<p>钓鱼最后30种与32种预算相同，是整包余量加辅助补缺造成的；不代表收齐额外两种鱼不消耗鱼饵。当前成本按保留默认32鱼渔场假设，用户若改为合并64种需重算。</p>
<details><summary>附录A · 分母、付费结构及期末支出的区别</summary><p class="scope">{scope}</p>
<p>本表每行分母：N付费=本期全游戏有成功付费且到达该门槛的玩家；买家=到档前买过32项供给SKU的玩家。付费玩家付费率=买家/N付费；ARPU=到档前该线实付合计/N付费；ARPPU=合计/买家。零实付占比则以全部到档人数为分母。主表均值=合计/全部到档人数，勿与ARPU混用。复购率=到档前该线订单&gt;1的买家/买家。</p>
<div class="table-wrap"><table id="audit-table"><thead><tr><th>门槛</th><th>N付费</th><th>到档前买家</th><th>零实付占比</th><th>到档前实付合计</th><th>付费玩家付费率</th><th>ARPU</th><th>ARPPU</th><th>复购率</th><th>最大实付</th><th>期末该线均值</th><th>到档前全游戏均值</th></tr></thead><tbody>{auditrows}</tbody></table></div>
<p>到350次时，该批人的到档前该线均值$44.15；期末该线均值$84.00；到档前全游戏均值$194.05。这三者不能互替。分阶段实付合计对应不同重叠人群，不能跨行求和当收入。</p></details>
<details><summary>附录B · 32项实际售卖的供给SKU与未计入项</summary><p class="scope">{scope} 开放式扫描本窗全部920种成功订单IAP，再与Pack、Reward和BP轨道交叉；买入罗盘流水所有有付费订单的SKU均已覆盖。</p>
<div class="table-wrap"><table><thead><tr><th>SKU</th><th>配置名称</th><th>类型</th><th>成功订单数</th></tr></thead><tbody>{skulist}</tbody></table></div>
<p>包含本期成就6档、BP两档、共享存钱罐3档、罗盘链条、单买、实际在售每日及限抢混合包；混合包整单归入供给支出，因此并非把每美元都分摊给罗盘的纯道具成本。配置名称带“占位”的800040等在线上有真实成功订单，已计入。</p>
<p><b>未计入/未分摊：</b>其他游戏内消费；前期活动BP及买入库存的历史成本；跨周主城预购19400（本窗7单、合计$699.93，含多周和主城内容，未整单压给本期罗盘）。其后继19401本窗36人领到30罗盘/人，共1080个；这批供给已体现在玩家能达到的进度中，相应历史付款未补入。免费礼包、关卡回流、任务、未领取补发等影响进度，但不虚构现金支出。未做日级完整库存追溯。</p></details>
<details><summary>附录C · 算法、证据与复跑入口</summary><p class="scope">{scope}</p>
<p>先用活动初始化日志识别配置102812的82个服窗，确认同窗没有其他ActvType28；初始化不算参与。真正参与=本窗发生activity_voyage消耗1057/1058，合计7708人、653001次消耗。黑五102815尚无线上实例，不标成黑五实测。</p>
<p>服务端totalCount+=req.num，普通/精准每消耗1个都使阶段计数+1。同一玩家+服+时刻先合并骰子与订单，订单按order_id去重，再各自做累计；首次累计骰子≥门槛的时刻读取此前累计实付。不存在原始订单×资产明细的多对多关联。全窗9866个成功订单对应9866个唯一order_id，无空号。</p>
<p>收入统一pay_status=1时sum(pay_price)，不用actual_charge或当地币种面额。显式TRINO_HF与limit20000；各查询返回行数均小于上限，实例705行以内、IAP920行、阶段12行。</p>
<p>钓鱼沿用已复核模型：免费鱼饵人均64（含7日登录及免费BP）+首见返饵最多196；付费BP、罐、6档成就与固定补给按整包现金计，辅助亦耗1饵、给经验。每次跨档之前先付出的饵不能用该次新解锁礼包垫付。预算为逐条已实现轨迹选最低方案的E[min]；不含鱼竿价，不扣返还估值，不承诺玩家实际平均支出等于它。</p>
<p class="source">{html.escape(source)}</p><p class="source">钓鱼来源：{html.escape(str(F))} / 预期成本数据.json；冻结配置 {d['fish_ref']}。大富翁代码与配置冻结 {d['online_ref']}。源文件、SQL和原始回包随报告归档。</p>
<p>复跑顺序：<code>tools/fetch.py</code>获取evidence → <code>tools/prepare_stage.py</code>固定本期SKU/服窗并产SQL → <code>fetch.py stage_cost</code>与<code>fetch.py cohort_totals</code> → <code>tools/build_report.py</code> → 渲染验收。换期须同时改cfg、窗、白名单、BP/成就及预购归属，不只改日期。</p></details>
<p class="muted">状态：线上取数与对比完成；钓鱼门槛仍为数值草案。本轮未修改游戏配置、提交代码或部署活动。</p>
</main></body></html>'''
if (F/'图鉴阶段_当前调整.json').exists():
    latest=(F/'FINAL_图鉴10档_奖励投放总览.html').as_uri()
    banner=f'<aside id="current-revision" class="note warning"><b>本页为12档历史对比。</b>用户已移出30种、32种两档；当前图鉴10档，在28种收口，累计6卡＋30信物，另2卡＋10信物待重新分配。<a href="{latest}">查看当前10档与奖励投放总览</a>。下方旧8卡预算不代表调整后的完整持卡成本。</aside>'
    page=page.replace('<main>','<main>'+banner,1)
(R/'FINAL_钓鱼与大富翁_阶段累计美元成本.html').write_text(page,encoding='utf-8')
scope_md=f'''# 大富翁线上阶段累计成本｜口径统一

用户关心：同一套阶段奖，钓鱼预计要花多少美元，大富翁线上实际花多少。

## 固定观察范围
- {scope}
- 实例白名单sources/cohort.json，活动初始化只用于锁窗、不当参与。相同82服窗内其余ActvType28实例重叠=0。线上黑五未开，用已结束万圣P2，13奖励行/12门槛与黑五组113形同，卡角色不同。
- 实际参与7708人、消耗653001次。全窗全游戏付费1769人；各阶段分母见ground-truth.json字段period_payers_reached和报告附录A，不是统一1769。

## 成本定义
- 线上主列=本期到档前32项直接供给SKU成功订单sum(pay_price)，零实付保留，混合礼包整单计。非全游戏付费、非期末该线付费、非从零购买全部所需道具成本。
- 32项家族见sources/paid_sku.json，BP本期130103/130104、成就2801107—2801112，其他逐项固定；不按ID前缀圈族。扫描本窗920种订单IAP，资产购入罗盘实际有付费订单的SKU无漏项。
- 全窗9866事件=9866唯一订单，无空ID；先按order_id去重、再同玩家服时刻合并现金和消耗，累计1057/1058首次跨门槛读取现金累计。来源当前master代码totalCount+=req.num，明细sources/progress_code.txt。
- 前期库存、前期BP补领、跨期预购19400历史付款未回溯。19400本窗7单$699.93不按整包归本期；其后继19401在窗内36人领1080个罗盘。相应已付补给不能称完全免费，故报“本期实付”而非“全生命周期成本”。
- 线上P50/P90采用Trino approx_percentile近似；均值精确按回包合计/N。N<15标波动大：1500次6人、1800次3人。
- 钓鱼：保留默认32鱼单渔场假设；7日期末免费任务做满，逐条100%成功、不买竿、整包加辅助补缺、逐轨迹事后预算前沿E[min]，5000条模拟。不是线上实付或保证价。5天vs7天、存量差异，不能据差额作因果调价。
- 只对齐阶段累计卡；成就/兑换卡不在“2/4/6/8张阶段卡”张数内。礼包其他奖励不折价抵现。

## 条件人群指标
- 主表均值=到档前该线实付合计/全部到档人；零实付占比=1-买家/全部到档人。
- N付费=到档人群中本窗全游戏有成功订单者；付费玩家付费率=到档前该线买家/N付费；ARPU=该线到档前实付合计/N付费；ARPPU=合计/到档前该线买家。复购率=到档前该线订单>1买家/买家。
- 各阶段为不同条件人群且有重叠，阶段合计不能相加当收入。

## 来源
①既有深海_monopoly_deep.py方法，只参考普通+精准累计，不沿用actual_charge旧算法。
②master@{d['online_ref']}：ActvVoyage2812、OtherReward110/113，ActivityMeta.Voyage.cs:625。
③2026-11-06从X3 1090/TRINO_HF授权v1090视图取数，sql/与evidence/逐项对应，limit20000无命中上限。钓鱼冻结{d['fish_ref']}，路径{F}。
'''
(R/'口径统一.md').write_text(scope_md,encoding='utf-8')
md=['# 钓鱼与大富翁｜阶段累计美元成本','',scope,'','线上=本期到档前实付；钓鱼=7日期末整包事后预算前沿。两者口径有库存/周期/行为差异，仅对照深度。','','|阶段累计卡|大富翁次数|钓鱼种类|线上均值|线上P50|线上N|钓鱼预算均值|钓鱼预算P50|','|---|---:|---:|---:|---:|---:|---:|---:|']
for x in cards:md.append(f"|{x['cumulative_atlas_cards']}|{x['threshold']}|{x['unique_fish']}|{money(x['mean_usd'])}|{money(x['p50_usd'])}|{x['reached_users']}|{money(x['fish_budget']['mean'])}|{money(x['fish_budget']['p50'])}|")
md+=['','1500次仅6人、1800次仅3人，波动大。阶段卡不等于包括成就/兑换的总持卡数。','', '本轮仅取数与报告，未修改游戏配置。完整12档与算法见FINAL HTML、ground-truth.json、口径统一.md。']
(R/'对比结论.md').write_text('\n'.join(md),encoding='utf-8')
(R/'README.md').write_text('''# 大富翁阶段成本线上对照｜唯一入口

- FINAL：FINAL_钓鱼与大富翁_阶段累计美元成本.html（完整12档、四个阶段卡节点、算法与边界）
- 对比结论.md：可直接接管的四节点数字；ground-truth.json是唯一数值输入。
- 口径统一.md：窗口、分母、SKU、未分摊与模拟条件。SQL与原始回包在sql/、evidence/；冻结配置与代码在sources/。
- 决策：使用已结束万圣P2的82个无重叠服窗；不称黑五实测；成本是本期首次到档前实付，零付费保留；不把全游戏或期末消费混入。
- 未决：阶段阈值未据此调整；跨期库存与主城预购历史成本未分摊；1500/1800档线上样本仅6/3人。
- 换期复用：改活动cfg、日期、唯一实例/服白名单、BP与成就SKU、跨期预购定义，先重跑开放订单扫描与资产渠道交叉，再生成阶段SQL。禁止仅换日期沿用家族。
- 当前原始回包为此次事实证据；不要以新的取数覆盖来无说明改写历史结论。重新取数另存日期版本。
''',encoding='utf-8')
print('report',R/'FINAL_钓鱼与大富翁_阶段累计美元成本.html')
print('rows',len(rows),'source_rows',len(d['skus']),'stage card counts',[x['cumulative_atlas_cards'] for x in cards])
