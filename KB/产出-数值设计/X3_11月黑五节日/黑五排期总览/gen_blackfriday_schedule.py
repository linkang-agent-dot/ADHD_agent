# -*- coding: utf-8 -*-
"""X3 黑五排期总览（当前版甘特）：版式照 X3_12月圣诞节/圣诞排期总览/gen_christmas_schedule.py。
底子＝黑五三周排期_v0.2_20261013.md 整体顺延 7 天（用户 10-29），叠加至 11-04 的用户决定（真源＝黑五当前开发接管_20261030.md 待拍板表）。
改排期＝改 SECTIONS（名称, 副标题, 状态, 说明, 起D, 止D, 进包）；状态：已合/开发中/有缺口/待定。运行：python -X utf8 gen_blackfriday_schedule.py（出 HTML 并打开）"""
import datetime, html, os, webbrowser

D0 = datetime.date(2026, 11, 13); DAYS = 24
SEG = [(0, 9, "s1"), (10, 16, "s2"), (17, 23, "s3")]
HL = {datetime.date(2026, 11, 26): "感恩节", datetime.date(2026, 11, 27): "黑五"}
ST = {"已合": "ok", "开发中": "warn", "有缺口": "miss", "待定": "pend"}
VER = "当前版 · 2026-11-05（周次顺延：福箱10天）"
# (名称, 副标题, 状态, 进度, 下一步要做, 起D, 止D, 进包)；起D=None 表示没定时间
SECTIONS = [
    ("段1 · 开局钱袋（11-13 ~ 11-22，福箱10天）", [
        ("3755 皮肤抽奖开箱 · 第1期（福箱）", "段1 付费主力", "已合", "AO101047；第1包已进 dev（!4592）；用户11-05定第一期开10天", "—", 0, 9, "10-28"),
        ("3770 皮肤抽奖 BP · 第1期", "跟福箱", "已合", "", "—", 0, 9, "10-28"),
        ("3761 许愿池", "全节只开一次", "已合", "延到11-22（11-05）", "—", 0, 9, "10-28"),
        ("3763 最佳酒馆（跨服积分赛）", "D0-D9", "已合", "", "—", 0, 9, "10-28"),
        ("3733 限时抢购 · 第1期", "周六日，卖黑五钥匙", "已合", "!4985 已合 df11；11-21~22 落在福箱窗内，继续卖钥匙", "随 df11→dev_festival 带进 df", 8, 9, "11-04"),
        ("3762 扭蛋机", "—", "待定", "用户已定本期不做", "—", None, None, "—"),
    ]),
    ("段2 · 主力（11-23 ~ 11-29，顺延3天；含感恩节11-26、黑五正日11-27）", [
        ("3749 钓鱼（主力，新形式）", "👤张力", "开发中", "进度未核（不在 leader 派单范围）", "找张力确认进度", 10, 16, "11-04"),
        ("3758 海妖二期 · 挖孔换皮 + 阶段奖改版", "投普通版皮肤", "已合", "!4878 + 阶段奖改版 !5024（纪念卡挪进 7 档阶段奖、顶部至尊加冕视频）已合 df11，已录屏 ✅", "随 df11→df 带进 df", 10, 16, "11-04"),
        ("3768 海妖挖孔 108502 · 成就礼包 / 累充 / 每日 / BP", "", "已合", "!5066 成就礼包121（深渊探宝）、!5082 累充101048+每日103913+BP102278 已合 dev_festival", "新环境录屏（排期#2#3）", 10, 16, "11-04"),
        ("3768 海妖挖孔 108502 · 剩余问题 + 回收", "", "开发中", "!5085（linkang-53）：规则说明/获取途径/纪念卡回到62/101048补绑定/排序去重已推；打捞币改回收冒险阅历×1（用户11-05定）在改", "AI审查过→leader合；录屏#4", 10, 16, "11-04"),
        ("3768 深渊加冕门槛重算", "7档 100/310/680/1100/1350/1950/2550", "开发中", "方案已定（RankCondition 2550 + BP 30000 重算），MR 未开", "等 !5055 合入后 linkang-53 开 MR；录屏#5", 10, 16, "11-04"),
        ("宝箱包 2108501（海底探秘宝箱）", "$4.99 只给 20 铲", "开发中", "查完代码：玩家无入口；用户11-05定彻底下架", "!5055 合后 IsOn=0 + 从 14 行累充白名单删", 10, 16, "11-04"),
        ("海妖挖孔配套拼图（卡111）", "用户 10-29 追加", "已合", "!4705 40铲已合 df11 并实机录屏", "—", 10, 16, "11-04"),
        ("3767 返场皮肤阶梯礼包", "", "开发中", "静态核通过，待实机；Skin15 图标待你挑（A/B/C）", "你挑图标；排实机", 10, 16, "11-04"),
        ("3765 拜访礼包 · 感恩节门头", "", "开发中", "售卖链静态通过；展示 TC1519 窗口待核；TC1519 改 11-30 起 7 天（顺延合集 MR）", "核 TimeCycle 窗口", 17, 23, "11-11"),
    ]),
    ("段3 · 老虎机 / 感恩节门头（11-30 ~ 12-06，顺延3天）", [
        ("3791 星璃老虎机（新形式，深付费）", "段3 主玩法", "待定", "!4876 WIP；用户 11-05 新开 Codex 01a1a97c 接手，先做摸底并在 dev_festival 上重放", "摸底报告 → 私密皮第二款投放方案", 17, 23, "11-11"),
        ("3740 礼包多倍券（双倍卡）", "", "待定", "随 !4876 WIP，一起暂停", "下周随老虎机", 17, 23, "11-11"),
        ("3735 黑五特惠 · 三期三档", "海妖期 11-25~26 / 英雄期 11-27~29 / 船只期 11-30~12-01", "已合", "!4997 数值（v8，黑五买≥2倍）+ !5084 招牌额外% + !5099 黑金商店专属界面 已合 df11；可只发 DLC", "① df11→df ② 主仓升级后录屏#8 ③ iGame 三单 106150~152 待提（提单表已备）", 12, 18, "11-11"),
        ("3733 限时抢购 · 第2期 + 黑五专属阶段奖", "换投放（不卖钥匙）", "已合", "!4996 已合 df11；挪到 12-05~06（W3 周末），等老虎机币定价改投", "实机待验", 22, 23, "11-04"),
        ("3755/3770 开箱 + BP · 第2期", "", "待定", "用户11-09定：不做（W3有老虎机）", "—", None, None, "—"),
        ("3751 主城特效", "👤张力", "待定", "投放位置未定", "你定投放位", None, None, "11-11"),
    ]),
    ("贯穿", [
        ("3794 预购礼包", "全程", "已合", "照万圣预购连锁；D14 档解锁 336h→408h（11-30）", "—", 0, 23, "10-28"),
        ("3731 每日礼包 · P1/P2（节日道具）", "", "已合", "P2 付费包累充白名单 !5023 已补；P1 延到 11-22、P2 顺延 11-23~29", "—", 0, 16, "10-28"),
        ("3731 每日礼包 · P3 · 纯英雄", "黑五那周单独一期", "已合", "!4994 已合 df11", "随 df11→df", 17, 23, "11-11"),
        ("3759/3769 大富翁 P1~P3 + BP", "", "已合", "P1 11-13~17 / P2 18~22 / P3 23~29", "—", 0, 16, "10-28"),
        ("节日集卡册 106113 金秋黑金鉴藏册", "全程，独立提单", "已合", "用户11-11定：周五11-13开，开到整个节日结束12-06，跟车上线（客户端修复随DLC）；换包2081005「待开发」待核", "iGame 单独提单 11-13~12-06", 0, 23, "11-11"),
        ("3759/3769 大富翁 P4（带回收）", "", "开发中", "回收行在，实际实例窗未核；P4 改 11-30~12-06", "核实例窗", 17, 23, "10-28"),
        ("珍宝集市 / 兑换币回收", "勋章、兑换币 → 1 分钟加速", "已合", "!5087 已合 dev_festival（含省省卡累充白名单）", "⚠️ linkang-53 在数仓核人均持有与总敞口，爆量再改；录屏#6", 0, 23, "11-04"),
        ("公会远航赛（联盟总动员）", "下期配置 + 进界面领奖 + 个人榜改组内排名", "开发中", "!5075/!5077 已合；!5083 组榜已录屏验收但 MR 卡死 500", "linkang-98 新开 MR → leader 合；客户端邮件正文交 QA 复核", 0, 23, "11-04"),
        ("节日累充 · 私密皮", "只留一款", "开发中", "用户 11-05 定：累充留福箱那款，第二款改到老虎机里投放", "老虎机 Codex 01a1a97c 出投放方案 → 用户定", 0, 23, "—"),
        ("3736 省省卡", "👤张力", "开发中", "用户11-11定：下周三11-18上（止日暂按11-22）；本体已做(张力11-09验收二轮)，礼包改名改价+黑金至尊号船皮/航迹/表情未进master", "11-17前随DLC上线", 5, 9, "11-11"),
        ("3753 公会累充 + 礼包 · 两套", "👤张力", "有缺口", "本体无提交（11-04 核）", "找人", 0, 23, "10-28"),
        ("3742 累充服务器礼包 · 两次", "👤张力", "有缺口", "无提交（11-04 核）", "找人；第2次是否挪到正日前后", 0, 23, "10-28"),
        ("OAP 网页累充", "独立网页活动", "开发中", "beta 全流程通（10-26）；退款漏洞修复 !4561 已合 df11，beta 未验证", "Codex 01a1a983 出退款实测方案 → beta 实测 → 上线前配置进 master 热更 → goldus3 建活动", 7, 23, "—"),
    ]),
]
ASK = ["df11 要退：Codex 01a1a18e 先开 df11→dev_festival 合集 MR（df11 独有 9 提交，含 3735 三单），再把共享主仓升级到 dev_festival，之后统一录屏",
       "!5101 df11→dev 已 AI 审查通过，要有 dev 权限的同事（如 zhangli）合",
       "3735 iGame 三单 106150~152：谁提、精确时分秒、服号范围",
       "开箱 + BP 第2期做不做；3751 主城特效投哪；3767 Skin15 图标挑哪个",
       "张力的 3749 / 3736 / 3742 / 3753 进度未核或无提交，要找人"]
segof = lambda d: next(c for a, b, c in SEG if a <= d <= b)
day = lambda i: D0 + datetime.timedelta(i)
head = "".join('<th class="d %s%s">%s<br><span>%s%s</span></th>' % (
    segof(i), " today" if day(i) in HL else "", "一二三四五六日"[day(i).weekday()], f"{day(i).month}-{day(i).day}",
    "<br>" + HL[day(i)] if day(i) in HL else "") for i in range(DAYS))
body = []; cnt = {k: 0 for k in ST}
for title, rows in SECTIONS:
    body.append('<tr class="sec"><td colspan="%d">%s</td></tr>' % (DAYS + 5, html.escape(title)))
    for nm, sub, st, note, todo, a, b, pk in rows:
        cnt[st] += 1
        win = f"{day(a).month}-{day(a).day} ~ {day(b).month}-{day(b).day}" if a is not None else "时间未定"
        cells = "".join('<td class="c %s">%s</td>' % (segof(i), '<i class="bar %s"></i>' % ST[st] if a is not None and a <= i <= b else "") for i in range(DAYS))
        body.append('<tr><td class="n"><b>%s</b><small>%s%s</small></td><td class="st"><span class="tag %s">%s</span></td><td class="pk">%s</td><td class="note">%s</td><td class="note todo">%s</td>%s</tr>' % (
            html.escape(nm), (html.escape(sub) + " · ") if sub else "", win, ST[st], st, pk, html.escape(note), html.escape(todo), cells))

page = f"""<!doctype html><html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>黑五排期总览</title><style>:root{{--bg:#fbfaf7;--fg:#1d1b18;--mut:#6b665e;--line:#e6e1d8;--s1:#eef6ee;--s2:#fff3e3;--s3:#fdeceb;--ok:#2f8f5b;--warn:#2f6fd6;--miss:#c9382f;--pend:#7a7f8a;--card:#fff}}
@media (prefers-color-scheme:dark){{:root:not([data-theme="light"]){{--bg:#16151a;--fg:#ece8e1;--mut:#9a948a;--line:#2c2a31;--s1:#18261b;--s2:#2b2216;--s3:#2d1a1a;--card:#1e1d23}}}}
:root[data-theme="dark"]{{--bg:#16151a;--fg:#ece8e1;--mut:#9a948a;--line:#2c2a31;--s1:#18261b;--s2:#2b2216;--s3:#2d1a1a;--card:#1e1d23}}
body{{margin:0;padding:24px 16px;background:var(--bg);color:var(--fg);font:14px/1.5 -apple-system,"Microsoft YaHei",sans-serif}}
h1{{font-size:22px;margin:0 0 4px}}.sub{{color:var(--mut);margin-bottom:16px}}
.cards{{display:flex;gap:10px;flex-wrap:wrap;margin-bottom:16px}}.card{{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:10px 14px;min-width:90px}}.card b{{font-size:22px;display:block}}
.gaps{{background:var(--card);border:1px solid var(--line);border-left:4px solid var(--miss);border-radius:10px;padding:10px 16px;margin-bottom:18px}}.gaps ul{{margin:6px 0 0;padding-left:18px}}
.wrap{{overflow-x:auto;border:1px solid var(--line);border-radius:10px;background:var(--card)}}
table{{border-collapse:collapse;min-width:1700px;width:100%}}th,td{{border-bottom:1px solid var(--line)}}
th{{font-weight:600;font-size:12px;padding:6px 2px;position:sticky;top:0;background:var(--card)}}th.d span{{color:var(--mut);font-weight:400}}
th.s1,td.s1{{background:var(--s1)}}th.s2,td.s2{{background:var(--s2)}}th.s3,td.s3{{background:var(--s3)}}th.today{{outline:2px solid var(--miss)}}
td.n{{padding:6px 10px;min-width:250px;position:sticky;left:0;background:var(--card);z-index:1}}td.n small{{display:block;color:var(--mut)}}
td.st,td.pk{{padding:0 6px;white-space:nowrap;font-size:12px}}td.note{{padding:0 8px;color:var(--mut);font-size:12px;min-width:220px;max-width:320px}}
td.c{{width:34px;padding:0;position:relative;height:34px}}.bar{{position:absolute;left:0;right:0;top:11px;height:12px}}
.bar.ok{{background:var(--ok)}}.bar.warn{{background:var(--warn)}}.bar.miss{{background:repeating-linear-gradient(45deg,var(--miss) 0 6px,transparent 6px 10px)}}.bar.pend{{background:var(--pend);opacity:.6}}
tr.sec td{{background:var(--bg);font-weight:700;padding:8px 10px}}
td.todo{{color:var(--fg)}}.tag{{font-size:12px;padding:1px 7px;border-radius:9px;color:#fff}}.tag.ok{{background:var(--ok)}}.tag.warn{{background:var(--warn)}}.tag.miss{{background:var(--miss)}}.tag.pend{{background:var(--pend)}}</style></head><body>
<h1>X3 黑五排期总览（{VER}）</h1>
<div class="sub">总窗 <b>11-13 ~ 12-06</b>（24 天；用户 11-05 定第一期福箱开 10 天、后续顺延不重叠）· 段1 11-13~22 · 段2 11-23~29（含 11-26 感恩节、11-27 黑五正日）· 段3 11-30~12-06 · 距圣诞（12-08）只隔 1 天<br>📦 进包：10-28（段1 + 贯穿）· 11-04（段2）· 11-11（段3）｜开关日期以 iGame 为准 ｜ 唯一入口：KB\\产出-数值设计\\X3_11月黑五节日\\黑五当前开发接管_20261030.md</div>
<div class="cards">{"".join(f'<div class="card"><b>{cnt[k]}</b>{k}</div>' for k in ST)}</div>
<div class="gaps"><b>要先定的</b><ul>{"".join(f"<li>{html.escape(x)}</li>" for x in ASK)}</ul></div>
<div class="wrap"><table><thead><tr><th style="text-align:left;padding-left:10px">活动</th><th>状态</th><th>进包</th><th style="text-align:left">进度</th><th style="text-align:left">下一步要做</th>{head}</tr></thead><tbody>{"".join(body)}</tbody></table></div>
<p class="sub">绿＝已合进分支（不等于已部署/已实机）· 蓝＝开发中/待审 · 红斜纹＝有缺口（没人提交）· 灰＝待定。</p></body></html>"""
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "黑五排期总览_20261105.html")
open(out, "w", encoding="utf-8").write(page)
print(out, cnt)
if "--no-open" not in os.sys.argv:
    webbrowser.open(out)
