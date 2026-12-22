# -*- coding: utf-8 -*-
"""生成 收藏卡_英雄主题内容规划_20261201.html（单文件，图片 base64 内嵌）。
数据：_matrix.json（build_asset_matrix.py）+ _sim_result.json（breadth_box_sim_30.py）+ ../img/（make_samples.py）。
用法：python -X utf8 build_html.py
"""
import base64, json, os, html
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); IMG = os.path.join(ROOT, "img")
def b64(n): return "data:image/jpeg;base64," + base64.b64encode(open(os.path.join(IMG, n), "rb").read()).decode()
M = {r["英雄ID"]: r for r in json.load(open(os.path.join(HERE, "_matrix.json"), encoding="utf-8"))}
SIM = json.load(open(os.path.join(HERE, "_sim_result.json"), encoding="utf-8"))
SOL = {"1": "猎人", "2": "射手", "3": "斗士"}
e = html.escape

PICK = [  # id, 推荐理由, 稀有服装来源, 传说私密向, 期(2×15)
 (1017, "圣诞主推（福箱至尊·圣夜狂猎女王）；付费拥有第 1", "复用 霜银 101706（定稿 2D 已有）", "—（圣诞私密皮在做，未上线不用）", "第1期"),
 (1040, "圣诞主推（打飞艇至尊·永冬女神）", "复用 冬日公主 104006（定稿 2D 已有）", "—", "第1期"),
 (1030, "唯一往期圣诞皮（糖杖小红帽），圣诞阶梯返场", "复用 糖杖小红帽 103001", "—", "第1期"),
 (1043, "付费拥有第 4；至尊+三层互动；纪念卡 90 带动态", "复用 圣诞染色稿「圣夜松翠」", "—", "第1期"),
 (1042, "有已上线私密皮+至尊互动；纪念卡 93 带动态", "复用 圣诞染色稿「圣夜绯绒」", "✔ 参照 104204 玫瑰私语尺度", "第1期"),
 (1047, "有已上线私密皮+至尊 QTE 四语；黑五主推", "新画圣诞服装", "✔ 参照 104704 月下私语尺度", "第2期"),
 (1044, "有已上线私密皮+至尊 QTE", "新画圣诞服装", "备选（104405）", "第2期"),
 (1022, "付费拥有第 3；有已上线私密皮+至尊互动", "新画（可参考冬装 102201 战斧女王）", "✔ 参照 102205 午夜猎痕尺度", "第2期"),
 (1014, "至尊+三层互动；纪念卡 87 带动态", "新画圣诞服装", "—", "第2期"),
 (1036, "付费拥有第 5；传说互动；黑金染色刚卖出人气", "新画圣诞服装", "—", "第2期"),
]
ALT = [(1034, "付费拥有第 2、互动+动态卡都有；落选只因皮肤货架已挤、和圣诞题材无关"),
       (1045, "圣诞染色候选「霜夜星穹」；拥有偏低（1,864）"),
       (1009, "拥有 2,114，但资产最少（无互动无纪念卡），只适合普通/稀有")]


def hero_rows():
    out = []
    for hid, why, rare, priv, per in PICK:
        r = M[hid]
        out.append(f'<tr><td><img class="hd" src="{b64(f"head_{hid}.jpg")}" alt=""></td><td><b>{e(r["英雄"])}</b><br><small>{hid} · {SOL.get(r["兵种"], "")}</small></td>'
                   f'<td class="n">{r["拥有人数(付费)"]:,}</td><td>{e(why)}</td><td>{e(rare)}</td><td>{e(priv)}</td><td>{per}</td></tr>')
    return "\n".join(out)


def alt_html():
    return "<br>".join(f'{e(M[a]["英雄"])}（{a}，付费拥有 {M[a]["拥有人数(付费)"]:,}）：{e(w)}' for a, w in ALT)


def matrix_rows():
    picks = [p[0] for p in PICK]
    out = []
    for hid in picks + [a[0] for a in ALT]:
        r = M[hid]; tag = "推荐" if hid in picks else "备选"
        def c(k):
            v = r[k]; return e(v) if v else '<span class="no">无</span>'
        out.append(f'<tr><td><b>{e(r["英雄"])}</b> <small>{tag}</small></td><td class="n">{r["拥有人数(付费)"]:,}</td><td>{e(r["原皮立绘"])}</td>'
                   f'<td>{c("圣诞/冬季皮")}</td><td>{c("私密皮")}</td><td>{c("至尊皮")}</td><td>{c("带三层互动视频的皮(共饮/耳语/亲昵)")}</td>'
                   f'<td class="n">{r["SBS/入场视频皮数"]}</td><td>{c("已出纪念卡(新版卡面)")}</td></tr>')
    return "\n".join(out)


def sim_rows():
    out = []
    for o in SIM:
        star = "⭐" in o["name"]
        cells = "".join(f'<td class="n">${o[s]["med"]:,} / ${o[s]["p75"]:,}</td>' for s in ("L2", "L3", "L4", "MIX"))
        out.append(f'<tr class="{"hl" if star else ""}"><td>{e(o["name"])}</td><td class="n">{o["free_only"]:.0%}<br><small>平均 {o["free_avg_own"]} 张</small></td>{cells}'
                   f'<td class="n">{o["loop"]["L1"]} / {o["loop"]["L2"]}</td></tr>')
    return "\n".join(out)


CARDS = [("t1_normal_samira.jpg", "普通 ×10", "原皮立绘 + 圣诞场景。立绘本身是透明 PNG，只做背景和光影。"),
         ("t2_rare_samira.jpg", "稀有 ×10", "圣诞主题服装静态卡。5 位复用现成圣诞皮/染色稿，5 位新画。"),
         ("t3_legend_samira.jpg", "传说 ×10", "同服装，换加强场景 + 3 秒循环动态（680×1024 H.264，同现役纪念卡）。"),
         ("t3_legend_ref_samira_t3.jpg", "参考：现役纪念卡", "samira_t3 face1，现役带 3 秒动态的卡面质感。"),
         ("t3_private_nightrose.jpg", "传说·私密向 ×3（含在 10 张里）", "尺度不超过已上线私密皮。示例用万圣已上线的 104204。"),
         ("top20_private_adina.jpg", "TOP20 特卡", "私密向动态卡；可选英雄 = 有已上线私密皮的 4 位。示例用 102205。"),
         ("top3_video_nightrose.jpg", "TOP3 特卡", "6~8 秒小视频，至尊互动简化版：2 拍肢体交互，无台词无 QTE。示例为现役 104203 亲昵互动帧。")]


def card_html():
    return "\n".join(f'<figure class="cd"><img src="{b64(f)}" alt="{e(t)}"><figcaption><b>{e(t)}</b><span>{e(d)}</span></figcaption></figure>' for f, t, d in CARDS)


CSS = """
:root{--bg:#f6f5f2;--fg:#1d1d1f;--mut:#6b6b70;--card:#fff;--line:#e3e1dc;--acc:#b3261e;--acc2:#1f6f4a;--hl:#fff6dc}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#15161a;--fg:#ececef;--mut:#9a9aa3;--card:#1f2026;--line:#33343c;--acc:#ff7a6e;--acc2:#5fd39c;--hl:#3a3220}}
:root[data-theme="dark"]{--bg:#15161a;--fg:#ececef;--mut:#9a9aa3;--card:#1f2026;--line:#33343c;--acc:#ff7a6e;--acc2:#5fd39c;--hl:#3a3220}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:15px/1.65 -apple-system,"PingFang SC","Microsoft YaHei",sans-serif}
main{max-width:1180px;margin:0 auto;padding:28px 16px 80px}h1{font-size:26px;margin:0 0 4px}h2{font-size:19px;margin:38px 0 10px;padding-top:10px;border-top:1px solid var(--line)}
.sub{color:var(--mut);margin:0 0 14px}.box{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px 16px;margin:10px 0}
.tl{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:10px}.tl .box{margin:0}.tl b{color:var(--acc)}
.scroll{overflow-x:auto;-webkit-overflow-scrolling:touch}table{border-collapse:collapse;width:100%;font-size:13.5px;background:var(--card)}
th,td{border-bottom:1px solid var(--line);padding:7px 8px;text-align:left;vertical-align:top}th{background:var(--bg);font-weight:600;white-space:nowrap}
td.n{text-align:right;white-space:nowrap;font-variant-numeric:tabular-nums}tr.hl td{background:var(--hl)}.no{color:var(--mut)}small{color:var(--mut)}
img.hd{width:52px;height:52px;border-radius:8px;display:block}.cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(170px,1fr));gap:12px}
figure.cd{margin:0;background:var(--card);border:1px solid var(--line);border-radius:10px;overflow:hidden}figure.cd img{width:100%;display:block}
figure.cd figcaption{padding:8px 10px;font-size:13px}figure.cd figcaption span{display:block;color:var(--mut)}
ol.q li{margin:8px 0}.pick{color:var(--acc2);font-weight:600}.warn{color:var(--acc)}code{font-size:12.5px}
"""


def page():
    return f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>收藏卡英雄主题规划</title><style>{CSS}</style></head><body><main>
<h1>收藏卡 · 英雄主题内容规划</h1><p class="sub">2026-12-01 · 圣诞收藏卡（球星卡化）· 依据用户 12-01 原话：10 英雄 × 普通/稀有/传说 + TOP20 私密向动态 + TOP3 至尊互动小视频 · 只读规划，没有生成图或视频</p>

<div class="tl">
<div class="box"><b>10 位英雄</b><br>赛米拉、爱莉希雅、弗莱彻、凌霜、夜玫瑰、艾琳娜、星璃、阿迪娜、柳柳、哈妮。圣诞主推 3 位全在；有已上线私密皮的 4 位全在。</div>
<div class="box"><b>推荐分两期，每期 15 张</b><br>12-09 第 2 包：5 位英雄，稀有服装全部可复用，约 41 小时美术。1 月：另 5 位英雄 + TOP20 + TOP3，约 100 小时。</div>
<div class="box"><b>私密向 3 张，含在传说 10 张里</b><br>审核服 9998 现有白名单会自动换成替身卡面；新界面也必须走这个开关。日本「集齐奖励」要法务先看。</div>
<div class="box"><b>数值：要同档去重，盒子降价</b><br>30 张不改盒子：集齐中位要 $2,300 以上。加「付费盒同稀有度优先出没有的卡」并降价后，只买珍藏盒 P75 $299，和 12 张版 $280 持平，中位多约 $75。</div>
</div>

<h2>① 10 英雄候选（推荐）</h2>
<p class="sub">「付费拥有」= 近 30 天登录且拥有该英雄的付费玩家（hero_ownership 10-14）。俱乐部互动次数、单皮销量没有重新取数。</p>
<div class="scroll"><table><tr><th></th><th>英雄</th><th>付费拥有</th><th>为什么选</th><th>稀有·圣诞服装来源</th><th>传说·私密向</th><th>2×15 分期</th></tr>
{hero_rows()}</table></div>
<div class="box"><b>备选 3 位</b><br>{alt_html()}</div>

<h2>② 英雄 × 资产矩阵（origin/dev_festival 实查）</h2>
<p class="sub">完整 56 位英雄见同目录 csv。「三层互动」= 俱乐部共饮/耳语/亲昵视频，是 TOP3 小视频的素材来源。</p>
<div class="scroll"><table><tr><th>英雄</th><th>付费拥有</th><th>原皮立绘</th><th>圣诞/冬季皮</th><th>私密皮</th><th>至尊皮</th><th>三层互动</th><th>SBS 皮数</th><th>已出纪念卡</th></tr>
{matrix_rows()}</table></div>

<h2>③ 每档示例（拼的示意，不是成品）</h2>
<p class="sub">普通、稀有、传说只换了背景色块；私密向、TOP20、TOP3 只用了已上线的私密皮和至尊互动画面。</p>
<div class="cards">{card_html()}</div>

<h2>④ 每档美术工作量</h2>
<div class="scroll"><table><tr><th>档</th><th>复用</th><th>新做</th><th>单张</th><th>合计</th><th>x3-media 可行性</th></tr>
<tr><td>普通 ×10</td><td>原皮立绘（透明 PNG，不用抠图）</td><td>圣诞场景背景 + 光影统一 + 套框</td><td class="n">1.5h</td><td class="n">15h</td><td>高：生背景 + 合成，GRFal 常规能力</td></tr>
<tr><td>稀有 ×10</td><td>5 位用现成圣诞服装（赛米拉、爱莉希雅、弗莱彻的圣诞皮，凌霜、夜玫瑰的染色稿）</td><td>新姿势（纪念卡不许照搬皮肤立绘）；另 5 位新画服装</td><td class="n">复用 2.5h<br>新画 4h</td><td class="n">32.5h</td><td>中高：GPT 改图，脸一致性要两轮审</td></tr>
<tr><td>传说 ×10</td><td>稀有那张的人物和服装</td><td>加强场景 + Seedance 3 秒循环（首尾帧锁同一张）</td><td class="n">4h</td><td class="n">40h</td><td>高：现役纪念卡动态就是这样做的</td></tr>
<tr><td>其中私密向 ×3</td><td>已上线私密皮作尺度参照</td><td>多一轮合规审；保守版直接用该英雄的稀有卡面，不另画</td><td class="n">+1h</td><td class="n">3h</td><td class="warn">中：文生图可能拒，改用已上线私密皮做图生图</td></tr>
<tr><td>TOP20</td><td>4 位已上线私密皮</td><td>私密向静态 + 动态 + 专属框</td><td class="n">6h</td><td class="n">30h（5 款）</td><td>中：同上</td></tr>
<tr><td>TOP3</td><td>圣诞双至尊（101707、104007）+ 艾琳娜 104703 的互动首帧</td><td>6~8 秒，2 拍肢体交互，无台词、无 QTE、单语种</td><td class="n">7h</td><td class="n">21h（3 款）</td><td>中高：Seedance 2.5 锁首帧；不出声，避开 GRFal 拦吻类词。保底方案：剪现成亲昵视频，1.5h/条</td></tr>
<tr class="hl"><td colspan="4"><b>合计</b></td><td class="n"><b>≈ 141h ≈ 18 人天</b></td><td></td></tr>
</table></div>
<div class="box"><b>拆法（推荐 2×15）</b><br>
<b>12-09 第 2 包</b>：第 1 期 = 赛米拉、爱莉希雅、弗莱彻、凌霜、夜玫瑰 × 3 档 = 15 张，含夜玫瑰 1 张私密向。稀有服装全有现成来源：普通 7.5h + 稀有 12.5h + 传说 20h + 合规 1h ≈ 41h。一个窗口 5 天，或两个窗口 2.5 天。<br>
<b>1 月</b>：第 2 期 = 艾琳娜、星璃、阿迪娜、柳柳、哈妮 × 3 档 ≈ 49.5h（服装都要新画，含 2 张私密向）；TOP20 30h；TOP3 21h（期末才结算，1 月交来得及）。<br>
<span class="warn">一期 30 张赶 12-09 要 ≈108h（30 张静态 + 10 张动态），得开 3 个窗口并行，不推荐。12-09 真正卡的是收藏卡系统本身：开箱逻辑、回收、界面都还没开发，配置也没起草。</span></div>

<h2>⑤ 合规与审核</h2>
<div class="box"><b>现役机制（代码实查）</b><br>
① <b>iOS 审核服</b>（服号 9998，本地测试 3949，<code>CommonConst.IsIosAuditServer</code>）：纪念卡走白名单（<code>UIHelper.DateMemory.cs</code> 里的 <code>IosAuditMemorialCardIDs</code>，共 19 张，10-13 逐张过图）。名单外的卡换成「47 麦田守望」的替身卡面，名字和属性不变，第二卡面和动态都关掉（<code>UIMemorialCardTemplate.cs:63/129</code>）。获得弹窗照常弹：引导 100601 要等它关闭，不弹会卡死引导。同一个服上还关了：缔结海誓婚纱（服务端也拦）、俱乐部非白名单英雄、身体部位互动、抽卡背景和 Spine、贝拉的 4 个 DK 换保守版。<br>
② <b>「绿色版」图</b>（<code>DisplayKeyIosImageSwitchPolicy</code>）：包体版本 &gt; 0.9.647，且账号创建时间不早于 2026-05-18 的玩家，同一个 DK 改读 <code>*_IOS</code> 目录的保守图。代码里没判平台。管的目录只有 MemorialCard/、MemoryImage/、FullLength/、HeroCard/ 这几个，<span class="warn">新版卡面所在的 MemorialCardUpgrade/ 不在名单里</span>。</div>
<div class="box"><b>私密卡怎么替换（推荐）</b><br>
1. 审核服：新卡天生不在白名单，会自动换替身。<span class="warn">前提是收藏卡新界面、开包结果、概率公示表都调同一个 <code>GetIosAuditMemorialFaceCfg</code> 开关</span>；TOP3 视频在审核服直接隐藏。<br>
2. 分区或渠道：每张私密向卡配一张「保守卡面」，直接用同英雄的稀有卡面，0 美术。切换办法是把 MemorialCardUpgrade/ 加进绿色版目录名单（改一行），按地区或渠道切的开关要新加。<br>
3. 文案：玩家能看到的名字、概率表都不出现「私密」字样。<br>
4. 法务待核：Apple 4+/12+ 分级碰不得暗示性内容，现有私密皮已上线，说明当前分级能过，但没核实际分级；韩国要求公示概率；比利时、荷兰的付费随机箱沿用现有抽卡的处理；<span class="warn">日本：付费随机抽集齐给奖励，接近被禁的「コンプガチャ」</span>。可以把日本区的集齐加成关掉，或者加定向兑换（指定换缺的那张），让集齐不靠运气。</div>

<h2>⑥ 数值重算（breadth_box_sim_30.py，每组 1 万局）</h2>
<p class="sub">金额 = 集齐现金的中位数 / P75。口径同 12 张版：先开免费补给包，回收分先换典藏礼盒再换补给包，只买一种盒子直到集齐。MIX = 先买满 5 个至尊盒再买珍藏盒。循环比 = 全部重复时开一个盒回收的分 ÷ 兑换价，要小于 0.5。</p>
<div class="scroll"><table><tr><th>方案</th><th>只靠免费集齐</th><th>只买 L2 典藏</th><th>只买 L3 珍藏</th><th>只买 L4 至尊</th><th>MIX</th><th>循环比 L1/L2</th></tr>
{sim_rows()}</table></div>
<div class="box"><b>推荐参数（⭐ 行）</b>：一个盒子还是只开 1 张。<b>付费盒同稀有度优先出没有的卡</b>（要新写服务端开箱逻辑）。L1 补给包免费，出普通 / 稀有 / 传说 = 70 / 25 / 5%。L2 典藏 $1.99，55 / 40 / 5%。L3 珍藏 $4.99，稀有 85% / 传说 15%，保底稀有以上。L4 至尊 $29.99，必出一张没有的传说，传说齐了就出缺的卡，每期限购 5。回收分不变（普 1 / 稀 4 / 传 15 / 特卡 100），兑换价不变（L1 10 分、L2 40 分）。<br>
<b>和 12 张版比</b>：只买 L3 集齐 $235 / $299，12 张版是 $160 / $280，P75 持平，中位多约 $75；MIX $217 / $265，比 12 张版 $200 / $300 还低一点。<span class="warn">只靠免费集齐的概率从 10% 掉到约 0%</span>，免费平均收录约 20/30 张；12 张版是 10.3/12。<br>
<b>2×15</b>：每期只买 L3 是 $115 / $160，两期合计约 $230 / $320，和一期 30 张差不多。好处是每期都能集齐，也能分两次上美术。</div>
<div class="box"><b>属性（满套 ≈ 48,000 战力）</b><br>
每张卡加该英雄兵种的单兵种属性：普通 1.5%（600）、稀有 2.5%（1,000）、传说 4%（1,600），30 张共 80%，32,000。<br>
<b>英雄套</b>（同英雄 3 张都有）：全兵种 +0.3%（900），10 套共 9,000。<b>全收录 30/30</b>：全兵种 +2.33%，7,000。总计 48,000。<br>
2×15：每期集齐 15/15 加全兵种 +1.17%（3,500），代替全收录，两期合计不变。<br>
<b>单张体感</b>：12 张版的单卡是 1,600 / 2,400 / 4,000，现在约 4 成；传说 1,600 是纪念卡 LV1（2,000）的 0.8 倍。所以推荐加「英雄套」做里程碑：同英雄集齐 3 张有 4,100，接近纪念卡 LV2。界面上直接写「再集 1 张 +900」。另外收录到 10 张、20 张时各送 1~2 个珍藏盒（模拟 A4 行：集齐现金降约 5~10%，免费平均收录 20.4 → 22.6 张）。<br>
<b>特卡</b>：不加属性，沿用 12 张版。抽奖特卡如果保留，按每美元的概率不变折算：L3 1/40,000，L4 1/3,000。</div>

<h2>⑦ 待拍板（已预选推荐项）</h2>
<ol class="q">
<li>10 英雄名单：<span class="pick">推荐</span> 赛米拉、爱莉希雅、弗莱彻、凌霜、夜玫瑰、艾琳娜、星璃、阿迪娜、柳柳、哈妮；备选霍普金斯、露娜、琥珀。</li>
<li>私密向数量：<span class="pick">推荐 A</span> 传说 10 张里含 3 张（夜玫瑰、艾琳娜、阿迪娜），总数还是 30。B：另加 3 张，共 33 张。C：只放在 TOP20，传说里不放。</li>
<li>抽奖特卡还留不留：<span class="pick">推荐</span> 本期不做。用户说「特卡两个方向」，而且概率极低再加私密向，合规压力大；留到二期再议。备选：保留，概率按每美元不变折算。</li>
<li>每期张数：<span class="pick">推荐</span> 2×15（12-09 上第 1 期 5 位英雄，1 月上第 2 期）；备选一期 30 张。</li>
<li>动态卡面做法：<span class="pick">推荐</span> Seedance 图生视频，3 秒循环，680×1024，首尾帧锁同一张（同现役纪念卡）；备选只做深度视差、不出视频。</li>
<li>TOP3 视频做法：<span class="pick">推荐</span> 新生成 6~8 秒，2 拍肢体交互，无台词，只出一个语种；保底是剪现成的至尊亲昵视频。</li>
<li>TOP20 可选英雄：<span class="pick">推荐</span> 只给有已上线私密皮的 4 位（赛米拉的私密皮上线后加进来）。</li>
<li>数值：<span class="pick">推荐</span> 同档去重 + 降价（$1.99 / $4.99 / $29.99）+ 英雄套里程碑；接受只靠免费集齐的概率约 0%。</li>
<li>合规：<span class="pick">推荐</span> 新界面统一调审核服开关 + 私密卡配保守卡面 + 日本区先找法务。</li>
</ol>
<h2>⑧ 要生成的东西（等确认，本轮没生成）</h2>
<div class="box">第 1 期 15 张：普通 5 张场景背景、稀有 5 张新姿势、传说 5 张加强场景 + 5 条 3 秒动态，包括夜玫瑰私密向 1 张。第 2 期 15 张，同样的结构，外加 5 套新圣诞服装设计。TOP20 5 款，TOP3 3 条。全部走 x3-media，生成前逐张确认「画什么」。</div>
</main></body></html>"""


out = os.path.join(ROOT, "收藏卡_英雄主题内容规划_20261201.html")
open(out, "w", encoding="utf-8").write(page()); print(out, os.path.getsize(out))
