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
OUT = os.path.join(HERE, "..", "恋与深空脚本拆解库.html")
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
        f'<div class="scroll"><table class="beats"><thead><tr><th>拍</th><th>时间（约数）</th><th>画面</th><th>① 参考脚本</th><th>② 拆解</th><th>③ 替换成我们的英雄（留空）</th></tr></thead>'
        f'<tbody>{"".join(br)}</tbody></table></div><p><a href="#top">回到总览</a></p></section>')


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
.note{{color:var(--mute);margin:6px 0 10px}}.lthumbs{{display:flex;gap:6px;flex-wrap:wrap;margin:6px 0}}.lthumbs img{{width:84px;border-radius:4px}}tr.long td{{color:var(--mute)}}.flt label{{margin-right:14px}}a{{color:var(--acc)}}li{{margin:3px 0}}
</style></head><body><main id="top">
<h1>恋与深空脚本拆解库</h1>
<p class="lead">{e(summ["lead"])}</p>
<div class="warn">{e(summ["status"])}</div>

<h2>先看这一条：主动方要对调</h2><div class="card">{ul(summ["对调"])}</div>

<h2>总览（点表头排序）</h2>
<div class="flt"><label><input type="checkbox" id="fs"> 只看有脱衣/拉扯的</label><label><input type="checkbox" id="ft"> 只看有亲密接触的</label></div>
<div class="scroll"><table id="ov"><thead><tr><th>段</th><th>标题</th><th>时长</th><th>各部分占比</th><th>互动点</th><th>首个互动点</th><th>脱衣/拉扯</th><th>亲密接触</th><th>亲密档位</th><th>落点</th><th>场景</th></tr></thead><tbody>{"".join(rows)}</tbody></table></div>

<h2>反复出现的套路</h2><div class="card">
<h3>开场怎么进</h3>{ul(summ["套路"]["开场"])}<h3>台词多长</h3>{ul(summ["套路"]["台词"])}
<h3>互动点怎么放</h3>{ul(summ["套路"]["互动点"])}<h3>拉扯衣服怎么写</h3>{ul(summ["套路"].get("拉扯衣服", []))}<h3>怎么收尾</h3>{ul(summ["套路"]["收尾"])}</div>

<h2>时长占比的共性（由各段数据自动算出）</h2>
<p class="note">{e(summ.get("占比说明", ""))}</p>
<h3>按「开场 / 升温 / 拉扯 / 落点」分（每拍的作用时长占整段）</h3><div class="scroll"><table><thead><tr><th>部分</th><th>中位数</th><th>中间一半的段落在</th><th>最小–最大</th></tr></thead><tbody>{role_stats()}</tbody></table></div><h3>按段落结构分（互动 / 拉扯衣服 / 亲密接触 / 黑场）</h3><div class="scroll"><table><thead><tr><th>部分</th><th>出现段数</th><th>中位数</th><th>范围</th></tr></thead><tbody>{stats()}</tbody></table></div>

<h2>给我们的英雄挑母本</h2>
<div class="scroll"><table><thead><tr><th>我们的哪一段</th><th>推荐母本</th><th>为什么</th></tr></thead><tbody>{moth}</tbody></table></div>

<h2>怎么读下面的逐段表</h2><div class="card">{ul(summ["读法"])}</div>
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
</script></body></html>"""
open(OUT, "w", encoding="utf-8").write(page)
print("segments:", len(segs), "| beats:", sum(len(s["beats"]) for s in segs), "| size KB:", os.path.getsize(OUT) // 1024, "|", os.path.abspath(OUT))
