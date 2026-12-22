# -*- coding: utf-8 -*-
r"""P2 节日形式 T 级排行 → 单文件 HTML（无外链，可直接转发）。

用法:
  python p2_tier_html.py --data <目录，含 p2_window_arpc_activity.json / _pack.json> --out <html路径> --asof 2026-11-18
数据来自 p2_festival_window_arpc.py（--kind activity / pack 各跑一次，--out 指到同一目录）。
定级是人工判断：改下面的 ACT_TIERS / PACK_TIERS / X3 / NOTES / CHANGES，再重跑本脚本。
单窗收入取窗口中位数（偶数个窗口取较高的那个，和 p2_festival_window_arpc.py 一致）。
"""
import argparse, collections, html, io, json, os

ACT_TIERS = [
    ("T0", "", ["挖孔"]),
    ("T0", "待验证", ["猜酒杯"]),
    ("T1", "", ["探宝(深海/云上)", "弹珠GACHA", "异族大富翁"]),
    ("T1", "待验证", ["老虎机", "战车GACHA(万圣2026)"]),
    ("T2", "", ["S300赛车", "钓鱼", "斗士抽奖", "推币机", "机甲GACHA", "普通大富翁"]),
    ("T2", "待验证", ["掉落合成", "贬值转盘"]),
    ("T3", "待验证", ["丰收农庄(黑五2026)", "盖楼GACHA(黑五2026)"]),
    ("T3", "", ["MJ8", "海战棋", "世界杯竞猜", "幸运多重礼", "节日皮肤GACHA", "砍价", "春节抽奖", "节日宴会"]),
    ("T4", "待验证", ["超级全垒打(黑五2026)", "全服福袋(黑五2026)"]),
    ("T4", "", ["开箱(组队/强消耗)", "一番赏", "漫游竞速", "RPG随机宝箱", "装饰许愿", "对对碰", "强消耗券包/扭蛋", "聚宝盆"]),
]
PACK_TIERS = [
    ("A 拉付费率（宽入口，看渗透）", [
        ("T1", "", ["省省卡"]),
        ("T2", "", ["外显三件套", "黑五满减/小额", "团购", "小额随机"]),
        ("T3", "", ["累充服务器礼包", "每日礼包", "掉落转付费", "行军表情直售", "头像框直售", "集结奖励解锁"]),
    ]),
    ("B 拉深度（高价，看 ARPC）", [
        ("T1", "", ["限时抢购"]),
        ("T2", "", ["返场买三赠一", "预购连锁"]),
        ("T2", "待验证", ["送花礼包"]),
        ("T3", "", ["感恩节终极连锁", "卡册族", "自选周卡", "返场限时抢购"]),
    ]),
    ("C 中间带（$20–99 英雄 / 外显礼包）", [
        ("T2", "", ["黑五英雄专属", "黑五英雄连锁"]),
        ("T3", "", ["行军特效直售", "节日特惠卡", "装饰兑换券"]),
    ]),
]
# X3 对照：(状态类, 文字)；类 = have 已有 / nov 11月新上 / dec 12月在搬 / todo 未搬
X3 = {
    "挖孔": ("have", "已有·海妖挖孔"), "弹珠GACHA": ("have", "已有"), "猜酒杯": ("have", "已有·万圣上过，12月出圣诞版"),
    "异族大富翁": ("dec", "12月搬·异族版·林康"), "普通大富翁": ("have", "已有·大富翁"), "钓鱼": ("nov", "11月大改"),
    "探宝(深海/云上)": ("dec", "12月搬·圣诞寻宝"), "老虎机": ("nov", "11月上·星辰命运轮"), "战车GACHA(万圣2026)": ("dec", "12月搬·战车抽奖"),
    "掉落合成": ("dec", "12月搬·先做·张力"), "贬值转盘": ("dec", "12月搬·张力"), "节日皮肤GACHA": ("have", "已有·福箱"),
    "省省卡": ("nov", "11月上"), "团购": ("nov", "11月上"), "黑五满减/小额": ("nov", "11月上·折扣券"),
    "累充服务器礼包": ("nov", "11月上"), "限时抢购": ("have", "已有"), "预购连锁": ("have", "已有"),
    "每日礼包": ("have", "已有"), "卡册族": ("nov", "11月上·集卡册"),
    "推币机": ("have", "已有"), "强消耗券包/扭蛋": ("have", "已有·扭蛋机"), "小额随机": ("dec", "12月加·随机转盘外显(21127377)·林康"),
    "自选周卡": ("have", "已有"), "黑五英雄专属": ("nov", "近似·11月专属商店"), "黑五英雄连锁": ("nov", "近似·11月专属商店"),
    "返场限时抢购": ("nov", "近似·11月返场阶梯礼包"), "返场买三赠一": ("todo", "12月不做·1月候选（近似件＝11月返场阶梯礼包）"),
    "斗士抽奖": ("todo", "12月不做·1月候选"),
    "丰收农庄(黑五2026)": ("todo", "未搬·P2黑五新形式"), "盖楼GACHA(黑五2026)": ("todo", "未搬·P2黑五新形式"),
    "超级全垒打(黑五2026)": ("todo", "未搬·P2黑五新形式"), "全服福袋(黑五2026)": ("todo", "未搬·P2黑五新形式"),
}
NOTES = {
    "挖孔": "宽+深双引擎；万圣窗 ARPC $22，10 窗里第三低",
    "探宝(深海/云上)": "云上探宝和深海探宝是同一玩法换皮，合并后 4 窗 $495k；前 3 窗 ARPC 都在 $12，万圣版（去掉免费档、低档可复购）跳到 $30",
    "弹珠GACHA": "闯关新版 $99.5k 是 6 窗最低，ARPC $21 在往期区间（$17–31）；买的人少、每人花得多",
    "猜酒杯": "二期（黑五2026，11-30 起 9 天）$160k、占盘 55%、ARPC $37、渗透 71%，四窗全最高；一期 3 窗 ARPC $23–25、渗透 36–42%",
    "异族大富翁": "宽+深；黑五2026 21 天 $125k、ARPC $21，兑换商店卖其他活动的消耗道具，是全节的货币中枢",
    "丰收农庄(黑五2026)": "模拟经营小农庄，长线+节日两层；15 天 $55k，ARPC $11，渗透 33%",
    "盖楼GACHA(黑五2026)": "盖楼→封顶→转盘，累计层数上榜；11 天 $36k，ARPC $8，跑完即下",
    "超级全垒打(黑五2026)": "每天 1 棒免费、之后一棒一礼包，全是 <$20；渗透 38% 但 ARPC 只有 $6",
    "全服福袋(黑五2026)": "开袋随机+保底，累计全服积分解锁全服福利；6 天 $12k，ARPC $3",
    "老虎机": "单窗最强（$184k / 占盘 53% / ARPC $34），只跑过 1 窗",
    "战车GACHA(万圣2026)": "新进榜：万圣 10 天 $131k，ARPC $28，仅次于老虎机；按「已拥有/未拥有」分流礼包",
    "机甲GACHA": "短窗、买的人少；黑五2026 10 天 $63k、ARPC $14，渗透 12%",
    "S300赛车": "买家人均高（$203），但当期 ARPC 只有 $7–15",
    "普通大富翁": "窗口最多、最稳的宽入口",
    "掉落合成": "低价高频，6.6 单/人",
    "贬值转盘": "宽+深，$99+ 占 67%",
    "节日宴会": "买家人均 $100 的小件，当期 ARPC 只有 $7",
    "省省卡": "礼包类付费率之王，越卖越大",
    "团购": "最稳，但逐期走低",
    "累充服务器礼包": "2–3 天覆盖 2/3 节日付费人",
    "外显三件套": "10 窗都在，单窗 $28k，渗透 49%，全是 <$20，最稳的宽入口",
    "每日礼包": "黑五2026 12-03 起「每日补给活动礼包」6 天 $17k、渗透 76%，当天节日付费人数从约 900 跳到约 1,300",
    "限时抢购": "礼包类年收入第一，每周一次 2 天闪购",
    "预购连锁": "纯 $99.99 一档",
    "送花礼包": "礼包类最深，人均 6.3 单",
}
CHANGES = [
    ("up", "猜酒杯 升 T0（待验证）", "二期 11-30~12-08 9 天 $160k，占盘 55%、ARPC $37、节日渗透 71%，ARPC、渗透、日均都是四窗最高（一期 ARPC $23–25、渗透 36–42%）。二期新加了图鉴解封（残片/档案袋/机密匣/三轮重建）、卡包商店（重复卡转碎片）、循环关、1~5 星品质。异族大富翁商店能换电荷，起了导流作用。只跑过 1 窗，下一窗再确认。"),
    ("new", "黑五2026 四个新形式进榜，都不大", "丰收农庄 $55k（ARPC $11）、盖楼GACHA $36k（$8）、超级全垒打 $25k（$6）、全服福袋 $12k（$3）。社交包装、小额高频，加起来也抵不上一个 T1。分别放 T3 / T4 待验证。"),
    ("flat", "异族大富翁 保 T1", "黑五2026 21 天 $125k、ARPC $21，本期第二。它的商店主要卖盖楼、猜酒杯、机甲、农庄的消耗道具，等于给其他活动充值。"),
    ("flat", "机甲 保 T2", "11-25~12-04 10 天 $63k、ARPC $14，比 7 月那窗（$34k）回升，回到往期水平。"),
    ("new", "外显三件套 进礼包榜 T2", "之前没单列。10 窗都在，单窗中位 $28k、渗透 49%，礼包类里人数覆盖最广。"),
    ("fix", "每日礼包关键词放宽", "黑五2026 改名「每日补给活动礼包」，旧关键词「每日补给升级」漏算，已补。12-03 新上后 6 天 $17k、渗透 76%。"),
    ("fix", "P2 在做的新件（还没卖，先记着）", "服务端分支：v95「BP 转盘·基因宝藏」（12-02 还在提交）、v94 同价连锁和预购礼包优化、v93 气球射击场、坦克周的供应连锁和服龄头部自选。丰收节赛跑 12-04 才卖出第一单。"),
]


def med(xs):
    xs = sorted(xs)
    return xs[len(xs) // 2]


def load(path):
    rows = json.load(io.open(path, encoding="utf-8"))
    by = collections.defaultdict(list)
    for r in rows:
        by[r["f"]].append(r)
    out = {}
    for f, ws in by.items():
        ws.sort(key=lambda r: r["d1"])
        g = lambda fn: med([fn(w) for w in ws])
        last = ws[-1]
        out[f] = dict(n=len(ws), total=sum(w["rev"] for w in ws), rev=g(lambda w: w["rev"]),
                      sh=g(lambda w: w["rev"] / w["fest_rev"] if w["fest_rev"] else 0),
                      arpc=g(lambda w: w["rev"] / w["game_payers"] if w["game_payers"] else 0),
                      pp=g(lambda w: w["rev"] / w["buyers"] if w["buyers"] else 0),
                      pen=g(lambda w: w["buyers"] / w["fest_payers"] if w["fest_payers"] else 0),
                      hi=g(lambda w: w["r_hi"] / w["rev"] if w["rev"] else 0),
                      last=(last["d1"], last["d2"], last["rev"]))
    return out


E = html.escape


def money(v):
    return f"${v / 1e3:.0f}k" if v >= 1e4 else f"${v / 1e3:.1f}k"


def rows_html(tiers, data, maxrev):
    out = []
    for tier, flag, forms in tiers:
        for f in forms:
            if f not in data:
                continue
            d = data[f]
            x3 = X3.get(f)
            x3h = f'<span class="x3 {x3[0]}">{E(x3[1])}</span>' if x3 else '<span class="x3 none">—</span>'
            w = max(2, d["rev"] / maxrev * 100)
            d1, d2, lr = d["last"]
            name = f.replace("(万圣2026)", "")
            out.append(
                f'<tr><td><span class="tier t{tier[1]}">{tier}</span>{"<span class=pend>待验证</span>" if flag else ""}</td>'
                f'<td class="nm">{E(name)}</td><td class="num">{d["n"]}</td>'
                f'<td class="barc"><div class="bar" style="width:{w:.0f}%"></div><span>{money(d["rev"])}</span></td>'
                f'<td class="num">{d["sh"] * 100:.0f}%</td><td class="num strong">${d["arpc"]:.1f}</td>'
                f'<td class="num mute">${d["pp"]:.0f}</td>'
                f'<td class="num">{d["pen"] * 100:.0f}%</td><td class="num">{d["hi"] * 100:.0f}%</td>'
                f'<td class="lw">{d1[2:].replace("-", ".")}~{d2[5:].replace("-", ".")} · {money(lr)}</td>'
                f'<td>{x3h}</td><td class="note">{E(NOTES.get(f, ""))}</td></tr>')
    return "\n".join(out)


HEAD = ('<tr><th>Tier</th><th>形式</th><th class="num">窗口</th><th>单窗收入（中位）</th><th class="num">占盘</th>'
        '<th class="num">ARPC（当期）</th><th class="num">买家人均</th><th class="num">节日渗透</th><th class="num">$99+占</th><th>最近一窗</th><th>X3</th><th>看点</th></tr>')

CSS = """
:root{--bg:#f6f5f1;--card:#fff;--ink:#1d1d1b;--mute:#6b6a64;--line:#e4e2da;--acc:#2f6f4f;--bar:#cfe3d6;
--t0:#8a2be2;--t1:#c0392b;--t2:#d4881c;--t3:#3d7ea6;--t4:#8b8b85;--have:#e8efe9;--haveT:#2f6f4f;--nov:#e6eefb;--novT:#2456a6;
--dec:#fdeee0;--decT:#a8560e;--todo:#f3e8f7;--todoT:#7a3a92}
@media (prefers-color-scheme:dark){:root:not([data-theme=light]){--bg:#161614;--card:#1f1f1c;--ink:#ecebe6;--mute:#a09f98;--line:#33332e;
--bar:#2c4a39;--have:#22332a;--haveT:#9fd1b4;--nov:#1f2a3d;--novT:#a9c4f2;--dec:#3a2a1a;--decT:#f0b980;--todo:#33233a;--todoT:#d9a8ec}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:14px/1.55 -apple-system,"Segoe UI","PingFang SC","Microsoft YaHei",sans-serif}
.wrap{max-width:1360px;margin:0 auto;padding:28px 16px 60px}h1{font-size:26px;margin:0 0 4px}.sub{color:var(--mute);margin-bottom:22px}
h2{font-size:18px;margin:34px 0 10px;padding-left:10px;border-left:4px solid var(--acc)}h3{font-size:15px;margin:22px 0 8px;color:var(--mute)}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:12px}
.c{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px}.c b{display:block;font-size:15px;margin-bottom:4px}
.c.up b{color:var(--t1)}.c.fix b{color:var(--acc)}.strong{font-weight:700}.mute{color:var(--mute)}.c.new b{color:var(--t0)}.c p{margin:0;color:var(--mute);font-size:13px}
.tw{overflow-x:auto;background:var(--card);border:1px solid var(--line);border-radius:10px}
table{border-collapse:collapse;width:100%;min-width:1080px}th,td{padding:7px 10px;white-space:nowrap;border-bottom:1px solid var(--line);text-align:left;vertical-align:middle}
th{font-size:12px;color:var(--mute);font-weight:600;background:var(--card);position:sticky;top:0}tr:last-child td{border-bottom:0}
.num{text-align:right;font-variant-numeric:tabular-nums}.nm{font-weight:600;white-space:nowrap}
.tier{display:inline-block;min-width:30px;text-align:center;color:#fff;border-radius:5px;font-weight:700;font-size:12px;padding:1px 6px}
.t0{background:var(--t0)}.t1{background:var(--t1)}.t2{background:var(--t2)}.t3{background:var(--t3)}.t4{background:var(--t4)}
.pend{font-size:11px;color:var(--mute);margin-left:4px;border:1px dashed var(--mute);border-radius:4px;padding:0 4px}
.barc{position:relative;min-width:150px}.bar{position:absolute;left:10px;top:8px;bottom:8px;background:var(--bar);border-radius:3px;max-width:calc(100% - 20px)}
.barc span{position:relative;font-variant-numeric:tabular-nums;font-weight:600}
.lw{white-space:nowrap;color:var(--mute);font-size:12px}.note{color:var(--mute);font-size:12.5px;min-width:180px;max-width:240px;white-space:normal}
.x3{font-size:12px;border-radius:4px;padding:1px 6px;white-space:normal;display:inline-block;max-width:150px;line-height:1.5}.x3.have{background:var(--have);color:var(--haveT)}
.x3.nov{background:var(--nov);color:var(--novT)}.x3.dec{background:var(--dec);color:var(--decT)}.x3.todo{background:var(--todo);color:var(--todoT)}.x3.none{color:var(--mute)}
.foot{margin-top:30px;color:var(--mute);font-size:12.5px}.foot li{margin:3px 0}
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--asof", required=True)
    ap.add_argument("--range", default="2025-10-01 ~ 2026-11-17")
    ap.add_argument("--scope", default="已含 P2 万圣 2026 完整数据")
    a = ap.parse_args()
    act = load(os.path.join(a.data, "p2_window_arpc_activity.json"))
    pack = load(os.path.join(a.data, "p2_window_arpc_pack.json"))
    amax = max(v["rev"] for k, v in act.items() if k != "节日挖矿")
    pmax = max(v["rev"] for v in pack.values())
    cards = "".join(f'<div class="c {k}"><b>{E(t)}</b><p>{E(p)}</p></div>' for k, t, p in CHANGES)
    packs = "".join(f'<h3>{E(t)}</h3><div class="tw"><table>{HEAD}{rows_html(tt, pack, pmax)}</table></div>' for t, tt in PACK_TIERS)
    doc = f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>P2节日形式T级排行</title><style>{CSS}</style></head><body><div class="wrap">
<h1>P2 节日形式 T 级排行</h1>
<div class="sub">刷新 {E(a.asof)} · P2 v1041 · {E(a.range)} · 按活动窗口算 · {E(a.scope)}</div>
<h2>这次变了什么</h2><div class="cards">{cards}</div>
<h2>活动类（玩法本体 + 挂在玩法上的礼包）</h2>
<div class="tw"><table>{HEAD}{rows_html(ACT_TIERS, act, amax)}</table></div>
<h2>礼包类（独立货架礼包）</h2>{packs}
<ul class="foot">
<li>X3 列沿用 11-18 的口径，本次没复核；P2 新形式一律标「未搬」。</li>
<li><b>窗口</b>：同一形式相邻售卖日间隔 ≤3 天连成一段，约等于一次活动期；各列取窗口中位数。</li>
<li><b>ARPC（当期）</b> = 形式收入 ÷ 当期付费人数（窗口内全游戏去重付费玩家）；<b>买家人均</b> = 形式收入 ÷ 形式自己的去重买家（旧版叫 ARPC，口径错，只作参考）。</li><li><b>占盘</b> = 形式收入 ÷ 同窗口节日总收入；<b>节日渗透</b> = 形式买家 ÷ 同窗口节日付费人数。</li><li>窗口越长，当期付费人数越多，但收入也一起累计；长窗（20 天以上）的 ARPC 和短窗不完全可比。</li>
<li>BP / 通行证一律剔除；只跑过 1 窗的标「待验证」；常驻节日挖矿不进榜。收入 = pay_price。</li>
<li>定级看：单窗收入 × 占盘（主），窗口数（稳不稳），ARPC（当期）与渗透。</li>
<li>X3 列：<span class="x3 have">已有</span> <span class="x3 nov">11 月新上</span> <span class="x3 dec">12 月在搬</span> <span class="x3 todo">未搬</span></li>
<li>真源：KB\\方法论\\P2_Gacha形式T级排行_20260813.md；取数 tools\\p2_festival_window_arpc.py；本页 tools\\p2_tier_html.py。</li>
</ul></div></body></html>"""
    io.open(a.out, "w", encoding="utf-8").write(doc)
    print("written", a.out, len(doc))


if __name__ == "__main__":
    main()
