import sys,json,collections,statistics,subprocess,csv,io
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
P=Path(__file__).resolve().parent
g=json.loads((P/'ground_truth.json').read_text(encoding='utf-8')); users=g['completed']
snapshot={}
for name in ['Pack__Pack','Reward__Reward']:
    t=subprocess.check_output(['git','-C',r'C:\x3-project','show','origin/master:gdconfig/tsv/'+name+'.tsv'],encoding='utf-8')
    a=list(csv.reader(io.StringIO(t),delimiter='\t'));i=next(i for i,r in enumerate(a) if r and r[0].lower()=='id')
    rs=[dict(zip(a[i],r)) for r in a[i+1:] if r and r[0].isdigit()]
    snapshot[name]=[r for r in rs if (r.get('ID')=='2081007' if name=='Pack__Pack' else r.get('RewardID')=='826181')]
(P/'skin_pack_source.json').write_text(json.dumps(snapshot,ensure_ascii=False,indent=2),encoding='utf-8')
tot={s:dict(total=sum(u['by_star'][str(s)]['total'] for u in users),new=sum(u['by_star'][str(s)]['new'] for u in users),repeat=sum(u['by_star'][str(s)]['repeat'] for u in users)) for s in [3,4,5,6]}
sixselect=sum(x['n'] for u in users for x in u['first_reason_star'] if x['star']==6 and x['reason']=='card_gallary_limit_time_use')
firstday=[u for u in users if u['first'].startswith('2026-11-16')]
summary=dict(completed=len(users),participants=g['participants'],completion_rate=len(users)/g['participants'],boxes=sum(u['boxes'] for u in users),random_cards=sum(u['random_cards'] for u in users),random_repeats=sum(u['random_repeats'] for u in users),median_boxes=statistics.median(u['boxes'] for u in users),self_users=sum(bool(u['other_first'].get('card_gallary_limit_time_use')) for u in users),no_red_users=[u['user'] for u in users if u['counts']['230017']==0],skin_users=[u['user'] for u in users if u['skin_bought']],six_from_select=sixselect,totals_by_star=tot,first_card_today=len(firstday),fast_minutes=[min(u['minutes'] for u in firstday),max(u['minutes'] for u in firstday)])
(P/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
lines=['# 黑五卡册：当前集齐玩家与早毕业原因','',
'受众关心：目前谁集齐、用了多少箱、从哪里拿到，以及为何比原先理解的节奏快。','',
'**截至2026-11-16 11:18，北京时间，全生产服核到10人54/54：9人已领奖、1人未见领奖。共有1582人获得过至少1张黑五卡，集齐占0.63%。61人买过本册相关礼包，其中10人集齐。主要早毕业路径是高星共享洗牌、章节自选补六星，以及新加49.99皮肤礼包前置高星投放。旧v4本来就预计重付费路径D2～D3大面积毕业，不能把10人全部解读为“随机概率故障”。**','',
'## 1. 谁集齐了','',
'窗口：2026-11-13 08:00～2026-11-16 11:18；全生产服。箱数只统计每人的首次54/54之前，含完成批次；自动激活自选不等于补卡。自选/赠卡列为实际补出的不同卡。','',
'| UID/服 | 集齐时间11-16 | 蓝/紫/橙/红 | 随机箱合计 | 自选补新 | 赠卡补新 | 六星首次来源（随机/自选） |',
'|---|---|---|---:|---:|---:|---|']
for u in users:
    sixbox=sum(x['n'] for x in u['first_reason_star'] if x['star']==6 and x['reason']=='use_item_reward_box');sixsel=sum(x['n'] for x in u['first_reason_star'] if x['star']==6 and x['reason']=='card_gallary_limit_time_use')
    lines.append(f"| {u['user']} / {u['server']} | {u['completed'][11:19]} | {'/'.join(str(u['counts'][s]) for s in ['230012','230013','230016','230017'])} | {u['boxes']} | {u['other_first'].get('card_gallary_limit_time_use',0)} | {u['other_first'].get('card_gallary_donate',0)} | {sixbox}/{sixsel} |")
lines+=['',f"10人合计开{summary['boxes']}箱，中位{summary['median_boxes']:.0f}箱；随机箱产{summary['random_cards']}张，重复{summary['random_repeats']}张。8人用了自选补缺，2人完全靠随机箱集齐；全部10人没有发现普通旧包与新册卡同事件串池。",'',
'6人第一张卡也是今天才拿到，从首张到全齐2.8～70.8分钟；另外4人11-13/14已经开始积累蓝紫卡，不能都写成今天从零起步。未领奖的是1800625@2000，首54/54为09:29:58。','',
'## 2. 早毕业最直接的两条路径','',
'窗口与样本：同上10名完成者，均按各自完成时间截断；以下是完成者画像，不外推所有参与者。','',
f'**路径A：自选绕过六星的随机重复。** 4人完全没开红箱，也集齐3种六星：2684489、1029009、783200、2759617。全体30张不同六星中，{sixselect}张来自自选、{tot[6]["new"]}张来自随机箱。前4章各送1个自选，已足够直接补齐全部3种六星；这批玩家实际立即用了，不是在最后一天才用。','',
'**路径B：高星池很小，共享洗牌使短时连开较容易补齐。** 五星仅6种、六星仅3种。1800625和2234406都3红箱拿到3种六星；2178374为4次六星抽取得到3种。共享牌堆不是个人不重复保底，会受别人的开箱插入和牌堆起点影响；本例不能给出全服每人固定毕业箱数。','',
'同时，并非人人都“高星不重复”：2439630抽了5张六星，只有1张首次补新，另2种靠自选；1206917红箱产出的2张六星都是重复，因为六星已通过自选获得。不要把momo的零六星重复推广成所有人。','',
'| 星级 | 随机箱产出 | 首次补新 | 重复 | 重复率 |','|---|---:|---:|---:|---:|']
for s,r in tot.items():lines.append(f"| {s}星 | {r['total']} | {r['new']} | {r['repeat']} | {r['repeat']/r['total']:.1%} |")
lines+=['','表注：分母为这10名完成者集齐前随机箱实际产卡数；自选先给出的卡随后再从随机箱获得，按重复计算。此表有完成者筛选，不能当全服掉落或重复率。','',
'## 3. 宝箱供给为何比旧模拟更靠前','',
'窗口：每人首54/54之前。source为资产reason+reason_sub_id，流水中已经出现的来源，不靠礼包名称猜。','',
'- **5/10购买49.99黑金至尊皮肤礼包2081007**，每人额外5橙箱＋1自选。分别是2684489、1029009、1800625、1206917、2759617。礼包主商品是皮肤，卡册是附赠；旧10-28/10-30模拟都没有这一档输入。它直接给每人至少5次保底五星抽取，再加自选。','- **每日三档合计蓝31、紫12、橙3，可以一笔或连续三笔当天拿齐**，不是靠每日少量慢攒。鉴赏家2081005为2.99标价；部分皮肤买家实际逐档买0.99/2.99/4.99，不能把所有人都说成只花2.99。','- **5名完成者换满首期勋章店蓝30/紫10**：1029009、1800625、2439630、1206917、2306088。旧模型把这40箱均摊到7天，真实玩家可以当天换满，前提是勋章足够。航海兑换另有蓝8/紫3。','- **权益红箱整期3个，可以当天全买**。旧模拟在每日循环中一次只买1个，等价于人为拖成3天。普通1603店和权益1602店独立限购也已在实际流水中双买。','- 4名完成者还在集齐前拿到了黑金首得轨赠红箱；这项旧模型已考虑，不能当新发现的额外漏项。','',
'逐人获取明细及购买订单在ground_truth.json的sources/select_sources/orders；来源数量是截至毕业的获得数量，可能有未开库存，不强行按FIFO分摊某一箱来自哪里。','',
'## 4. 与“原预期”到底差在哪里','',
'同窗比较对象：当前玩家路径 vs 10-28定稿v4与10-30配置验收模型。两版模型的假设不同，必须区分。','',
'| 历史假设 | 实际情况 | 对早毕业的影响 |','|---|---|---|',
'| 同星级独立均匀随机（两版都如此） | 服务端按册×品质共享洗牌，耗尽才重洗 | 低并发连开可能更少重复；不能用IID直接代表线上连开 |',
'| 49.99皮肤礼包未纳入（两版都没有） | 5名完成者额外拿5橙＋1自选 | 高星供给前置，旧投入曲线少算一条付费路径 |',
'| 首期蓝30/紫10均摊7天（两版） | 5人已一次换满 | 前几天的可开箱数被模型低估 |',
'| 权益红箱每日循环买1个（两版） | 整期3个可同日买完 | 六星获取时间被模型人为拉长 |',
'| 10-30验收版将自选保留D21 | 玩家提前用来自选六星 | 验收版早期进度被压低；10-28 v4本就即时用自选，不能说所有模型都漏了 |','',
'**也要修正“原本应该很难毕业”的理解。** 10-28 v4的“通行证＋每日一键＋花钻”结果：D1集齐1.5%、D2为78.2%、D3为98.05%；原设计就让这条重付费路径很快毕业。当前61名卡册相关购买者有10名全齐，不可直接拿61×98.05%当预期人数：购买一档不等于连续三天走满该路径，人群和投入不一致。','',
'单纯以每人真实随机箱数套IID，10名完成者的随机不同卡期望为40.5～49.9，实际随机补新47～54；这个对照只解释同投入下的机制差异，不用于推算全服应有几人毕业。momo59箱的44.15→54仍成立，但不能单凭该个案概率给整批10人贴异常标签。','',
'## 5. 当前盘子与结论边界','',
'窗口：11-13 08:00～11-16 11:18，全生产服；付费路径会重叠，禁止相加。','',
'| 人群 | 人数 | 其中集齐 | 集齐比例 |','|---|---:|---:|---:|']
lines.append(f"| 获得至少1张新册卡 | {g['participants']} | 10 | {10/g['participants']:.2%} |")
labels={'any_cardbook_order':'买过2081001～2081007任一礼包','skin_49_99':'买49.99皮肤包','pass_19_99':'直接买19.99鉴赏证','daily_pack':'买过每日卡包'}
for k,v in g['paid_paths'].items():lines.append(f"| {labels[k]} | {v['buyers']} | {v['completed']} | {v['completed']/v['buyers']:.1%} |")
lines+=['','表注：礼包购买含真实现金渠道和TOKEN等支付渠道，按成功订单；买皮肤包不等于专门为卡册付费。此处是分组人数和完成比例，不是ARPU或收入分析。','',
'**结论：已证实的是付费毕业节奏前置，且有自选绕过六星、皮肤包加高星、实际洗牌与模型不同等具体路径。现有旧模型没有匹配当前人群路径比例与投入时点，无法据此严谨量化“全服比预期多几个人”。** 本轮不改配置。优先校正模型输入、同日限购和自选使用时机，再判断是否要压供给或改抽取，避免只改重复率却仍被自选绕过。','',
'## 证据与接管','',
'- baseline_1112.json为0人有新册卡，排除窗口前存量；11-15全齐快照0人。','- progress.json为数仓水位09:59之前1475名获卡人；全服recent_cards日志补10点后，合计1582名。使用“原进度数＋增量不同ID数≥54”的上界筛出30名候选，逐卡精查10人全齐、20人未齐；不是只查领奖名单。','- claimed.json、claim_*.jsonl为领奖旁证。9名已领奖；未领奖1800625由54张首次入账直接确证。','- cohort_assets.json有7625条；cohort_live日志逐段均小于1000，最大862；event_id＋时间＋资产＋变化方向/量/余额/原因去重。ground_truth.json与集齐玩家逐次开箱.csv为计算结果。','- all_cardbook_orders.json＋all_orders_live.jsonl覆盖全服卡册SKU，包含2081007，不仅扫每日礼包；来源于API原始记录，订单只计成功。','- 当前配置/源码复用上案冻结master95a599b2ced；本案skin_pack_source.json追加2081007→Reward826181。未声称源文件快照等于生产二进制指纹；产出与来源由流水独立核实。','- 历史模型：C:/ADHD_agent/KB/产出-数值设计/X3_节日集卡册搬运/数值v1_草案_20261027/sim_v4.py及sim_v4_result.json；验收_20261030/model_album_paths.py及玩家路径_条件模拟.json。','- 复跑：compute.py读取本案原始数据重建名单、首得、来源和订单；build_report.py只读ground truth生成本报告。所有查询SQL与日志元数据均留档。','- 未决：没有恢复当时全服每个品质牌堆的起点和插入抽卡次序，所以不能精确分解洗牌的因果贡献；没有匹配各类玩家每天真实投入重跑整体模型，不给虚假的预期人数。','',
'本轮只读查询和归档，无配置、代码、玩家状态、活动部署改动。']
(P/'README.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
print(json.dumps(summary,ensure_ascii=False,indent=2))
