r"""周年庆整体回归 → 优化路径 汇报页（不含挖孔，挖孔另见 ..\X3_周年庆_挖孔分R_20261008\X3周年庆_挖孔回归与优化路径.html）。
只读同目录 gt.json / line_r.json（已审计的 ground truth）；模块盘子数字取自 FINAL 报告结论表（gen.py 渲染、audit.py PASS）。
跑法：python gen_overall_path.py → 同目录 X3周年庆_整体优化路径.html"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
g = json.load(open(os.path.join(HERE, "gt.json"), encoding="utf-8"))
lr = json.load(open(os.path.join(HERE, "line_r.json"), encoding="utf-8"))["cases"]

AF = g["arpc_final"]["第一批 96 服"]; AFC = g["arpc_final"]["两节日交集服"]
CW = g["crowd2w"]; FIT = g["arpc_trend"]["fits"]["马戏后 3 周"]; GR = g["gacha_runs"]
nfk = [k for k in CW if k != "★节日包"]
nonfest_diff = sum(CW[k]["diff"] for k in nfk)

def money(v): return f"${v:,.0f}" if abs(v) >= 100 else f"${v:,.1f}"
def table(head, rows, note=""):
    h = "".join(f"<th>{x}</th>" for x in head); b = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f'<div class="tw"><table><tr>{h}</tr>{b}</table></div>' + (f'<div class="note">{note}</div>' if note else "")
def vd(t, c): return f'<div class="vd {c}">{t}</div>'
def sc(t): return f'<div class="sc">{t}</div>'

W, H, PL, PR, PT, PB = 860, 260, 46, 14, 14, 34
def arpc_svg():
    wk = [(f"马戏 W{x['w']}", x) for x in AF["马戏"]["weeks"]] + [(f"周年 W{x['w']}", x) for x in AF["周年"]["weeks"]] +          [("节后 10-02 周", {"arpc": FIT["segs"][4]["act"]})]
    mx = 120; n = len(wk); bw = (W - PL - PR) / n; ph = H - PT - PB; s = [f'<svg viewBox="0 0 {W} {H}" class="ch" role="img" aria-label="ARPC 周走势（非节日 + 节日叠加）">']
    for p in (0, 40, 80, 120):
        y = PT + (1 - p / mx) * ph; s.append(f'<line x1="{PL}" x2="{W-PR}" y1="{y:.1f}" y2="{y:.1f}" class="g"/><text x="{PL-6}" y="{y+4:.1f}" class="ax" text-anchor="end">${p}</text>')
    for i, (k, d) in enumerate(wk):
        x = PL + i * bw + bw * .2; w = bw * .6; tot = d["arpc"]; th = ph * tot / mx; top = H - PB - th
        if "fest" in d:
            nh = ph * d["nonfest"] / mx; fh = th - nh
            s.append(f'<rect x="{x:.1f}" y="{H-PB-nh:.1f}" width="{w:.1f}" height="{nh:.1f}" fill="var(--mut)" opacity=".45"/>')
            s.append(f'<rect x="{x:.1f}" y="{top:.1f}" width="{w:.1f}" height="{fh:.1f}" fill="var(--c1)" rx="3"/>')
            if fh > 14: s.append(f'<text x="{x+w/2:.1f}" y="{top+fh/2+4:.1f}" class="ax" text-anchor="middle" style="fill:#fff">${d["fest"]:.0f}</text>')
        else:
            s.append(f'<rect x="{x:.1f}" y="{top:.1f}" width="{w:.1f}" height="{th:.1f}" fill="var(--bad)" rx="3"/>')
        s.append(f'<text x="{x+w/2:.1f}" y="{top-4:.1f}" class="ax" text-anchor="middle">${tot:.1f}</text><text x="{x+w/2:.1f}" y="{H-12}" class="ax" text-anchor="middle">{k}</text>')
    s.append(f'<rect x="{W-PR-250}" y="2" width="10" height="10" fill="var(--c1)"/><text x="{W-PR-236}" y="11" class="ax">节日 ARPC</text>'
             f'<rect x="{W-PR-170}" y="2" width="10" height="10" fill="var(--mut)" opacity=".45"/><text x="{W-PR-156}" y="11" class="ax">非节日 ARPC</text>'
             f'<rect x="{W-PR-80}" y="2" width="10" height="10" fill="var(--bad)"/><text x="{W-PR-66}" y="11" class="ax">节后（未拆）</text>')
    return "".join(s) + "</svg>"

def lrow(c, rb): return next(r for r in lr[c]["rows"] if r["rb"] == rb)
CASES = ["开箱首轮", "弹珠", "开箱复开"]; DAYS = {"开箱首轮": 10}
def cell(c, rb):
    r = lrow(c, rb); return f"{100*r['buyers']/r['payers']:.0f}% / {money(r['rev']/r['buyers'] if r['buyers'] else 0)} / {money(r['rev']/r['payers']*7/DAYS.get(c,7))}"
form_rows = [[rb] + [cell(c, rb) for c in CASES] for rb in ["超R", "大R", "中R", "小R"]] + [["<b>合计</b>"] + [f"<b>{cell(c, None)}</b>" for c in CASES]]

kpi = f"""<div class="kpis">
<div class="kpi"><div class="k">🔒 节日期 ARPC vs 上次节日（马戏）</div><div class="v">{AF['lift']['arpc']*100:+.1f}%</div><div class="s">${AF['马戏']['arpc']:.1f} → ${AF['周年']['arpc']:.1f}（第一批 96 服）· 62 共同服 {AFC['lift']['arpc']*100:+.1f}%</div></div>
<div class="kpi"><div class="k">节日流水 / 占大盘</div><div class="v">$294.2k · 29.7%</div><div class="s">31 天 · 9 月目标 30%</div></div>
<div class="kpi"><div class="k">英雄养成线挤压（每付费玩家每周，对比节前两周）</div><div class="v">{CW['英雄系']['diff']:+.1f}</div><div class="s">${CW['英雄系']['pre']:.1f} → ${CW['英雄系']['fest']:.1f}（英雄线自身也在衰减）</div></div>
<div class="kpi"><div class="k">ARPC 走势（vs 节前趋势）</div><div class="v">W3 起掉头</div><div class="s">{' / '.join(f"{x['diff']*100:+.0f}%" for x in FIT['segs'][:4])} · 节后 {FIT['segs'][4]['diff']*100:+.0f}%</div></div>
</div>"""

crowd_rows = [[k, f"${CW[k]['pre']:.1f}", f"${CW[k]['fest']:.1f}", f"<b>{CW[k]['diff']:+.1f}</b>"] for k in sorted(nfk, key=lambda k: CW[k]["diff"])[:6]]

sec1 = f"""<h2 id="s1">1. 结果：ARPC 比马戏高 {AF['lift']['arpc']*100:.0f}%，但后半程掉头</h2>
{vd(f"🔒 最终核对标准（节日期 ARPC vs 上次节日）：周年 <b>${AF['周年']['arpc']:.1f}</b> vs 马戏 ${AF['马戏']['arpc']:.1f}，<b>{AF['lift']['arpc']*100:+.1f}%</b>。前两周 ${AF['周年']['weeks'][0]['arpc']:.0f} / ${AF['周年']['weeks'][1]['arpc']:.0f}，W3 起掉到 ${AF['周年']['weeks'][2]['arpc']:.0f} / ${AF['周年']['weeks'][3]['arpc']:.0f}；对照节前自然趋势，W3 起首次跑输（{FIT['segs'][2]['diff']*100:+.0f}% / {FIT['segs'][3]['diff']*100:+.0f}%），节后 {FIT['segs'][4]['diff']*100:+.0f}%。", "warn")}
{arpc_svg()}
<div class="note">ARPC = 每周流水 ÷ 每周去重付费人数，各自 D0 起每 7 天切；第一批 96 服。柱子 = 非节日 ARPC（底）+ 节日 ARPC（上叠，节日包流水 ÷ 同一批付费人数），两段相加 = 总 ARPC；节日 ARPC 周年平均 ${AF["周年"]["fest"]:.1f} vs 马戏 ${AF["马戏"]["fest"]:.1f}，非节日 ${AF["周年"]["nonfest"]:.1f} vs ${AF["马戏"]["nonfest"]:.1f}。节后一周待 10-15 前后复核。</div>
{sc("大盘流水在掉主要是 DAU 掉（导量回落，约 -7%/周），节日把 ARPU 抬了 9~18%（来自 ARPPU）；节后付费率断崖 -22~25%，待复核。")}"""

sec2 = f"""<h2 id="s2">2. 问题：英雄养成线被挤压</h2>
{vd(f"对比节前两周，每付费玩家每周在<b>英雄养成（英雄系）</b>上少花 <b>${-CW['英雄系']['diff']:.1f}</b>（${CW['英雄系']['pre']:.1f} → ${CW['英雄系']['fest']:.1f}）。英雄线本身也在衰减，这个差额不全是节日挤的；但节日奖励里大量万能传奇信物与英雄养成重叠，是要优先处理的部分。英雄皮肤 {CW['英雄皮肤']['diff']:+.1f} 属于节日外显的正常挤压。", "bad")}
{table(["大类（非节日包）", "节前两周", "周年四周平均", "差额（每人每周）", "判断"], [[k + ("（重点）" if k == "英雄系" else ""), f"${CW[k]['pre']:.1f}", f"${CW[k]['fest']:.1f}", f"<b>{CW[k]['diff']:+.1f}</b>", {"英雄系": "主要关注：与节日信物投放重叠", "英雄皮肤": "正常挤压（节日外显替代）", "海妖": "节前基线偏高（斯库拉 08-20 上新）", "相册": "节前基线偏高（节前活动）"}.get(k, "")] for k in sorted(nfk, key=lambda k: CW[k]["diff"])[:6]], "第一批 96 服；每类只算非节日包；÷ 每周去重付费人数。")}"""

sec3 = f"""<h2 id="s3">3. 各玩法表现</h2>
{vd("开箱首轮 + 大富翁是支柱；开箱复开、扭蛋复开衰减明显；寻宝没卖动。", "warn")}
{table(["玩法", "流水", "判断"], [
 ["开箱首轮（凌霜，10 天）", "$79.0k", "✅ 头部深度玩法：超R 付费率 84%、ARPPU $574"],
 ["开箱复开（柳柳，7 天）", "$24.4k", "⚠️ 每服每天 -56%；两池同为「周年宴会正装」，钥匙 / 档位 1:1 照搬，传说档是 2025 旧皮复刻"],
 ["大富翁（四期常驻）", "$25.8k / 22.1k / 24.5k / 23.7k", "✅ 四期盘子不掉；W3 起骰子供给被砍（人均 88→90→55→25）"],
 ["弹珠 + 星光 BP（W2）", "$16.3k", "部分达到：各 R 级居中"],
 ["扭蛋（W2 / W4）", "约 $3.5k / $2.4k（两次合计 $5.8k，含常驻券包）", f"❌ 首次（马戏）后衰减快：同 62 服同 7 天付费玩家 ARPU ${GR[0]['rev']/GR[0]['payers']:.2f} → ${GR[1]['rev']/GR[1]['payers']:.2f} → ${GR[2]['rev']/GR[2]['payers']:.2f}；转化只发生在攒满 300 币那档"],
 ["寻宝（外圈内圈）", "$1.3k", "❌ 只有 $4.99 首档在卖；主城皮放寻宝线不带付费"],
 ["货架（皮肤直售 / 每日 / 周卡）", "$24.2k / $17.5k", "部分达到；W4 按设计换周卡"]],
 "盘子数字取自整体回归 FINAL 报告（各模块自身窗口，96 服）。")}
<div class="note" style="margin-top:10px">开箱 / 弹珠分 R 级（付费率 / ARPPU / 模块 ARPC；模块 ARPC = 玩法流水 ÷ 该期该 R 级付费人数，开箱首轮折 7 天）：</div>
{table(["R 级"] + CASES, form_rows)}
{sc("开箱复开：大R 付费率 63%→30%、中R 33%→11%，超R ARPC $336→$207。回购的头部全游戏花费没掉，钱回到了非节日消费，对这一期开箱的投入意愿明显下降。历届换英雄、换主题的相邻开箱也会掉（情人节→春节每服每天同样 -56%），冲大奖的玩法不宜原样复开。")}"""

sec4 = """<h2 id="s4">4. 已落地 / 已拍板</h2>""" + table(["事项", "内容", "状态"], [
 ["英雄养成 ROI 平衡（原则）", "节日模块英雄养成产出锚在货架价 80%（≤0.4 个万能信物 / $）；纯砍，不替换", "✅ 用户定"],
 ["大富翁阶段奖", "8 档万能信物改单调阶梯 2/2/3/3/4/5/5/6，全通 65→30（万圣克隆即继承）", "✅ MR !3067 已合 dev_festival"],
 ["主城皮肤投放", "不再放寻宝线（不带付费），改为预购礼包直接获取", "✅ 用户定"],
 ["10 月投放清单", "主城皮套装改行军皮肤套装；外圈内圈形式空出", "✅ 用户定"]])

sec5 = """<h2 id="s5">5. 优化路径（万圣起）</h2>""" + table(["优先级", "问题", "动作", "依据", "状态"], [
 ["<b>P0</b>", "英雄养成线被挤压（每人每周 -$8.9）", "① 继续 ROI 平衡：大富翁罗盘按周年 W3/W4 砍后量配；福箱榜奖、集市英雄兑换位、付费包直给的万能信物按锚线砍（随万圣表一起配；周年累充 / 每日充值任务不送信物；节日通行证付费轨仅 0.10~0.15 个/$、主要走免费轨，不砍）", "英雄系是需要处理的挤压；节日信物 0.61 个/$ 高于锚线", "大富翁已做；其余待配"],
 ["<b>P0</b>", "开箱复开衰减（每服每天 -56%）", "② <b>英雄皮肤主题调整</b>：同一主题下用不同的设计元素做区分（不再两池都是同款宴会正装）；传说档不再用旧皮复刻；至尊档加新的展示内容：<b>宣传 CG</b>（阿迪娜 vs 夜玫瑰双人对峙，一支同时宣传两款）+ <b>获取 CG</b>（每款 5s，获得瞬间播放）<br>③ <b>投放形式调整</b>：两个大奖不再用同一玩法跑两次，第二个大奖改用弹珠投放", "③ 冲大奖的玩法复开必掉：历届换英雄换主题的相邻开箱同样会掉（情人节→春节 -56%、世界杯→马戏 Top20 只花上期 27%）⇒ 要换玩法<br>② 池 2 与池 1 同为宴会正装、钥匙 / 档位 1:1、传说档是旧皮复刻，开满 5000 次的人 48 → 13；周年两池除了皮肤本身没有新的展示内容 ⇒ 区分度要靠设计元素 + 新 CG / 获取动画", "✅ 用户定；万圣 = W1 弹珠阿迪娜 + W3 福箱夜玫瑰（猎魔人 vs 吸血鬼，10-09 定），两个大奖不同英雄、不同玩法"],
 ["<b>P0</b>", "主城皮肤放寻宝线不带付费", "④ <b>主城皮肤投放改为预购礼包形式</b>（预购直购奖励直接获取，不再放寻宝线）", "寻宝只卖了 $1.3k（只有 $4.99 首档在卖），主城皮没起到拉付费作用", "✅ 用户定"],
 ["<b>P0</b>", "扭蛋首次后衰减快", "⑤ 万圣只开一次、换新奖池<br>⑥ 普通抽奖时弹窗推高级抽奖券（「这次用高级抽奖有机会获得 XXX」）", "第二次付费玩家 ARPU -44%，第三次 -62%；转化只在攒满 300 币那档", "⑥ 用户先在本地体验再定"]])

CSS = open(os.path.join(HERE, "..", "X3_周年庆_挖孔分R_20261008", "细看", "gen_report.py"), encoding="utf-8").read().split('CSS = """', 1)[1].split('"""', 1)[0]
html = f"""<!doctype html><html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>周年整体优化路径</title><style>{CSS} .tw td{{white-space:normal}}</style></head><body><div class="wrap">
<h1>X3 周年庆 · 整体回归与优化路径（不含挖孔）</h1>
<div class="sub">周年 09-04 ~ 10-05 · 第一批 96 服 · 数据截至 2026-10-08 · 挖孔另见《挖孔回归与优化路径》</div>
<div class="one"><b>一句话：</b>周年节日期 ARPC 比马戏高 <b>{AF['lift']['arpc']*100:.1f}%</b>、流水占大盘 29.7%，但英雄养成线每付费玩家每周少花 ${-CW['英雄系']['diff']:.1f}，且 W3 起 ARPC 跑输趋势。万圣的优化路径 = <b>压节日英雄养成 ROI 减少对英雄线的挤压 + 开箱复开改为「皮肤同主题换设计元素 + 新宣传 CG / 获取动画 + 第二个大奖改用弹珠投放」 + 扭蛋只开一次换新奖池 + 主城皮肤改预购礼包投放</b>。</div>
{kpi}
<div class="toc"><a href="#s1">结果</a><a href="#s2">问题</a><a href="#s3">各玩法</a><a href="#s4">已落地</a><a href="#s5">优化路径</a><a href="#s6">口径</a></div>
{sec1}{sec2}{sec3}{sec4}{sec5}
<h2 id="s6">口径附录</h2><ul class="fix">
<li>服段：第一批 96 服（补批服未开完不看）；周年窗口 09-04 08:00 → 10-05 08:00（北京）。</li>
<li>收入 = pay_price，pay_status=1 且 actual_charge&gt;0（剔除测试号 2105947 零实付单）。</li>
<li>ARPC = 每周流水 ÷ 每周去重付费人数；最终核对 = 本次节日期各周平均 vs 上次节日（马戏）各周平均，同服段。</li>
<li>挤压（只报数量，不推比例）= 非节日包按 dim_iap 大类，每付费玩家每周，周年四周平均 vs 节前两周（08-21 ~ 09-04）。</li>
<li>明细与全部脚本：同目录 X3周年庆整体回归_FINAL.html / README.md；本页由 gen_overall_path.py 生成。</li></ul>
</div></body></html>"""
out = os.path.join(HERE, "X3周年庆_整体优化路径.html")
open(out, "w", encoding="utf-8").write(html)
print("ok", out)
