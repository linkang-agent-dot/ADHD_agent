# -*- coding: utf-8 -*-
"""其余验收整改：周卡窗口脚注 / 结论配图 / 锚点跳转 / 措辞 / n阈值。"""
p = r"C:/Users/linkang/AppData/Local/Temp/claude/C--Users-linkang/e8a77ce2-b352-480f-88f3-6ed3d4e973cd/scratchpad/gen_report.py"
s = open(p, encoding="utf-8").read()
P = []


def rep(a, b, tag, must=True):
    global s
    if a not in s:
        if must:
            raise SystemExit("MISS: " + tag)
        P.append("skip " + tag)
        return
    s = s.replace(a, b, 1)
    P.append("ok " + tag)


# ---- 2. 节日周卡：图与表里就地标窗口，不让 -100% 裸奔 ----
rep('''        else:
            p.append(f'<text x="{W-6}" y="{y+barh+1}" class="chg down" text-anchor="end">▼ 未开</text>')''',
    '''        else:
            p.append(f'<text x="{W-6}" y="{y+barh+1}" class="chg down" text-anchor="end">▼ 未开</text>')
        if r["fam"] == "节日周卡":
            p.append(f'<text x="{padL}" y="{y+2*barh+gap+13}" class="tick">'
                     f'马戏周卡排在 W2（D7 起），首周本就为 0 —— 排期差异，不是卖不动</text>')''',
    "周卡图内脚注")

rep('''        tr.append(
            f"<tr><td class='nm'>{esc(r['fam'])}</td>"''',
    '''        wk = " <span class='flagnote'>W2 才开</span>" if r["fam"] == "节日周卡" else ""
        tr.append(
            f"<tr><td class='nm'>{esc(r['fam'])}{wk}</td>"''',
    "周卡表内标记")

# ---- 3. 每图/每表配一句结论（先结论后图）----
rep('<div class="card">\n  <div class="legend"><span><i style="background:var(--s1)"></i>马戏节</span><span><i style="background:var(--s2)"></i>深海节</span>\n  <span class="kdim">条形长度',
    '<p class="finding">🟡 <b>八个族里 3 升 4 降 1 未开，但升的幅度大过降的</b>：开箱线 +159% 一条就顶回了通行证线 −19% 与大富翁线 −49% 的大半，合计仅差 −0.2%。</p>\n'
    '<div class="card">\n  <div class="legend"><span><i style="background:var(--s1)"></i>马戏节</span><span><i style="background:var(--s2)"></i>深海节</span>\n  <span class="kdim">条形长度',
    "图1结论")

rep('<div class="card">\n  <div class="legend"><span><i style="background:{GOOD}"></i>▲ 相对深海净增</span>',
    '<p class="finding">🟢 <b>补血 +$4.90 / 失血 −$4.96，净额 −$0.06。</b>补血几乎全靠开箱线一条（+$3.84，占补血额 78%）；失血集中在大富翁线（−$3.05）与通行证线（−$1.65），两条占失血额 95%。</p>\n'
    '<div class="card">\n  <div class="legend"><span><i style="background:{GOOD}"></i>▲ 相对深海净增</span>',
    "图2结论")

rep('<div class="card">\n  <div class="legend"><span><i style="background:var(--s1)"></i>马戏节</span><span><i style="background:var(--s2)"></i>深海节</span>\n  <span class="kdim">纵轴',
    '<p class="finding">🔴 <b>马戏是「开局弱、中段强、尾段塌」，深海是「开局爆、之后走平」。</b>'
    'D0 马戏 $13.33 vs 深海 $18.21（双 BP 首日没打出深海的量），D1–D4 反超，D5–D6 掉到 $5.38/$6.33 而深海还稳在 $7.99/$8.28 —— <b>缺口全部产生在后半周</b>。</p>\n'
    '<div class="card">\n  <div class="legend"><span><i style="background:var(--s1)"></i>马戏节</span><span><i style="background:var(--s2)"></i>深海节</span>\n  <span class="kdim">纵轴',
    "图3结论")

rep('<div class="tblwrap"><table>\n<thead><tr><th class="l">模块族</th>',
    '<p class="finding">🟡 <b>看「付费率 vs ARPPU 哪一列在动」就能判病因</b>：通行证线 ARPPU 几乎相同、只有付费率掉 → 宽度问题；大富翁线两列同时掉、ARPPU 掉得更狠 → 深度问题；开箱线与存钱罐两列都升或深度大升 → 加档奏效。</p>\n'
    '<div class="tblwrap"><table>\n<thead><tr><th class="l">模块族</th>',
    "表②结论")

rep('<h3>族内逐件对位</h3>\n<div class="tblwrap">',
    '<h3>族内逐件对位</h3>\n'
    '<p class="finding">🔴 <b>两个结构性缺件</b>：马戏大富翁线<b>没有</b>对位深海「罗盘连锁」的付费件（深海该件 $1.19/人）；反过来马戏「门票锚点」$2.00/人，而深海同位的「藏宝图锚点」<b>整周 $0</b>。一增一减基本抵消，但缺件是可补的，零收入件是要查的。</p>\n'
    '<div class="tblwrap">',
    "对位表结论")

rep('<div class="tblwrap"><table>\n<thead><tr><th class="l">口径</th><th>付费人数</th>',
    '<p class="finding">🟡 <b>87 服比 59 服子集低 9.4%，是服段稀释不是设计退步</b>：新增的 28 个服（2020–2290）服龄更浅，把节日付费玩家ARPU 从 $23.65 拉到 $21.42。</p>\n'
    '<div class="tblwrap"><table>\n<thead><tr><th class="l">口径</th><th>付费人数</th>',
    "⑤表结论")

# ---- 4. 大结论加锚点跳转 ----
for h2, aid in (("① 模块族对比 · 付费玩家ARPU", "sec-fam"), ("② 三件套明细（ARPU / 付费率 / ARPPU）", "sec-tbl"),
                ("③ 逐日走势与前后半周", "sec-daily"), ("④ 结论与建议", "sec-conc"),
                ("⑤ 实际盘子（马戏 87 服，非对比口径）", "sec-real")):
    rep(f"<h2>{h2}</h2>", f'<h2 id="{aid}">{h2}</h2>', f"anchor {aid}")

rep('<b>开箱线</b>接管深海的转盘线', '<b><a href="#sec-fam">开箱线</a></b>接管深海的转盘线', "verdict link 开箱")
rep('<b>通行证线</b>（{FAMD[\'通行证线\'][\'delta\']:+.2f}）和',
    '<b><a href="#sec-tbl">通行证线</a></b>（{FAMD[\'通行证线\'][\'delta\']:+.2f}）和', "verdict link 通行证")
rep('<b>大富翁线</b>（{FAMD[\'大富翁线\'][\'delta\']:+.2f}）的失血',
    '<b><a href="#sec-conc">大富翁线</a></b>（{FAMD[\'大富翁线\'][\'delta\']:+.2f}）的失血', "verdict link 大富翁")
rep('真正的问题在<b>后半周</b>', '真正的问题在<b><a href="#sec-daily">后半周</a></b>', "verdict link 后半周")

# ---- 5. 措辞：对打 → 历史数据对比 ----
rep('上面全部用共同 59 服做对打。', '上面全部用共同 59 服做历史数据对比。', "wording 1")
rep('这组数只跟自己比，不与深海对打。', '这组数只跟自己比，不与深海做历史数据对比。', "wording 2")
rep('三个指标两期<b>不可直接对打</b>', '三个指标两期<b>不可直接做历史数据对比</b>', "wording 3")

# ---- 6. n 阈值与「其余各项净额为正」 ----
rep('n&lt;15 的小模块（拜访/装饰）波动大，只看方向不看幅度',
    'n&lt;30 的小模块（拜访 15/21 人、装饰 17/29 人）波动大，只看方向不看幅度', "n threshold")
rep('（{H2_MONO:+.2f}，其余各项净额为正）',
    '（{H2_MONO:+.2f}，其余七项<b>合计</b> {(HALF["H2"]["c_total"]-HALF["H2"]["d_total"])-H2_MONO:+.2f}，'
    '其中装饰 −0.40 / 拜访 −0.29 / 周卡 −0.28 也是负的，只是量级小）', "net positive wording")
rep('D0–D3 还领先 {HALF[\'H1\'][\'c_total\']/HALF[\'H1\'][\'d_total\']-1:+.1%}',
    'D0–D3 还领先 {HALF[\'H1\'][\'c_total\']/HALF[\'H1\'][\'d_total\']-1:+.1%}（此处两段各用自身分母，见 §③）', "H1 denom note")

# ---- 7. 新增样式 ----
rep('.miss{{color:var(--crit);font-weight:600}}',
    '''.miss{{color:var(--crit);font-weight:600}}
.finding{{font-size:13.5px;line-height:1.8;color:var(--ink2);margin:10px 0 4px;
 padding:9px 13px;background:var(--surface);border:1px solid var(--ring);border-radius:8px}}
.finding b{{color:var(--ink)}}
.sub2{{font-size:10.5px;color:var(--muted);font-weight:400;margin-top:2px}}
.flagnote{{font-size:10px;color:var(--muted);border:1px solid var(--grid);border-radius:4px;
 padding:1px 5px;margin-left:5px;font-weight:400;white-space:nowrap}}
a{{color:var(--s1);text-decoration:none;border-bottom:1px solid currentColor}}
a:hover{{opacity:.75}}
h2{{scroll-margin-top:16px}}''', "styles")

open(p, "w", encoding="utf-8").write(s)
print("\n".join(P))
