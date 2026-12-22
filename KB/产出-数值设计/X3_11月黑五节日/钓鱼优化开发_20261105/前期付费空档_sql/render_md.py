# 生成 前期付费空档_取数_20261127.md 的数据表部分（_head.md 是手写结论段，本脚本只读 JSON 渲染表格，数字一处来源）
# 用法：python render_md.py  （在本目录运行；输出到上级目录 前期付费空档_取数_20261127.md）
import json, io, os
H = os.path.dirname(os.path.abspath(__file__))
UP = os.path.dirname(H)
L = lambda f: json.load(io.open(os.path.join(H, f), encoding='utf-8'))
out = []
p = lambda s='': out.append(s)

B = {b['block']: b for b in L('blocks.json')}
C = L('daily_by_age_cohortB.json')
E = L('estimate.json')
q8 = L('q8_fish_w2.json')
lv = {r['age']: r for r in L('q7_level.json')}
D = L('daily_by_age.json')

note = {1: '开服礼包（一键购买/黑金契约/三选一）', 2: '开服礼包', 3: '开服礼包；新手累充/开业大酬宾', 4: '旧钓鱼·海瑟(TC1702)',
        8: '7留养成/赛米拉/夜玫瑰武道', 11: '旧钓鱼·阿什顿(TC1703)', 12: '克里斯塔尔大转盘一期(TC1021)', 13: '航海之路(新)',
        14: '**提亚马特海妖**(TC5902/5903)+UP池(TC571)', 15: '提亚马特', 17: '旧钓鱼·夜玫瑰(TC1705)', 18: '维奥莱特(TC617)',
        19: '尼罗之辉 BP/大转盘(TC1032/1023)+尼罗航行大富翁', 22: '艾琳娜狩猎(TC694)+相片墙+尼罗航海之路(TC2708)',
        23: '旧钓鱼·阿迪娜(TC1706)', 26: '冠军之路', 28: '**阿斯忒里亚海妖**+30留BP/养成', 29: '30留大转盘(TC1010)',
        32: '旧钓鱼·玛琳娜(TC1707)', 33: '克里斯塔尔大转盘二期(TC1022)', 35: 'UP池(TC572)', 34: '日历节日开始进服（1/30 服）', 36: '爱莉希雅上新',
        42: '旧钓鱼·艾琳娜2期(TC1708)', 45: '**斯库拉海妖**+星璃', 50: '30留大转盘二期(TC1011)', 54: '克里斯塔尔大转盘三期(TC1030)+露娜',
        60: 'UP池(TC573)'}

p('## 表 1 · 服龄 D1–D60 每天付费（主样本 30 服）')
p()
p('| 服龄 | 非节日服数 | DAU | 付费人数 | 付费额$ | 付费率 | ARPPU$ | 每DAU付费$ | ≥5级占DAU | 在节日的服数（其每DAU付费$） | 当天上新/在跑（服龄触发） |')
p('|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---|')
for r in D:
    a = r['age']; l = lv[a]
    f = f"{r['n_fest']}（{r['arpdau_f']}）" if r['n_fest'] else '0'
    p(f"| D{a} | {r['n_nofest']} | {r['dau']:,} | {r['payers']:,} | {r['rev']:,.0f} | {100*r['payrate']:.1f}% | {r['arppu']} | {r['arpdau']:.2f} | {100*l['ge5']/l['n']:.0f}% | {f} | {note.get(a, '')} |")
p()
p('> 口径：服段为 2600–2890 共 30 服（首注册 2026-07-28 ~ 09-28）。用跨天 user_id 核过 08-03 ~ 11-17 的全部合服，这 30 服前 60 天都没有其他服并入。服龄日 = 从首注册时刻起每 24 小时（北京时间）。从 D34 起，「当天在跑日历节日」的服单独列在右侧，左边各列只算非节日服；节日判据 = 该服当天 TC=0 的节日 AO（周年/万圣/黑五/钓鱼/挖孔/猜酒杯，名单见 `festival_cfgs.txt`）有 ≥10 人打点。付费额 = `sum(pay_price)`，条件 `pay_status=1` 且 `actual_charge>0`；付费率分母 = 当天 DAU（`ods_user_login` 去重）。四个指标（DAU、付费、等级、节日标记）各自按 服×服龄 聚合，最后在 Python 里按服龄合并，没有直接 JOIN 原始表。「当天上新」一列按 TimeCycle 开服偏移和 SKU 首个成交日标注，只列和付费有关的项。')
p('> 来源：① 无同主题往期报告（往期钓鱼回归都是成熟服节日口径，见表 5）；② `origin/dev`@bdd5054409f 的 `ActvOnline__ActvOnline.tsv`、`TimeCycle__TimeCycle.tsv`、`Server__Server.tsv`（开服日和数仓首注册日一致，例如 2700→08-09、2890→09-28）；③ `q1_dau.sql` / `q2_pay.sql` / `q6_fest_flag.sql` / `q7_level.sql` / `q4_iap_age.sql`，结果在 `daily_by_age.json`。')
p()
p('## 表 2 · 复核队列（15 服，2900–3040，09-30 ~ 10-28 开服）')
p()
p('| 服龄 | 服数 | 每DAU付费$ | 付费率 |')
p('|---:|---:|---:|---:|')
for r in C:
    if r['age'] in (8, 10, 12, 13, 14, 15, 16, 17, 18, 19, 20, 22, 24, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 38, 40, 42, 44, 45):
        p(f"| D{r['age']} | {r['n']} | {r['arpdau']:.2f} | {100*r['payrate']:.1f}% |")
p()
p('复核队列和主样本的规律一致：高峰在 D14（4.67）、D28–31（4.0–4.5）、D45（7.77，只剩 2 个服）；低谷在 D17–20（2.1–2.8）、D32–35（2.0–2.8）、D37–44（2.2–3.0）。')
p('> 口径同表 1，只取截至 2026-11-27 08:00 已走完的服龄日，并剔除节日服日。来源：③ `qB1_dau.sql` / `qB2_pay.sql` / `qB6_fest_flag.sql` → `daily_by_age_cohortB.json`；① 无；② 同表 1。')
p()
p('## 表 3 · 分段基线（每服每天，非节日服）')
p()
p('| 段 | 服日数 | 走满本段的服数 | DAU | 付费人数 | 付费率 | ARPPU$ | 每DAU付费$ | 付费额$ | 对自身D4–33均值（中位） |')
p('|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|')
for k in ['D4-7', 'D8-13', 'D14-15 提亚马特', 'D16-22', 'D16-27', 'D28-32 阿斯忒里亚', 'D33-35', 'D33-39', 'D36-37', 'D38-44', 'D45-47 斯库拉']:
    b = B[k]
    p(f"| {k} | {b['server_days']} | {b['servers_full']} | {b['dau_per_srvday']} | {b['payers_per_srvday']} | {100*b['payrate']:.1f}% | {b['arppu']} | {b['arpdau']:.2f} | {b['rev_per_srvday']:,.0f} | {b['idx_median']}× |")
p()
p('各段收入构成（全部 30 服，含节日服；数据来自 `q4_iap_age.json`）：')
p('- D14–15：海妖占 45.6%，其中提亚马特链式礼包 2009001–003 共 25.7%。')
p('- D16–27：英雄系 36.4%、海妖 12.9%，单个 SKU 最高 2.9%；尼罗相关 SKU 占 7.6%。')
p('- D28–32：海妖占 29.6%，其中阿斯忒里亚 2009101 占 11.5%。')
p('- D33–35：英雄系 43.2%、海妖 15.4%，单个 SKU 最高 3.9%。')
p('- D38–44：单个 SKU 最高 3.2%（爱莉希雅）；周年钥匙礼包 1.4%，来自已进节日的服。')
p('- D45–47：海妖占 29.1%，其中斯库拉 2009601 占 14.6%。')
p('> 口径：每服每天 = 本段非节日服日合计 ÷ 服日数；「对自身均值」= 各服本段每 DAU 付费 ÷ 该服 D4–33 每 DAU 付费，取走满本段的服的中位数。来源：③ `blocks.json`（由 q1 / q2 / q6 算出）；② ActvOnline、TimeCycle 同表 1；① 无。')
p()
p('## 表 4 · 玩家等级（钓鱼 PlayerLv=5）')
p()
p('| 服龄 | 有快照玩家 | ≥5级 | ≥8级（旧钓鱼门槛） | ≥14级（海妖门槛） | 等级中位 |')
p('|---:|---:|---:|---:|---:|---:|')
for a in (3, 4, 5, 7, 10, 14, 16, 19, 22, 28, 33, 36, 39, 44, 50, 60):
    r = lv[a]; n = r['n']
    p(f"| D{a} | {n:,} | {100*r['ge5']/n:.1f}% | {100*r['ge8']/n:.1f}% | {100*r['ge14']/n:.1f}% | {r['p50']} |")
mt = L('q9_mature_level.json')[0]
p()
p(f"参照：钓鱼 82 服在 11-25 有快照的玩家共 {mt['n']:,} 人，其中 ≥5 级 {100*mt['ge5']/mt['n']:.1f}%，等级中位数 {mt['p50']}。")
p('> 口径：`ods_user_daily.snapshot_value` 的 `basic.level`，按 服×玩家×服龄日 取最大值；分母 = 当天有快照的玩家。抽查 3 个服，这个人数和 `ods_user_login` 的 DAU 相差 3%–6%。来源：③ `q7_level.sql` / `q9_mature_level.sql`；② `ActvOnline` 10072106 `PlayerLv=5`（origin/dev）；① 无。')
p()
p('## 表 5 · 往期钓鱼参照（黑五 W2，82 个成熟服）')
p()
p('| 日 | DAU | 全游戏付费人数 | 全游戏收入$ | 钓鱼收入$ | 钓鱼买家 | 钓鱼ARPC$ | 钓鱼付费率 | 参与率（消耗鱼饵÷DAU） | 钓鱼占收入 |')
p('|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|')
for r in q8:
    if r['d'] > 0:
        p(f"| D{r['d']}（{'11-25' if r['d'] == 1 else '11-26'}） | {r['dau']:,} | {r['payers']} | {r['all_rev']:,.0f} | {r['fish_rev']:,.0f} | {r['fish_buyers']} | {r['fish_rev']/r['payers']:.2f} | {100*r['fish_buyers']/r['payers']:.1f}% | {100*r['fish_players']/r['dau']:.1f}% | {100*r['fish_rev']/r['all_rev']:.1f}% |")
pre = [r for r in q8 if r['d'] < 0]
p(f"| 开场前 7 天日均 | {sum(r['dau'] for r in pre)/7:,.0f} | {sum(r['payers'] for r in pre)/7:.0f} | {sum(r['all_rev'] for r in pre)/7:,.0f} | — | — | — | — | — | — |")
p()
p('- 钓鱼 ARPC 和付费率与首日回归 FINAL 相同（D1 $9.69 / 33.5%，D2 $7.52 / 23.1%）；参与率是本次新取的。')
p('- 首日 61% 的收入来自鱼竿特权 SKU。这类 SKU 每人限买一次，所以 D2 鱼竿链收入 −46%（见 `X3_黑五钓鱼首日ROI_20261126\\第二天_20261127\\README.md`），7 天外推的下限因此按衰减计算。')
p('> 口径：服段 = 11-25 08:00 开出 10072106 实例的 82 服；窗口为北京时间每天 08:00 至次日 08:00。ARPC 和付费率的分母都是同窗、同服段的全游戏付费人数，参与率的分母是同窗 DAU；钓鱼 SKU 沿用首日回归的 27 个 iap。收入的两种写法（usd 单取 actual_charge，或 `pay_price` 加 `actual_charge>0`）逐日结果相等。来源：① `KB\\产出-数据分析\\X3_黑五钓鱼首日ROI_20261126\\README.md`、`首日回归_demo\\first_day_kpi.sql`、`同窗玩法ROI对照\\口径统一.md`，以及 `W2线上体检_20261123.md`（版本与配置核对）；② `ActvOnline` 10072106（T501 / TC0 / Lv5 / G178），origin/dev；③ `q8_fish_w2.sql` → `q8_fish_w2.json`。')
p()
p('## 表 6 · 估算拆解（每服，毛收入，**未验证**）')
p()
P = E['benchmark']['proj7']
p(f"7 天系数（D1+D2 实测 → 7 天下限 / 上限）：ARPC ${P['arpc'][0]:.2f} → ${P['arpc'][1]:.2f} / ${P['arpc'][2]:.2f}；每 DAU ${P['per_dau'][0]:.2f} → ${P['per_dau'][1]:.2f} / ${P['per_dau'][2]:.2f}；占收入 {P['share'][0]:.3f} → {P['share'][1]:.3f} / {P['share'][2]:.3f}（日占比之和）。")
p()
p('| 窗口 | 前两天 a / b / c | 7天下限 a / b / c | 7天上限 a / b / c | 7天区间 | 占窗口原付费 | 预计钓鱼参与（人/服/天） | D1钓鱼买家（人/服） |')
p('|---|---|---|---|---|---|---|---|')
f = lambda d: ' / '.join(f"${d[m]:,.0f}" for m in 'abc')
for w in E['windows']:
    p(f"| {w['name']} | {f(w['gross_2day_per_srv'])} | {f(w['gross_7day_per_srv_lo'])} | {f(w['gross_7day_per_srv_hi'])} | ${w['gross_7day_range'][0]:,.0f}–{w['gross_7day_range'][1]:,.0f} | {100*w['gross_7day_pct_of_base'][0]:.0f}%–{100*w['gross_7day_pct_of_base'][1]:.0f}% | {w['participants_per_srvday'][0]:.0f}–{w['participants_per_srvday'][1]:.0f} | {w['fish_buyers_per_srvday_d1'][0]:.1f}–{w['fish_buyers_per_srvday_d1'][1]:.1f} |")
p()
p('- 三种换算：a = 钓鱼 ARPC × 窗口每服日付费人数；b = 钓鱼每 DAU 收入 × 窗口每服日 DAU；c = 钓鱼占全游戏收入比 × 窗口每服日付费额。前期服付费率（7.4%–7.9%）低于成熟服（9.8%），ARPPU 接近（$38–41 对 $39.5），所以 b 最高、c 最低。')
p('- 预计参与人数 = 窗口 DAU × 成熟服参与率（55.8%–58.9%）× 窗口 ≥5 级占比 ÷ 成熟服 ≥5 级占比（96.7%）。')
p('- 表中只是毛收入；净增量的参考见结论段（约为毛收入的一半，**未验证**）。')
p('> 来源：③ `estimate.py` → `estimate.json`（输入 q8 / blocks / q7 / q9）；① 首日回归与第二天 README；② 不涉及配置改动。')
p()
p('## 附 · 服龄触发活动清单')
p()
p('全部 484 个 activityCfgID 的在跑服龄、名称、TC 和 TimeCycle 开服偏移都在 `act_by_age_named.json` 里（判为「在跑」的条件：打点人数 ÷ DAU ≥ max(3%, 本活动峰值的 25%)）。和候选窗口有关的活动如下：')
p()
p('| 服龄 | 活动（AO / TC） | 备注 |')
p('|---|---|---|')
rows = [('D14–21', '海妖登陆 106003 / TC5902、海妖榜 106004 / TC5903', '提亚马特上新，TimeCycle 13d 开、持续 8 天'),
        ('D17–19', '旧钓鱼·夜玫瑰 101705 / TC1705', 'ActvType 17，Lv8'),
        ('D18–21', '修女·维奥莱特 104404 / TC617', ''),
        ('D19–28', '尼罗之辉 BP 102234、累充 100594、兑换 101334、拼图 101825、拜访 105602 / TC1032；尼罗河大转盘 101023 / TC1023', '服龄触发的尼罗换皮，Lv6'),
        ('D18–28', '尼罗航行大富翁 102808、通行证 102256、集市 101345、拼图 101832', 'TC0，iGame 部署，30 服都有'),
        ('D21–27', '陨星之争 2 期 106803 / TC190004', ''),
        ('D22–26', '艾琳娜狩猎大比拼 104405 / TC694', ''),
        ('D32–34', '旧钓鱼·玛琳娜 101707 / TC1707', '在候选 ① 开始前一天开'),
        ('D33–36', '克里斯塔尔大转盘二期 101002 / TC1022', ''),
        ('D35–37', '英雄 UP 池 100572 / TC572', ''),
        ('D31–51', '3 级巢穴积分 105901', 'TC0，30 服都有'),
        ('D34 起', '日历节日（周年 / 万圣 / 黑五）', '进服时间取决于部署批次：D39 时 10/30 服、D44 时 16/30 服已在节日'),
        ('D42–44', '旧钓鱼·艾琳娜 2 期 101708 / TC1708', ''),
        ('D58–59', '钓鱼 3749 10072106（W2）', '服龄 58 天时被部署的只有 2890 一个服')]
for r in rows:
    p(f"| {r[0]} | {r[1]} | {r[2]} |")
p()
p('> 来源：② `origin/dev`@bdd5054409f 的 ActvOnline、TimeCycle（TriggerType 2 = 按开服时间；旧钓鱼是 4）；③ `q3_activity.sql` → `q3_activity.json` / `act_by_age_named.json`；① 无。')
p()
p('## 文件')
p()
p('`前期付费空档_sql\\` 目录：')
p('- 取数入口 `run.py`：跑 SQL 并落 JSON，返回行数等于 limit 时报截断。')
p('- SQL：q1–q9、qB1 / qB2 / qB6 各有一个 `.sql`，同名 `.json` 是原始结果。')
p('- 汇总结果：`daily_by_age.json`、`daily_by_age_cohortB.json`、`blocks.json`、`estimate.py` / `estimate.json`、`act_by_age_named.json`。')
p('- 本文的表由 `render_md.py` 从 JSON 生成，结论段在 `_head.md`。')
p('- `servers_raw.json` 是 `dl_server_login_info` 的首注册时间；`srv_values*.sqlfrag` 是样本服清单。')
p('- 换样本复跑：改 `srv_values.sqlfrag`，运行 `python run.py q1_dau q2_pay q3_activity q4_iap_age q6_fest_flag q7_level`。注意 `daily_by_age.json` 和 `blocks.json` 的汇总步骤是在会话里内联跑的，还没有单独存成脚本，复跑时要按本文口径重算这两份。')

head = io.open(os.path.join(H, '_head.md'), encoding='utf-8').read()
io.open(os.path.join(UP, '前期付费空档_取数_20261127.md'), 'w', encoding='utf-8').write(head + '\n'.join(out) + '\n')
print('ok', len(head), len('\n'.join(out)))
# 11-27 追加节（D30 前重选）：接在文末
_app = os.path.join(H, '_append_d30.md')
if os.path.exists(_app):
    _p = os.path.join(UP, '前期付费空档_取数_20261127.md')
    io.open(_p, 'a', encoding='utf-8').write(io.open(_app, encoding='utf-8').read())
    print('appended d30')
