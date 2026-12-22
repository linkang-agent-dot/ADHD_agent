r"""挖孔（海底探秘）周年 W4 回归 + 优化路径 汇报页。只读本目录 / 上级目录已落盘的 ground-truth JSON，不现查数仓。
跑法：python gen_report.py  → 上级目录 X3周年庆_挖孔回归与优化路径.html（单文件、无外链图片）
数据来源：q_dig.json / q_dig2.json（q_dig*.py）· level_exact.json（q_level_exact.py）· q_ach.json（q_ach.py）· q_card.json（q_card.py）
         · ../rank.json（dig_rank_share.py）· ../../X3_周年庆_整体回归_20261008/line_r.json（compute_line_r.py）"""
import json, os, statistics, collections, subprocess, csv
from html import escape as esc

HERE = os.path.dirname(os.path.abspath(__file__)); UP = os.path.dirname(HERE)
J = lambda p: json.load(open(p, encoding="utf-8"))
qd, qd2 = J(os.path.join(HERE, "q_dig.json")), J(os.path.join(HERE, "q_dig2.json"))
ex, qa, qc = J(os.path.join(HERE, "level_exact.json")), J(os.path.join(HERE, "q_ach.json")), J(os.path.join(HERE, "q_card.json"))
rank = [r for r in J(os.path.join(UP, "rank.json")) if r["user_id"] != "2105947"]
lr = J(os.path.join(UP, "..", "X3_周年庆_整体回归_20261008", "line_r.json"))["cases"]

# ---------- 汇总数 ----------
TOT = sum(r["rev"] for r in qd["sku"]); NPAY = sum(r["u"] for r in ex if r["payer"]); NDIG = sum(r["u"] for r in ex)
parts = collections.OrderedDict()
for r in qd["sku"]:
    parts.setdefault(r["part"], [0.0, 0]); parts[r["part"]][0] += r["rev"]; parts[r["part"]][1] += r["orders"]
first = {r["part"]: r["u"] for r in qd["first_part"]}
spend = qd["spend_dist"]
small = next(r for r in spend if r["b"] == "a<5"); big = [r for r in spend if r["b"] in ("f100-200", "g200+")]
daily = [r for r in qd["daily"] if r["part"] is None and r["d"]]
pu = {r["payer"]: r for r in qd2["per_user"]}
R_ORDER = ["超R", "大R", "中R", "小R"]
CASES = ["开箱首轮", "弹珠", "开箱复开", "挖孔"]; DAYS = {"开箱首轮": 10}
def lrow(c, rb): return next(r for r in lr[c]["rows"] if r["rb"] == rb)
dig_tot = lrow("挖孔", None)
arpc_dig = dig_tot["rev"] / dig_tot["payers"]

# 付费玩家逐关
xp = {}
for r in ex:
    if r["payer"]: xp[min(r["cur"], 101)] = [r["u"], r["cur_cleared"], r["usd_p50"]]
reach, lossrow, cum = [], {}, NPAY
for l in range(1, 102):
    u, c, med = xp.get(l, [0, 0, 0]); reach.append(100 * cum / NPAY)
    lossrow[l] = (cum, u, 100 * u / cum if cum else 0, u - c, med); cum -= u

def git(p): return subprocess.run(["git", "-C", "C:/x3-project", "show", f"origin/master:gdconfig/tsv/{p}"], capture_output=True).stdout.decode("utf-8")
rw = collections.defaultdict(list)
for r in csv.reader(git("Reward__Reward.tsv").splitlines(), delimiter="\t"):
    if len(r) > 5 and r[1].isdigit(): rw[r[1]].append(f"{r[4]}×{int(r[5]):,}" if r[5].isdigit() else f"{r[4]}×{r[5]}")
LV = {}
for r in csv.reader(git("ActvDigKeys__ActvDigKeysLevel.tsv").splitlines(), delimiter="\t"):
    if r and r[0].isdigit() and r[1].isdigit(): LV[int(r[1])] = (int(r[3]), "；".join(rw.get(r[8], [])))

# 排行榜（铲子消耗代理名次）
rank.sort(key=lambda r: -r["used"]); rusd = sum(r["usd"] for r in rank)
top20 = sum(r["usd"] for r in rank[:20]) / rusd; top100 = sum(r["usd"] for r in rank[:100]) / rusd

# 卡等级
CARDLV = {"1-3": "Lv1", "4-9": "Lv2", "10-21": "Lv3", "22-41": "Lv4", "42-61": "Lv5", "62": "满级"}
card = collections.defaultdict(lambda: [0, 0])
for r in qc["per_user"]: card[CARDLV[r["b"]]][0 if r["payer"] else 1] += r["u"]

# ---------- 小部件 ----------
def money(v): return f"${v:,.0f}" if v >= 100 else f"${v:,.1f}"
def table(head, rows, note="", cls=""):
    h = "".join(f"<th>{x}</th>" for x in head)
    b = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f'<div class="tw"><table class="{cls}"><tr>{h}</tr>{b}</table></div>' + (f'<div class="note">{note}</div>' if note else "")
def verdict(t, c="ok"): return f'<div class="vd {c}">{t}</div>'
def small_c(t): return f'<div class="sc">{t}</div>'

W, H, PL, PR, PT, PB = 860, 300, 46, 14, 14, 34
def X(l, lo=1, hi=100): return PL + (l - lo) / (hi - lo) * (W - PL - PR)
def Y(p, top=100): return PT + (1 - p / top) * (H - PT - PB)
def reach_svg():
    s = [f'<svg viewBox="0 0 {W} {H}" class="ch" role="img" aria-label="付费玩家逐关到达率">']
    for p in (0, 25, 50, 75, 100):
        s.append(f'<line x1="{PL}" x2="{W-PR}" y1="{Y(p):.1f}" y2="{Y(p):.1f}" class="g"/><text x="{PL-6}" y="{Y(p)+4:.1f}" class="ax" text-anchor="end">{p}%</text>')
    for l in (1, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100):
        s.append(f'<text x="{X(l):.1f}" y="{H-12}" class="ax" text-anchor="middle">L{l}</text>')
    for l in (16, 26, 36, 46, 56, 66):
        s.append(f'<line x1="{X(l):.1f}" x2="{X(l):.1f}" y1="{PT}" y2="{H-PB}" class="cost"/><text x="{X(l)+3:.1f}" y="{PT+10}" class="ax2">单格{LV[l][0]}</text>')
    for l in (16, 17, 18, 19, 36, 37, 39):
        s.append(f'<circle cx="{X(l):.1f}" cy="{Y(reach[l-1]):.1f}" r="4" class="hot"><title>L{l}：流失 {lossrow[l][2]:.0f}%</title></circle>')
    pts = " ".join(f"{X(l):.1f},{Y(p):.1f}" for l, p in zip(range(1, 101), reach))
    s.append(f'<polyline points="{pts}" fill="none" stroke="var(--c1)" stroke-width="2.4"/></svg>')
    return "".join(s)
def bars_svg(items, fmt, color="var(--c1)", h=220):
    n = len(items); mx = max(v for _, v in items) or 1; bw = (W - PL - PR) / n
    s = [f'<svg viewBox="0 0 {W} {h}" class="ch" role="img">']
    for i, (k, v) in enumerate(items):
        bh = (h - 50) * v / mx; x = PL + i * bw
        s.append(f'<rect x="{x+bw*0.18:.1f}" y="{h-30-bh:.1f}" width="{bw*0.64:.1f}" height="{bh:.1f}" fill="{color}" rx="3"/>'
                 f'<text x="{x+bw/2:.1f}" y="{h-34-bh:.1f}" class="ax" text-anchor="middle">{fmt(v)}</text>'
                 f'<text x="{x+bw/2:.1f}" y="{h-12}" class="ax" text-anchor="middle">{esc(k)}</text>')
    return "".join(s) + "</svg>"

# ---------- 各节 ----------
kpi = f"""<div class="kpis">
<div class="kpi"><div class="k">挖孔流水（7 天）</div><div class="v">{money(TOT)}</div><div class="s">96 服 · 09-28~10-05</div></div>
<div class="kpi"><div class="k">付费人数 / 付费率</div><div class="v">{NPAY} · {100*dig_tot['buyers']/dig_tot['payers']:.1f}%</div><div class="s">全节单期最高（开箱首轮 23.4%）</div></div>
<div class="kpi"><div class="k">ARPPU</div><div class="v">{money(dig_tot['rev']/dig_tot['buyers'])}</div><div class="s">开箱首轮 $122 · 复开 $119 · 弹珠 $43</div></div>
<div class="kpi"><div class="k">ARPC（挖孔流水 ÷ 全部付费玩家）</div><div class="v">{money(arpc_dig)}</div><div class="s">开箱首轮 $20.1 · 复开 $10.8 · 弹珠 $7.3</div></div>
</div>"""

def r_rate(c, rb):
    r = lrow(c, rb); return f"{100*r['buyers']/r['payers']:.1f}% / {money(r['rev']/r['buyers'] if r['buyers'] else 0)}"
def r_arpc(c, rb):
    r = lrow(c, rb); return money(r["rev"] / r["payers"] * 7 / DAYS.get(c, 7))
pos_rows = [[rb] + [r_rate(c, rb) for c in CASES] for rb in R_ORDER] + [["<b>合计</b>"] + [f"<b>{r_rate(c, None)}</b>" for c in CASES]]
arpc_rows = [[rb] + [r_arpc(c, rb) for c in CASES] for rb in R_ORDER] + [["<b>合计</b>"] + [f"<b>{r_arpc(c, None)}</b>" for c in CASES]]
sec_pos = f"""<h2 id="s1">1. 定位：挖孔是「覆盖面」玩法，不是「深度」玩法</h2>
{verdict("挖孔中R 付费率 45%、小R 30%，是四个轮换玩法里最高；但 ARPPU 只有 $20、超R ARPC 只有 $86（开箱首轮 $336）。<b>拉宽达到了，拉深没达到。</b>", "warn")}
<div class="tabs" data-g="pos"><button class="on" data-t="a">付费率 / ARPPU</button><button data-t="b">ARPC</button></div>
<div class="pane" data-g="pos" data-t="a">{table(["R 级"] + CASES, pos_rows, "付费率分母 = 该期该 R 级全游戏付费人数；R 级取该期开始前一天快照；开箱线含福箱 BP、弹珠线含星光 BP。")}{small_c("开箱吃头部（首轮超R 84% / $574），挖孔铺中腰部（中R 45%）——两者互补。")}</div>
<div class="pane hide" data-g="pos" data-t="b">{table(["R 级"] + CASES, arpc_rows, "ARPC = 玩法流水 ÷ 该期该 R 级全游戏付费人数（买没买都算）；开箱首轮 10 天已折 7 天。")}{small_c("挖孔小R ARPC $1.5 四者最高、中R $6.7 仅次开箱首轮；超R/大R 是缺口。")}</div>"""

part_rows = [[esc(k), money(v[0]), f"{100*v[0]/TOT:.0f}%", v[1], first.get(k, 0)] for k, v in sorted(parts.items(), key=lambda kv: -kv[1][0])]
chain = [r for r in qd["sku"] if r["part"] == "直售连锁"]
chain_rows = [[f"${r['price']}", r["orders"], f"{100*r['orders']/chain[i-1]['orders']:.0f}%" if i else "—", money(r["rev"])] for i, r in enumerate(chain)]
spend_lbl = {"a<5": "<$5", "b5-10": "$5-10", "c10-20": "$10-20", "d20-50": "$20-50", "e50-100": "$50-100", "f100-200": "$100-200", "g200+": "$200+"}
sec_money = f"""<h2 id="s2">2. 钱从哪来：入口靠 $0.99，深档没人买</h2>
{verdict(f"首单 {100*first.get('直售连锁',0)/NPAY:.0f}% 是直售 $0.99；{100*small['u']/NPAY:.0f}% 的买家总花费 &lt;$5（只贡献 {100*small['rev']/TOT:.0f}%）；≥$100 的 {sum(r['u'] for r in big)} 人贡献 {100*sum(r['rev'] for r in big)/TOT:.0f}%。", "warn")}
<div class="tabs" data-g="m"><button class="on" data-t="a">收入结构</button><button data-t="b">花费分布</button><button data-t="c">直售连锁</button><button data-t="d">逐日</button></div>
<div class="pane" data-g="m" data-t="a">{table(["部分", "流水", "占比", "单数", "首单人数"], part_rows)}{small_c("通行证、成就礼包、直售连锁三分天下；锚点 + 宝箱 + 储蓄罐合计约 10%，宝箱 2108501 零销售。")}</div>
<div class="pane hide" data-g="m" data-t="b">{bars_svg([(spend_lbl[r['b']], r['u']) for r in spend], lambda v: f"{v:,}人")}{table(["花费段", "人数", "流水", "人均买几类包"], [[spend_lbl[r['b']], r['u'], money(r['rev']), r['avg_parts']] for r in spend])}{small_c("两头分布：一半人只花一个小包，30 个头部撑起近一半流水。")}</div>
<div class="pane hide" data-g="m" data-t="c">{table(["档位", "单数", "接上一档", "流水"], chain_rows, "每日刷新；7 天天天买的 11 人，只买过 1 天的 372 人（57%）。")}{small_c("$49.99 / $99.99 两档 7 天共 7 单，基本是摆设。")}</div>
<div class="pane hide" data-g="m" data-t="d">{bars_svg([(r['d'], r['rev']) for r in daily], money)}{small_c("首日 $3.0k 后掉到 $1.7k；10-02（成就礼包集中）与 10-04 最后一天（直售深档集中）两个尖。")}</div>"""

KEY = [13, 16, 17, 18, 19, 35, 36, 37, 39, 47, 48]
key_rows = []
for l in KEY:
    arr, u, loss, mid, med = lossrow[l]
    cls = ' class="hotc"' if loss >= 10 and u >= 15 else ""
    key_rows.append([f"<b>L{l}</b>", arr, u, f"<span{cls}>{loss:.0f}%</span>", mid, f"${med:.2f}", LV[l][0], esc(LV[l][1])])
sec_funnel = f"""<h2 id="s3">3. 付费玩家卡在哪：每次「单格消耗上调」都掉一截</h2>
{verdict("付费玩家（831 人）的卡点 = <b>L16~L19 连续四关各流失 11~13%</b>（单格 1→2）、<b>L36~L37</b>（3→4）、<b>L39 单关流失 20%</b>（94 铲只换冒险阅历）。八九成是<b>挖到一半铲子用完</b>——卡人的是这关要多少铲，而前后奖励没有大奖接住。", "bad")}
{reach_svg()}
<div class="note">付费玩家逐关到达率；虚线 = 单格消耗上调的关；红点 = 卡点。数据：数仓 ods_user_activity 逐格日志（每挖一格一条，带 levelId），精确到单关。</div>
{table(["关", "到达", "停在这", "本关流失", "挖到一半", "停者花费中位", "单格消耗", "这关奖励（没拿到）"], key_rows)}
{small_c(f"免费侧：不付费的 {pu[False]['u']:,} 人 7 天人均只拿到 {pu[False]['got_avg']:.0f} 把铲且全部用完 ⇒ 卡在 L7 附近，这是付费触发点（首付 73% 发生在 L9 以前），不建议加免费铲。")}"""

ach_rows = []
for r in qa["tiers"]:
    tag = "卡×%d" % r["card"] if r["card"] else ""
    c = r["conv_gpay"]; cls = ' class="goodc"' if c and c >= 6 else ""
    ach_rows.append([f"L{r['unlock']}", f"${r['price']}", f"{r['shovel']} 铲 {tag}", r["elig_gpay"], r["buyers"], f"<span{cls}>{c if c is not None else '—'}%</span>", money(r["rev"])])
sec_ach = f"""<h2 id="s4">4. 成就礼包：带卡档转化一致更好</h2>
{verdict("逐档转化呈 V 形：$1.99 6.4% → $9.99 3.8%（最弱，正贴 L16 墙）→ <b>L20 $19.99 带卡 8.8%（最高）</b> → $49.99 以上 2~4%；L70 以后三档无人到达。<b>带卡档每组都高于相邻不带卡档</b>（用户裁定：后续继续放卡）。", "ok")}
{table(["解锁关", "价格", "内容", "有资格的付费玩家", "买家", "转化", "流水"], ach_rows, "转化 = 买家 ÷（已通关到解锁关 且 W4 全游戏付过费的玩家）。L1 $99.99 带卡×15 为纪念卡方案甲有意设计（非错位）；L30 档实收 $49.99（备注列写 99.99 是旧值）。")}
{table(["对照组", "带卡档", "不带卡档"], [["L20 $19.99 vs L15 $9.99", "8.8%", "3.8%"], ["L25 $49.99（卡×6）vs L30 $49.99", "4.2%", "2.0%"], ["L35 $99.99（卡×15）vs L40 $99.99", "2.6%", "2.2%"]], "单组样本 5~35 人，但三组方向一致。")}
{small_c("买过成就礼包的 185 人里 66% 只买 1 档，买 ≥4 档 15 人。")}"""

card_rows = [[k, card[k][0], card[k][1]] for k in ["Lv1", "Lv2", "Lv3", "Lv4", "Lv5", "满级"]]
sec_card = f"""<h2 id="s5">5. 紫夜迷航纪念卡：拿卡人多、满级极少，留下后续转化空间</h2>
{verdict("7,775 人拿到卡、全部当场使用；付费玩家多停在 Lv2~3，满级只有 4 人（设计目标「约 $270 买满 4 档带卡礼包即满级」）。卡等级基本跟着关卡走（免费路径 L15=Lv2、L30=Lv3），<b>大量未满级玩家 = 该卡再次投放时的潜在买家</b>。", "ok")}
{table(["卡等级", "付费玩家", "不付费玩家"], card_rows, "满级 62 张 = 关卡 23 张 + 成就礼包 4 档 39 张。")}"""

sec_rank = f"""<h2 id="s6">6. 排行榜：前 20 拿走皮肤，21~100 名几乎没有吸引力</h2>
{verdict(f"挖孔付费里前 20 名占 {100*top20:.1f}%、前 100 名占 {100*top100:.1f}%；进前 20 门槛约 $126、进前 100 约 $20。前 20 送海妖皮「提亚马特·紫夜迷航」，<b>21~100 名只送加速</b>——中段大R 没有冲榜目标。", "warn")}"""

sec_done = f"""<h2 id="s7">7. 已落地</h2>
{table(["改动", "依据", "状态"], [["L16 / L36 / L39 通关奖励：驯养经验 / 冒险阅历 → 深海自选箱 ×1", "三关为付费玩家陡降节点（流失 11% / 15% / 20%），原奖励性价比最低；只改关键节点（用户定）", "MR !3078 已合 dev_festival"],
 ["9 个涨价关（L16/26/36/46/56/66/81/86/91）与下一关互换奖励 ⇒ 涨价那一关就领万能信物大包", "陡降全部贴着单格消耗上调；原节奏是涨价关给填充、下一关才给大包（用户定：信物挪到涨价关）", "MR !3089 → dev_festival，待合；本地导表通过"]])}"""

sec_path = f"""<h2 id="s8">8. 优化路径</h2>
{table(["优先级", "问题", "动作", "依据", "状态"], [
 ["<b>P0 ★</b>", "外显目标玩家看不见", "① <b>主界面把皮肤展示出来</b>（海妖皮立绘/形象常驻主界面），为腾位置可砍部分功能按钮", "皮肤是挖孔唯一的外显大奖，但 21~100 名、中段大R 没有被它吸引（超R ARPC $86 vs 开箱首轮 $336）", "✅ 用户定（最重要）；待出界面方案"],
 ["<b>P0</b>", "涨价关没有大奖接住", "② L16/L36/L39 换深海自选箱<br>③ 9 个涨价关与下一关互换 ⇒ 涨价关领万能信物大包", "付费玩家陡降全部贴着单格消耗上调；大包原本在涨价关的下一关", "② 已合 · ③ MR !3089 待合"],
 ["<b>P0</b>", "21~100 名 / 中段大R 没有冲榜目标", "④ 本服榜加一档<b>无行军特效版</b>海妖皮（本服前 3，门槛约 $100 ≈ L50）", "前 20 拿走 39.5% 流水，21~100 只送加速；本服第 1 名花费中位 $30", "✅ 用户定；需美术出无特效版 + 新道具配置"],
 ["P0", "中段没有看得见的外显", "⑤ L20 放海妖皮 7 天体验（54002）", "付费玩家到 L20 还有 45%", "待定"],
 ["<b>P0</b>", "成就礼包中低档转化弱", "⑥ 继续放卡；L15 $9.99 加卡（低档最弱、正贴 L16 墙）<br>⑦ L70/L80/L85 三档下移到可达区间（L50 以前）或删", "带卡档三组全胜（用户定继续放卡）；L70 以后无人到达", "放卡 ✅；加卡/下移待定"]])}"""

sec_fix = """<h2 id="s9">9. 回归过程中的订正</h2>
<ul class="fix"><li>成就礼包 $99.99 在第 1 关解锁：<b>有意设计</b>（纪念卡方案甲，带卡×15），不是配置错位；包名「通关≥25关」是旧名。</li>
<li>L30 成就档价格备注写 $99.99，实收 $49.99，与方案「$49.99 不带卡档 385 铲」一致。</li>
<li>早先用「通关奖励指纹」反推关卡（精度约 2 关），把 L35~37 合成了「L34~35」；已改用逐格日志精确到单关。</li></ul>"""

sec_app = f"""<h2 id="s10">口径附录</h2>
<ul class="fix"><li>窗口：周年 W4 09-28 08:00 → 10-05 08:00（北京），96 服；剔除测试号 2105947。</li>
<li>收入 = pay_price，pay_status=1 且 actual_charge&gt;0；挖孔包 = 锚点 13701-05 / 宝箱 2108501 / 直售连锁 208501-07 / 成就 208511-25 / 储蓄罐 208531-33 / 通行证 208561-62。</li>
<li>R 级 = 该期开始前一天快照（累充兜底）；付费率 / ARPC 分母 = 该期该 R 级全游戏付费人数。</li>
<li>逐关：ods_user_activity activity_type='19'（每挖一格一条，attribute1.levelId / stageComplete）；「停在 L」= 挖过的最高主线关。</li>
<li>排行名次：数仓无榜表，用铲子（8501001）消耗量排名代理；代理前 20 与 19 个皮肤获得者吻合。</li>
<li>脚本：本目录 细看\\q_dig.py / q_dig2.py / q_level_exact.py / q_ach.py / q_card.py；分R对比 整体回归\\compute_line_r.py；本页 细看\\gen_report.py。</li></ul>"""

CSS = """
:root{--bg:#f7f8fa;--card:#fff;--fg:#0f172a;--mut:#64748b;--line:#e2e8f0;--c1:#0ea5e9;--ok:#16a34a;--warn:#d97706;--bad:#dc2626;--okbg:#f0fdf4;--warnbg:#fffbeb;--badbg:#fef2f2;--blue:#eff6ff}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#0b1220;--card:#111a2e;--fg:#e2e8f0;--mut:#94a3b8;--line:#1e293b;--okbg:#052e16;--warnbg:#2a1a05;--badbg:#2a0a0a;--blue:#0c1d36}}
:root[data-theme="dark"]{--bg:#0b1220;--card:#111a2e;--fg:#e2e8f0;--mut:#94a3b8;--line:#1e293b;--okbg:#052e16;--warnbg:#2a1a05;--badbg:#2a0a0a;--blue:#0c1d36}
*{box-sizing:border-box}body{background:var(--bg);color:var(--fg);font:14px/1.65 -apple-system,"Microsoft YaHei","PingFang SC",sans-serif;margin:0;padding:24px 16px}
.wrap{max-width:980px;margin:auto}h1{font-size:22px;margin:0 0 4px}h2{font-size:17px;margin:34px 0 10px;padding-top:6px;border-top:1px solid var(--line)}
.sub{color:var(--mut);font-size:12px}.one{background:var(--card);border:1px solid var(--line);border-left:4px solid var(--c1);border-radius:8px;padding:12px 16px;margin:14px 0;font-size:15px}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:10px;margin:14px 0}.kpi{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:10px 14px}
.kpi .k{color:var(--mut);font-size:12px}.kpi .v{font-size:22px;font-weight:700}.kpi .s{color:var(--mut);font-size:12px}
.vd{border-radius:8px;padding:10px 14px;margin:8px 0;border:1px solid var(--line)}.vd.ok{background:var(--okbg)}.vd.warn{background:var(--warnbg)}.vd.bad{background:var(--badbg)}
.sc{background:var(--blue);border-radius:6px;padding:8px 12px;margin:6px 0 4px;font-size:13px}
.tw{overflow-x:auto;margin:8px 0}table{border-collapse:collapse;width:100%;font-size:13px;background:var(--card)}th,td{border-bottom:1px solid var(--line);padding:6px 8px;text-align:right;white-space:nowrap}
th:first-child,td:first-child{text-align:left}td:last-child{white-space:normal}th{color:var(--mut);font-weight:600}
.note{color:var(--mut);font-size:12px;margin:2px 0 6px}.ch{width:100%;height:auto;background:var(--card);border:1px solid var(--line);border-radius:8px}
.g{stroke:var(--line)}.ax{fill:var(--mut);font-size:11px}.ax2{fill:var(--mut);font-size:10px}.cost{stroke:var(--mut);stroke-dasharray:3 3;opacity:.5}.hot{fill:var(--bad)}
.hotc{color:var(--bad);font-weight:700}.goodc{color:var(--ok);font-weight:700}
.tabs{display:flex;gap:6px;flex-wrap:wrap;margin:8px 0}.tabs button{border:1px solid var(--line);background:var(--card);color:var(--fg);border-radius:999px;padding:4px 12px;font-size:12px;cursor:pointer}
.tabs button.on{background:var(--c1);color:#fff;border-color:var(--c1)}.hide{display:none}
.toc{font-size:13px;color:var(--mut)}.toc a{color:var(--c1);text-decoration:none;margin-right:10px}ul.fix{padding-left:20px}ul.fix li{margin:4px 0}
#s8 + .tw td{white-space:normal}
"""
JS = """document.querySelectorAll('.tabs').forEach(t=>t.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;const g=t.dataset.g;
t.querySelectorAll('button').forEach(x=>x.classList.toggle('on',x===b));document.querySelectorAll('.pane[data-g="'+g+'"]').forEach(p=>p.classList.toggle('hide',p.dataset.t!==b.dataset.t));}));"""

html = f"""<!doctype html><html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>挖孔优化路径</title><style>{CSS}</style></head><body><div class="wrap">
<h1>X3 周年庆 · 挖孔（海底探秘）回归与优化路径</h1>
<div class="sub">周年 W4 09-28~10-05 · 96 服 · 数据截至 2026-10-08</div>
<div class="one"><b>一句话：</b>挖孔把付费面铺开了（付费率 38%，全节单期最高），但没拉出深度（ARPPU $20、超R ARPC 只有开箱首轮的 1/4）。付费玩家每到「单格消耗上调」就掉一截，且前后没有大奖接住；下次开挖孔，重点是<b>主界面把皮肤展示出来 + 涨价关放大奖 + 本服榜加无特效版皮肤给中段大R 一个目标 + 成就礼包继续带卡</b>。</div>
{kpi}
<div class="toc"><a href="#s1">定位</a><a href="#s2">钱从哪来</a><a href="#s3">卡点</a><a href="#s4">成就礼包</a><a href="#s5">纪念卡</a><a href="#s6">排行榜</a><a href="#s7">已落地</a><a href="#s8">优化路径</a><a href="#s9">订正</a><a href="#s10">口径</a></div>
{sec_pos}{sec_money}{sec_funnel}{sec_ach}{sec_card}{sec_rank}{sec_done}{sec_path}{sec_fix}{sec_app}
</div><script>{JS}</script></body></html>"""
out = os.path.join(UP, "X3周年庆_挖孔回归与优化路径.html")
open(out, "w", encoding="utf-8").write(html)
print("ok", out, f"TOT={TOT:.0f} NPAY={NPAY} top20={top20:.3f} top100={top100:.3f}")
