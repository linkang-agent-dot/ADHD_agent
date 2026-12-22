# -*- coding: utf-8 -*-
"""恋与深空脚本拆解库 · 单文件 HTML 生成器
用法: python build.py            （读 segments/*.json + summary.json，出 ../恋与深空脚本拆解库.html）
抽帧: 先对每段跑 make_sheets.py <mp4> <FRAMES>\\P<n> 2  （两秒一帧，缩略图取自 <FRAMES>\\P<n>\\f\\%04d.jpg）
段数据格式见 segments/P11.json（tags.首互动=首个互动点的秒数，没有填 null）；beats 每行 = [起, 止, 谁主动, 动作, 景别, 台词, 互动点/停顿, 作用, 为什么有效]
"""
import json, glob, os, base64, io, html
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
FRAMES = r"D:\KB_录屏过程稿\X3\深空脚本拆解库_20261112"
OUT = os.environ.get("LYSK_OUT") or os.path.join(HERE, "..", "恋与深空脚本拆解库.html")
STEP = 2.0
ROLE_COLOR = {"建立关系": "c1", "升温": "c2", "推进": "c3", "推进到身体": "c4", "落点": "c5", "过场": "c0"}


def thumb(p, t, step=STEP):
    f = os.path.join(FRAMES, f"P{p}", "f", f"{int(t // step) + 1:04d}.jpg")
    if not os.path.exists(f):
        return ""
    im = Image.open(f).convert("RGB"); im.thumbnail((96, 140), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, "JPEG", quality=62)
    return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()


def mmss(t):
    return f"{int(t // 60)}:{int(t % 60):02d}"


def e(s):
    return html.escape(str(s))


def role_cls(r):
    for k, v in ROLE_COLOR.items():
        if r.startswith(k) and (k != "推进" or not r.startswith("推进到身体")):
            return v
    return "c4" if r.startswith("推进到身体") else "c0"


segs = [json.load(open(f, encoding="utf-8")) for f in glob.glob(os.path.join(HERE, "segments", "P*.json"))]
segs.sort(key=lambda s: s["p"])
summ = json.load(open(os.path.join(HERE, "summary.json"), encoding="utf-8"))
# 长片（P25–P32，音声为主）：只有标签 + 概述，不逐拍拆；字段见 longs/README 或 拆段说明.md 末节
longs = [json.load(open(f, encoding="utf-8")) for f in glob.glob(os.path.join(HERE, "longs", "P*.json"))]
longs.sort(key=lambda s: s["p"])


# 第二轮加细（11-12）：detail/PN.json = 按镜头切点的细时间轴 + 拆解；ours.json = 艾琳娜/星璃脚本同口径录入。做法见 加细说明.md
details = {}
for f in glob.glob(os.path.join(HERE, "detail", "P*.json")):
    d = json.load(open(f, encoding="utf-8")); details[d["p"]] = d
ours = json.load(open(os.path.join(HERE, "ours.json"), encoding="utf-8"))
CATS = ["开场", "接触", "升温", "脱衣拉扯", "落点", "过场"]
CAT_CLS = {"开场": "k1", "接触": "k2", "升温": "k3", "脱衣拉扯": "k4", "落点": "k5", "过场": "k0"}
QT_ABBR = {"点": "点", "滑": "滑", "长按": "按", "气泡": "泡", "选项": "选", "连打": "连"}
LV = ["无", "轻", "中", "高"]


def cat_share(ticks, dur):
    tot = sum(t["t1"] - t["t0"] for t in ticks) or dur or 1
    return {c: round(100 * sum(t["t1"] - t["t0"] for t in ticks if t["cat"] == c) / tot) for c in CATS}


def qtes(ticks):
    return [q for t in ticks for q in t["qte"]]


def first_cat(ticks, cat):
    for t in ticks:
        if t["cat"] == cat:
            return t["t0"]
    return None


def peak(ticks):
    """最高接触档和它第一次出现的秒数。"""
    m = max((t["contact"]["lv"] for t in ticks), default=0)
    return m, next((t["t0"] for t in ticks if t["contact"]["lv"] == m), None)


def tl_bar(ticks, dur, pid, link=True):
    """横向时间轴：每拍一格（宽度=时长，颜色=cat），互动点竖线叠在上面，情绪节点小三角；点一格跳到细轴表对应行。"""
    cells = []
    for i, t in enumerate(ticks, 1):
        w = t["t1"] - t["t0"]
        tip = f'{mmss(t["t0"])}–{mmss(t["t1"])} {t["cat"]}｜{t["shot"]}·{t["cam"]}｜{t["act"]}'
        attr = f' href="#{pid}t{i}" data-go="{pid}t{i}"' if link else ""
        cells.append(f'<a class="tc {CAT_CLS[t["cat"]]}" style="flex:{w}"{attr} title="{e(tip)}"></a>')
    marks = []
    for t in ticks:
        for q in t["qte"]:
            marks.append(f'<span class="qm" style="left:{100 * q["t"] / dur:.2f}%" title="{e(mmss(q["t"]) + " 互动·" + q["type"])}">{e(QT_ABBR.get(q["type"], "?"))}</span>')
        if t["heat"]:
            marks.append(f'<span class="hm" style="left:{100 * t["t0"] / dur:.2f}%" title="{e(mmss(t["t0"]) + " 升温节点：" + t["heat"])}">▲</span>')
    step = 10 if dur <= 60 else 30
    ruler = "".join(f'<span style="left:{100 * x / dur:.2f}%">{mmss(x) if dur > 60 else str(x) + "s"}</span>' for x in range(0, int(dur) + 1, step))
    return f'<div class="tl"><div class="tlm">{"".join(marks)}</div><div class="tlb">{"".join(cells)}</div><div class="tlr">{ruler}</div></div>'


def tick_rows(ticks, p, pid, with_img=True):
    out = []
    for i, t in enumerate(ticks, 1):
        img = thumb(p, t["t0"] + (t["t1"] - t["t0"]) / 2) if with_img else ""
        c = t["contact"]
        q = "、".join(f'{mmss(x["t"])} {x["type"]}' for x in t["qte"])
        out.append(
            f'<tr id="{pid}t{i}"><td class="n">{i}</td><td class="tm">{mmss(t["t0"])}–{mmss(t["t1"])}<br><small>{t["t1"] - t["t0"]} 秒</small></td>'
            + (f'<td class="th">{"<img src=" + chr(34) + img + chr(34) + " alt=" + chr(34) + chr(34) + " loading=lazy>" if img else ""}</td>' if with_img else "")
            + f'<td><span class="ck {CAT_CLS[t["cat"]]}">{e(t["cat"])}</span><br>{e(t["shot"])}<br><small>{e(t["cam"])}</small></td>'
            f'<td><b>{e(t["who"])}</b>　{e(t["act"])}</td>'
            f'<td>{("<span class=lv" + str(c["lv"]) + ">" + LV[c["lv"]] + "</span> " + e(c["part"])) if c["lv"] else "—"}</td>'
            f'<td class="nm">{(str(t["line"]) + " 秒<br><small>" + e(t["line_by"]) + "</small>") if t["line"] else "—"}</td>'
            f'<td>{("<span class=q>" + e(q) + "</span>") if q else ""}{("<div class=sub>" + e(t["pause"]) + "</div>") if t["pause"] else ""}</td>'
            f'<td>{("<span class=ht>▲ " + e(t["heat"]) + "</span>") if t["heat"] else ""}</td></tr>')
    return "".join(out)


TICK_HEAD = '<thead><tr><th>#</th><th>时间</th>{img}<th>段·景别·机位</th><th>谁主动 · 动作</th><th>身体接触</th><th>台词</th><th>互动 / 停顿</th><th>情绪升温节点</th></tr></thead>'


def qmix(qs):
    c = {}
    for q in qs:
        c[q["type"]] = c.get(q["type"], 0) + 1
    return " ".join(f"{k}{v}" for k, v in c.items()) or "—"


def detail_block(s):
    d = details.get(s["p"])
    if not d:
        return '<p class="note">（这段的细时间轴还没做。）</p>'
    pid = f'p{s["p"]}'
    tk = d["ticks"]; dur = s["dur"]; sh = cat_share(tk, dur); qs = qtes(tk); pk, pkt = peak(tk)
    shots = len(tk)
    land = first_cat(tk, "落点")
    share_tb = "".join(f'<span><i class="ck {CAT_CLS[c]}">{c}</i> {sh[c]}%</span>' for c in CATS)
    facts = (f'<div class="tags"><span>首次接触 {("约 " + str(d["first_contact"]) + " 秒") if d["first_contact"] is not None else "无"}</span>'
             f'<span>首个互动点 {("约 " + str(d["first_qte"]) + " 秒") if d["first_qte"] is not None else "无"}</span>'
             f'<span>互动 {len(qs)} 个：{e(qmix(qs))}</span><span>最高接触：{LV[pk]}档（约 {pkt} 秒起）</span>'
             f'<span>第一个落点：{("约 " + mmss(land) + "（全片 " + str(round(100 * land / dur)) + "% 处）") if land is not None else "无"}</span>'
             f'<span>{shots} 拍，平均 {dur / max(shots, 1):.1f} 秒一拍</span><span>情绪节点 {sum(1 for t in tk if t["heat"])} 个</span></div>')
    ana = (f'<div class="ana"><div><h4>节拍占比</h4><div class="tags shr">{share_tb}</div>{facts}</div>'
           f'<div><h4>镜头语言</h4>{ul(d["camera"])}</div><div><h4>可以借鉴</h4>{ul(d["borrow"])}</div>'
           f'<div><h4>对调了什么</h4><p>{e(d["swap"])}</p>{("<p class=note>拿不准：" + e(d["doubt"]) + "</p>") if d["doubt"] else ""}</div></div>')
    return (f'<h3>细时间轴（按镜头切点，{len(tk)} 拍；点色带任一格跳到下面对应行）</h3>{tl_bar(tk, dur, pid)}'
            f'<h3>拆解</h3>{ana}'
            f'<details class="dt"><summary>展开细轴表（{len(tk)} 拍，每拍一张抽帧）</summary><div class="scroll"><table class="ticks">{TICK_HEAD.format(img="<th>画面</th>")}<tbody>{tick_rows(tk, s["p"], pid)}</tbody></table></div></details>')


def cross_table():
    import statistics as st
    rows_, agg = [], {k: [] for k in ["fc", "fq", "nq", "land", "avg"] + CATS}
    for s in segs:
        d = details.get(s["p"])
        if not d:
            continue
        tk = d["ticks"]; dur = s["dur"]; sh = cat_share(tk, dur); qs = qtes(tk); pk, pkt = peak(tk)
        land = first_cat(tk, "落点"); avg = dur / len(tk)
        gaps = [b["t"] - a["t"] for a, b in zip(qs, qs[1:])]
        for k, v in (("fc", d["first_contact"]), ("fq", d["first_qte"]), ("nq", len(qs)), ("avg", avg), ("land", round(100 * land / dur) if land is not None else None)):
            if v is not None: agg[k].append(v)
        for c in CATS: agg[c].append(sh[c])
        dv = lambda v: v if v is not None else 9999
        rows_.append(
            f'<tr><td data-v="{s["p"]}"><a href="#p{s["p"]}">P{s["p"]:02d}</a></td><td>{e(s["title"])}</td><td data-v="{dur}">{mmss(dur)}</td>'
            f'<td data-v="{dv(d["first_contact"])}">{d["first_contact"] if d["first_contact"] is not None else "—"}</td>'
            f'<td data-v="{dv(d["first_qte"])}">{d["first_qte"] if d["first_qte"] is not None else "—"}</td>'
            f'<td data-v="{len(qs)}">{len(qs)}<br><small>{e(qmix(qs))}</small></td>'
            f'<td data-v="{st.median(gaps) if gaps else 9999}">{(str(round(st.median(gaps))) + " 秒") if gaps else "—"}</td>'
            + "".join(f'<td data-v="{sh[c]}">{sh[c]}%</td>' for c in CATS)
            + f'<td data-v="{dv(land)}">{(mmss(land) + "<br><small>" + str(round(100 * land / dur)) + "%</small>") if land is not None else "—"}</td>'
            f'<td data-v="{pk}">{LV[pk]}<br><small>{pkt} 秒</small></td><td data-v="{avg:.1f}">{avg:.1f}</td>'
            f'<td><div class="mini-tl">{tl_bar(tk, dur, "p" + str(s["p"]), link=False)}</div></td></tr>')
    med = lambda k, suf="": (f'{st.median(agg[k]):.0f}{suf}' if agg[k] else "—")
    avg_med = f'{st.median(agg["avg"]):.1f}' if agg["avg"] else "—"
    foot = (f'<tr class="med"><td colspan="3">中位数（{len(agg["nq"])} 段）</td><td>{med("fc")}</td><td>{med("fq")}</td><td>{med("nq")}</td><td></td>'
            + "".join(f"<td>{med(c, '%')}</td>" for c in CATS) + f'<td>{med("land", "%")}</td><td></td><td>{avg_med}</td><td></td></tr>')
    head = ('<thead><tr><th>段</th><th>标题</th><th>时长</th><th>首接触(秒)</th><th>首互动(秒)</th><th>互动数·类型</th><th>互动间隔中位</th>'
            + "".join(f"<th>{c}</th>" for c in CATS) + '<th>第一个落点</th><th>最高接触</th><th>秒/拍</th><th>时间轴缩略</th></tr></thead>')
    return f'<div class="scroll"><table id="cx" class="sortable">{head}<tbody>{"".join(rows_)}</tbody><tfoot>{foot}</tfoot></table></div>', agg


def ours_block(agg):
    import statistics as st
    med = {c: (st.median(agg[c]) if agg[c] else 0) for c in CATS}
    refbar = "".join(f'<span class="tc {CAT_CLS[c]}" style="flex:{max(med[c], 0.01)}" title="{c} {med[c]:.0f}%"></span>' for c in CATS)
    out = [f'<div class="card"><h4>参考片 24 段中位（只看比例）</h4><div class="tl"><div class="tlb">{refbar}</div></div>'
           f'<p class="note">{" · ".join(f"{c} {med[c]:.0f}%" for c in CATS)}</p></div>']
    trs = []
    for h in ours["heroes"]:
        tk = h["ticks"]; sh = cat_share(tk, h["dur"]); qs = qtes(tk)
        fc = next((t["t0"] for t in tk if t["contact"]["lv"] > 0), None)
        gaps = [b["t"] - a["t"] for a, b in zip(qs, qs[1:])]
        out.append(f'<div class="card" id="our-{h["key"]}"><h4>{e(h["name"])}　<small>{h["dur"]} 秒（不含定格）· 母本 {e(h["mother"])}</small></h4>'
                   f'{tl_bar(tk, h["dur"], "our" + h["key"])}'
                   f'<details class="dt"><summary>展开逐拍（{len(tk)} 拍，来源 {e(h["src"])}）</summary><div class="scroll"><table class="ticks">{TICK_HEAD.format(img="")}<tbody>{tick_rows(tk, 0, "our" + h["key"], with_img=False)}</tbody></table></div></details></div>')
        trs.append(f'<tr><td>{e(h["name"])}</td><td>{h["dur"]}</td><td>{fc}（{round(100 * fc / h["dur"])}%）</td><td>{qs[0]["t"] if qs else "—"}</td>'
                   f'<td>{len(qs)}<br><small>{e(qmix(qs))}</small></td><td>{(str(round(st.median(gaps))) + " 秒") if gaps else "—"}</td>'
                   + "".join(f"<td>{sh[c]}%</td>" for c in CATS) + "</tr>")
    m0 = lambda k: (f"{st.median(agg[k]):.0f}" if agg[k] else "—")
    trs.append(f'<tr class="med"><td>参考片中位</td><td>—</td><td>{m0("fc")} 秒</td><td>{m0("fq")} 秒</td><td>{m0("nq")}</td><td></td>'
               + "".join(f"<td>{med[c]:.0f}%</td>" for c in CATS) + "</tr>")
    tb = ('<div class="scroll"><table><thead><tr><th></th><th>时长</th><th>首接触</th><th>首互动(秒)</th><th>互动数·类型</th><th>互动间隔</th>'
          + "".join(f"<th>{c}</th>" for c in CATS) + f'</tr></thead><tbody>{"".join(trs)}</tbody></table></div>')
    adv = "".join(f'<tr><td>{e(a["who"])}</td><td>{e(a["what"])}</td><td>{e(a["ref"])}</td><td>{e(a["how"])}</td></tr>' for a in ours.get("advice", []))
    advt = (f'<h3>逐条怎么用</h3><div class="scroll"><table><thead><tr><th>给谁</th><th>参考片的做法（数据）</th><th>出处</th><th>我们怎么用</th></tr></thead><tbody>{adv}</tbody></table></div>' if adv else "")
    return "".join(out) + tb + advt


def yn(v):
    if v is True: return "有"
    if v in (False, None, ""): return "无"
    return str(v)


def has(v):
    return "0" if v in (False, None, "") or str(v).startswith("无") else "1"


def ul(items):
    return "<ul>" + "".join(f"<li>{e(x)}</li>" for x in items) + "</ul>"


rows = []
for s in segs:
    t = s["tags"]
    fi = t.get("首互动")
    split = " · ".join(f"{k} {v}%" for k, v in s["split"])
    rows.append(
        f'<tr data-strip="{has(t["脱衣"])}" data-touch="{has(t["亲密"])}">'
        f'<td data-v="{s["p"]}"><a href="#p{s["p"]}">P{s["p"]:02d}</a></td><td>{e(s["title"])}</td>'
        f'<td data-v="{s["dur"]}">{mmss(s["dur"])}</td><td>{e(split)}</td>'
        f'<td data-v="{t["互动点"]}">{t["互动点"]}</td><td data-v="{fi if fi is not None else 999}">{("约 " + str(fi) + " 秒") if fi is not None else "无"}</td>'
        f'<td>{e(yn(t["脱衣"]))}</td><td>{e(yn(t["亲密"]))}</td><td>{e(t["档位"])}</td><td>{e(t["落点"])}</td><td>{e(s["scene"])}</td></tr>')
for s in longs:
    t = s["tags"]; fi = t.get("首互动")
    split = " · ".join(f"{k} {v}%" for k, v in s["split"])
    rows.append(
        f'<tr data-strip="{has(t["脱衣"])}" data-touch="{has(t["亲密"])}" class="long">'
        f'<td data-v="{s["p"]}"><a href="#p{s["p"]}">P{s["p"]:02d}</a></td><td>{e(s["title"])}<br><small>长片·只有概述</small></td>'
        f'<td data-v="{s["dur"]}">{mmss(s["dur"])}</td><td>{e(split)}</td>'
        f'<td data-v="{t["互动点"]}">{t["互动点"]}</td><td data-v="{fi if fi is not None else 999}">{("约 " + str(fi) + " 秒") if fi is not None else "无"}</td>'
        f'<td>{e(yn(t["脱衣"]))}</td><td>{e(yn(t["亲密"]))}</td><td>{e(t["档位"])}</td><td>{e(t["落点"])}</td><td>{e(s["scene"])}</td></tr>')

long_secs = []
for s in longs:
    t = s["tags"]
    imgs = "".join(f'<img src="{im}" alt="">' for im in (thumb(s["p"], x, s.get("step", 4)) for x in s.get("thumbs", [])) if im)
    long_secs.append(
        f'<section id="p{s["p"]}" class="card"><h3>P{s["p"]:02d} · {e(s["title"])}　<small>{mmss(s["dur"])}</small></h3>'
        f'<div class="tags"><span>互动点 {t["互动点"]} 个</span><span>亲密档位：{e(t["档位"])}</span><span>场景：{e(s["scene"])}</span>'
        f'<span>脱衣/拉扯：{e(yn(t["脱衣"]))}</span><span>落点：{e(t["落点"])}</span></div>'
        f'<div class="lthumbs">{imgs}</div>{ul(s["summary"])}</section>')

secs = []
for s in segs:
    t = s["tags"]
    bar = "".join(f'<span class="seg s{i}" style="flex:{v}" title="{e(k)} {v}%">{e(k)} {v}%</span>' for i, (k, v) in enumerate(s["split"]))
    stage = " → ".join(n for n, k in (("互动", "互动"), ("脱衣", "脱衣"), ("亲密接触", "亲密")) if has(t[k]) == "1")
    br = []
    for i, b in enumerate(s["beats"], 1):
        t0, t1, who, act, shot, line, qte, role, why = b
        img = thumb(s["p"], t0 + (t1 - t0) / 3)
        br.append(
            f'<tr><td class="n">{i}</td><td class="tm">约 {mmss(t0)}–{mmss(t1)}<br><small>{t1 - t0} 秒</small></td>'
            f'<td class="th">{f"<img src={chr(34)}{img}{chr(34)} alt={chr(34)}{chr(34)} loading=lazy>" if img else ""}</td>'
            f'<td><b>{e(who)}</b>　{e(act)}<div class="sub">景别：{e(shot)}<br>台词：{e(line)}'
            f'{("<br><span class=q>互动点：" + e(qte) + "</span>") if qte else ""}</div></td>'
            f'<td><span class="role {role_cls(role)}">{e(role)}</span><div>{e(why)}</div></td><td class="blank"></td></tr>')
    secs.append(
        f'<section id="p{s["p"]}"><h2>P{s["p"]:02d} · {e(s["title"])}</h2>'
        f'<div class="tags"><span>三段式：{e(stage)}</span><span>时长 {mmss(s["dur"])}</span><span>互动点 {t["互动点"]} 个</span>'
        f'<span>亲密档位：{e(t["档位"])}</span><span>场景：{e(s["scene"])}</span><span>脱衣/拉扯：{e(yn(t["脱衣"]))}</span><span>落点：{e(t["落点"])}</span></div>'
        f'<div class="bar">{bar}</div><p class="note">{e(s["note"])}</p>'
        f'{detail_block(s)}'
        f'<details class="dt"><summary>第一轮逐拍表（{len(s["beats"])} 拍，含「为什么有效」和替换栏）</summary>'
        f'<div class="scroll"><table class="beats"><thead><tr><th>拍</th><th>时间（约数）</th><th>画面</th><th>① 参考脚本</th><th>② 拆解</th><th>③ 替换成我们的英雄（留空）</th></tr></thead>'
        f'<tbody>{"".join(br)}</tbody></table></div></details><p><a href="#top">回到总览</a> · <a href="#cross">跨片段对比</a></p></section>')


def stats():
    """时长占比的共性：按 split 名称汇总，算出现段数、中位数、范围；另算首个互动点和互动点个数。"""
    import statistics as st
    names = ["互动", "拉扯衣服", "亲密接触", "过场黑场", "空镜和黑场", "音声和卡面"]
    out = []
    for n in names:
        v = [dict(s["split"]).get(n) for s in segs]; v = [x for x in v if x]
        if v:
            out.append(f"<tr><td>{e(n)}</td><td>{len(v)} / {len(segs)}</td><td>{st.median(v):.0f}%</td><td>{min(v)}–{max(v)}%</td></tr>")
    fi = [s["tags"].get("首互动") for s in segs if s["tags"].get("首互动") is not None]
    cnt = [s["tags"]["互动点"] for s in segs]
    du = [s["dur"] for s in segs]
    extra = (f"<tr><td>首个互动点</td><td>{len(fi)} / {len(segs)}</td><td>约 {st.median(fi):.0f} 秒</td><td>{min(fi)}–{max(fi)} 秒</td></tr>" if fi else "")
    extra += f"<tr><td>互动点个数</td><td>{len(segs)} 段</td><td>{st.median(cnt):.0f} 个</td><td>{min(cnt)}–{max(cnt)} 个</td></tr>"
    extra += f"<tr><td>整段时长</td><td>{len(segs)} 段</td><td>{mmss(st.median(du))}</td><td>{mmss(min(du))}–{mmss(max(du))}</td></tr>"
    return "".join(out) + extra


def role_stats():
    """按每拍的「作用」汇总时长占比：建立关系≈开场，升温+推进≈升温，推进到身体≈拉扯/贴身，落点，过场。"""
    import statistics as st
    groups = [("开场（建立关系）", ("建立关系",)), ("升温（升温 + 推进）", ("升温", "推进")),
              ("拉扯 / 贴身（推进到身体）", ("推进到身体",)), ("落点", ("落点",)), ("过场", ("过场",))]
    def grp(r):
        if r.startswith("推进到身体"): return "推进到身体"
        for k in ("建立关系", "升温", "推进", "落点", "过场"):
            if r.startswith(k): return k
    rows_ = []
    for name, keys in groups:
        v = []
        for s in segs:
            tot = sum(b[1] - b[0] for b in s["beats"]) or 1
            v.append(round(100 * sum(b[1] - b[0] for b in s["beats"] if grp(b[7]) in keys) / tot))
        q = st.quantiles(v, n=4)
        rows_.append(f"<tr><td>{e(name)}</td><td>{st.median(v):.0f}%</td><td>{q[0]:.0f}–{q[2]:.0f}%</td><td>{min(v)}–{max(v)}%</td></tr>")
    return "".join(rows_)


cross_html, AGG = cross_table()
LEGEND = ('<div class="lg">' + "".join(f'<span><i class="{CAT_CLS[c]}"></i>{c}</span>' for c in CATS)
          + '<span><b class="qm s">点</b>互动点（点 / 滑 / 按=长按 / 泡=对话气泡 / 选=选项 / 连=连打）</span><span><b class="hm s">▲</b>情绪升温节点</span></div>')
moth = "".join(f"<tr><td>{e(k)}</td><td>{e(v[0])}</td><td>{e(v[1])}</td></tr>" for k, v in summ["母本"].items())
page = f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>恋与深空脚本拆解库</title><style>
:root{{--bg:#f6f4ef;--card:#fff;--ink:#1e2430;--mute:#667085;--line:#ddd8cc;--acc:#8a5a2b;--c0:#9aa1ab;--c1:#3f6f8f;--c2:#b0702a;--c3:#6b6fb5;--c4:#b0457a;--c5:#3d8a5f}}
@media (prefers-color-scheme:dark){{:root:not([data-theme="light"]){{--bg:#14171c;--card:#1c2027;--ink:#e6e8ec;--mute:#98a2b3;--line:#2e343e;--acc:#d9a066}}}}
:root[data-theme="dark"]{{--bg:#14171c;--card:#1c2027;--ink:#e6e8ec;--mute:#98a2b3;--line:#2e343e;--acc:#d9a066}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.65 "Microsoft YaHei","PingFang SC",system-ui,sans-serif}}
main{{max-width:1280px;margin:0 auto;padding:24px 16px 80px}}h1{{font-size:26px;margin:0 0 4px}}h2{{font-size:20px;margin:36px 0 8px;border-left:4px solid var(--acc);padding-left:10px}}h3{{font-size:16px;margin:20px 0 6px}}
.lead{{color:var(--mute);margin:0 0 14px}}.warn{{background:var(--card);border:1px solid var(--acc);border-radius:8px;padding:10px 14px;margin:12px 0}}
.card{{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px 16px;margin:12px 0}}
.scroll{{overflow-x:auto}}table{{border-collapse:collapse;width:100%;background:var(--card)}}th,td{{border:1px solid var(--line);padding:6px 9px;vertical-align:top;text-align:left}}
th{{background:var(--bg);font-weight:600;white-space:nowrap}}#ov th{{cursor:pointer}}#ov td{{font-size:14px}}
.beats{{min-width:980px}}.beats .n{{width:34px;text-align:center}}.beats .tm{{width:104px;white-space:nowrap;font-variant-numeric:tabular-nums}}.beats .th{{width:92px;padding:3px}}.beats img{{display:block;width:84px;border-radius:4px}}
.beats td:nth-child(4){{width:36%}}.beats td:nth-child(5){{width:26%}}.blank{{min-width:180px;background:repeating-linear-gradient(135deg,transparent 0 9px,var(--line) 9px 10px)}}
.sub{{color:var(--mute);font-size:13.5px;margin-top:4px}}.q{{color:var(--acc);font-weight:600}}small{{color:var(--mute)}}
.role{{display:inline-block;color:#fff;border-radius:4px;padding:0 7px;font-size:13px;margin-bottom:3px}}.c0{{background:var(--c0)}}.c1{{background:var(--c1)}}.c2{{background:var(--c2)}}.c3{{background:var(--c3)}}.c4{{background:var(--c4)}}.c5{{background:var(--c5)}}
.tags{{display:flex;flex-wrap:wrap;gap:6px;margin:6px 0}}.tags span{{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:1px 10px;font-size:13.5px}}
.bar{{display:flex;height:26px;border-radius:6px;overflow:hidden;margin:8px 0;font-size:12.5px;color:#fff}}.seg{{display:flex;align-items:center;justify-content:center;white-space:nowrap;overflow:hidden;min-width:0}}
.s0{{background:var(--c2)}}.s1{{background:var(--c4)}}.s2{{background:var(--c5)}}.s3{{background:var(--c0)}}.s4{{background:var(--c1)}}
:root{{--k0:#9aa1ab;--k1:#3f6f8f;--k2:#2f9c9a;--k3:#c98a2e;--k4:#b0457a;--k5:#3d8a5f;--qm:#d23b3b}}
.k0{{background:var(--k0)}}.k1{{background:var(--k1)}}.k2{{background:var(--k2)}}.k3{{background:var(--k3)}}.k4{{background:var(--k4)}}.k5{{background:var(--k5)}}
.tl{{position:relative;margin:4px 0 6px;padding-top:18px}}.tlb{{display:flex;height:30px;border-radius:5px;overflow:hidden;gap:1px;background:var(--line)}}
.tc{{display:block;min-width:2px;cursor:pointer;opacity:.92}}.tc:hover{{opacity:1;outline:2px solid var(--ink);outline-offset:-2px}}
.tlm{{position:absolute;left:0;right:0;top:0;height:48px;pointer-events:none}}
.qm{{position:absolute;top:0;transform:translateX(-50%);background:var(--qm);color:#fff;font-size:10.5px;line-height:15px;padding:0 2px;border-radius:3px;pointer-events:auto}}
.qm::after{{content:"";position:absolute;left:50%;top:15px;width:2px;height:31px;background:var(--qm);transform:translateX(-50%)}}
.hm{{position:absolute;top:34px;transform:translateX(-50%);color:#fff;font-size:11px;text-shadow:0 0 2px #000;pointer-events:auto}}
.tlr{{position:relative;height:16px;font-size:11px;color:var(--mute)}}.tlr span{{position:absolute;transform:translateX(-50%);top:1px}}.tlr span:first-child{{transform:none}}
.lg{{display:flex;flex-wrap:wrap;gap:6px 14px;font-size:13px;margin:6px 0}}.lg i{{display:inline-block;width:14px;height:14px;border-radius:3px;vertical-align:-2px;margin-right:4px}}
.qm.s,.hm.s{{position:static;transform:none;display:inline-block;margin-right:4px}}.qm.s::after{{display:none}}.hm.s{{color:var(--qm);text-shadow:none}}
.ck{{display:inline-block;color:#fff;border-radius:4px;padding:0 6px;font-size:12.5px}}
.ticks{{min-width:1000px}}.ticks .n{{width:30px;text-align:center}}.ticks .tm{{width:90px;white-space:nowrap;font-variant-numeric:tabular-nums}}.ticks .th{{width:92px;padding:3px}}.ticks img{{display:block;width:84px;border-radius:4px}}.ticks td{{font-size:13.5px}}.ticks .nm{{white-space:nowrap}}
.ticks tr.hit td{{background:color-mix(in srgb,var(--qm) 18%,var(--card))}}
.lv1,.lv2,.lv3{{display:inline-block;border-radius:3px;padding:0 5px;font-size:12px;color:#fff}}.lv1{{background:#7a9cb8}}.lv2{{background:#c98a2e}}.lv3{{background:#b0457a}}
.ht{{color:var(--qm);font-weight:600}}details.dt{{margin:8px 0}}details.dt summary{{cursor:pointer;color:var(--acc);font-weight:600;padding:4px 0}}
.ana{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(280px,100%),1fr));gap:10px 18px;background:var(--card);border:1px solid var(--line);border-radius:10px;padding:10px 14px}}
.ana h4,.card h4{{margin:4px 0;font-size:14.5px}}.ana ul{{margin:4px 0;padding-left:18px}}.shr i{{font-style:normal}}.ana li{{font-size:14px}}
table.mini td{{white-space:nowrap;font-size:13px;padding:3px 6px}}#cx td,#cx th{{font-size:13px;white-space:nowrap}}#cx th{{cursor:pointer}}#cx .mini-tl{{width:220px}}#cx .mini-tl .tl{{padding-top:16px;margin:0}}#cx .mini-tl .tlb{{height:14px}}#cx .mini-tl .tlr{{display:none}}#cx .mini-tl .hm{{display:none}}#cx .mini-tl .qm{{font-size:0;padding:0 1px;line-height:12px}}#cx .mini-tl .qm::after{{top:12px;height:14px}}
tr.med td{{font-weight:600;background:var(--bg)}}
@media (max-width:640px){{h2{{font-size:18px}}.ana{{grid-template-columns:minmax(0,1fr)}}.ana>div{{min-width:0}}.tlb{{height:24px}}}}
.note{{color:var(--mute);margin:6px 0 10px}}.lthumbs{{display:flex;gap:6px;flex-wrap:wrap;margin:6px 0}}.lthumbs img{{width:84px;border-radius:4px}}tr.long td{{color:var(--mute)}}.flt label{{margin-right:14px}}a{{color:var(--acc)}}li{{margin:3px 0}}
</style></head><body><main id="top">
<h1>恋与深空脚本拆解库</h1>
<p class="lead">{e(summ["lead"])}</p>
<div class="warn">{e(summ["status"])}</div>

<h2>先看这一条：主动方要对调</h2><div class="card">{ul(summ["对调"])}</div>

<h2>总览（点表头排序）</h2>
<div class="flt"><label><input type="checkbox" id="fs"> 只看有脱衣/拉扯的</label><label><input type="checkbox" id="ft"> 只看有亲密接触的</label></div>
<div class="scroll"><table id="ov"><thead><tr><th>段</th><th>标题</th><th>时长</th><th>各部分占比</th><th>互动点</th><th>首个互动点</th><th>脱衣/拉扯</th><th>亲密接触</th><th>亲密档位</th><th>落点</th><th>场景</th></tr></thead><tbody>{"".join(rows)}</tbody></table></div>

<h2 id="cross">跨片段对比（细时间轴，{len(details)} 段，点表头排序）</h2>
<p class="note">{e(summ.get("细轴说明", ""))}</p>{LEGEND}
{cross_html}
<div class="card"><h3>从这张表读出来的</h3>{ul(summ.get("跨片段结论", []))}</div>

<h2 id="ours">我们艾琳娜 / 星璃怎么用</h2>
<p class="note">{e(summ.get("我们说明", ""))}</p>{LEGEND}
{ours_block(AGG)}

<h2>反复出现的套路</h2><div class="card">
<h3>开场怎么进</h3>{ul(summ["套路"]["开场"])}<h3>台词多长</h3>{ul(summ["套路"]["台词"])}
<h3>互动点怎么放</h3>{ul(summ["套路"]["互动点"])}<h3>拉扯衣服怎么写</h3>{ul(summ["套路"].get("拉扯衣服", []))}<h3>怎么收尾</h3>{ul(summ["套路"]["收尾"])}</div>

<h2>时长占比的共性（由各段数据自动算出）</h2>
<p class="note">{e(summ.get("占比说明", ""))}</p>
<h3>按「开场 / 升温 / 拉扯 / 落点」分（每拍的作用时长占整段）</h3><div class="scroll"><table><thead><tr><th>部分</th><th>中位数</th><th>中间一半的段落在</th><th>最小–最大</th></tr></thead><tbody>{role_stats()}</tbody></table></div><h3>按段落结构分（互动 / 拉扯衣服 / 亲密接触 / 黑场）</h3><div class="scroll"><table><thead><tr><th>部分</th><th>出现段数</th><th>中位数</th><th>范围</th></tr></thead><tbody>{stats()}</tbody></table></div>

<h2>给我们的英雄挑母本</h2>
<div class="scroll"><table><thead><tr><th>我们的哪一段</th><th>推荐母本</th><th>为什么</th></tr></thead><tbody>{moth}</tbody></table></div>

<h2>怎么读下面的逐段表</h2><div class="card">{ul(summ.get("细轴读法", []) + summ["读法"])}{LEGEND}</div>
{"".join(secs)}
<h2 id="longs">长片（音声为主，只做概述）</h2><p class="note">{e(summ.get("长片说明", ""))}</p>
{"".join(long_secs)}
</main><script>
const tb=document.querySelector('#ov tbody');let dir=1,last=-1;
document.querySelectorAll('#ov th').forEach((th,i)=>th.onclick=()=>{{dir=(last===i)?-dir:1;last=i;
 const key=r=>{{const c=r.children[i];const v=c.dataset.v;return v!==undefined?parseFloat(v):c.textContent}};
 [...tb.rows].sort((a,b)=>{{const x=key(a),y=key(b);return (typeof x==='number'?x-y:String(x).localeCompare(String(y),'zh'))*dir}}).forEach(r=>tb.appendChild(r))}});
const fs=document.getElementById('fs'),ft=document.getElementById('ft');
const f=()=>[...tb.rows].forEach(r=>r.style.display=((fs.checked&&r.dataset.strip!=='1')||(ft.checked&&r.dataset.touch!=='1'))?'none':'');
fs.onchange=ft.onchange=f;
const cx=document.querySelector('#cx tbody');let cd=1,cl=-1;
document.querySelectorAll('#cx thead th').forEach((th,i)=>th.onclick=()=>{{cd=(cl===i)?-cd:1;cl=i;
 const key=r=>{{const c=r.children[i];const v=c.dataset.v;return v!==undefined?parseFloat(v):c.textContent}};
 [...cx.rows].sort((a,b)=>{{const x=key(a),y=key(b);return (typeof x==='number'?x-y:String(x).localeCompare(String(y),'zh'))*cd}}).forEach(r=>cx.appendChild(r))}});
document.addEventListener('click',ev=>{{const a=ev.target.closest('a[data-go]');if(!a)return;ev.preventDefault();
 const row=document.getElementById(a.dataset.go);if(!row)return;const dt=row.closest('details');if(dt)dt.open=true;
 document.querySelectorAll('tr.hit').forEach(r=>r.classList.remove('hit'));row.classList.add('hit');
 row.scrollIntoView({{behavior:'smooth',block:'center'}});const sc=row.closest('.scroll');if(sc)sc.scrollLeft=0;}});
</script></body></html>"""
open(OUT, "w", encoding="utf-8").write(page)
print("segments:", len(segs), "| beats:", sum(len(s["beats"]) for s in segs), "| size KB:", os.path.getsize(OUT) // 1024, "|", os.path.abspath(OUT))
