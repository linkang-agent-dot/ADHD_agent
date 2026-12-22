# -*- coding: utf-8 -*-
"""生成「X3 英雄头像超框体检 + 修复」单文件 HTML 报告（图片全部 base64 内嵌，可单文件转发）。

用法：python _gen_avatar_circle_report.py

三个数据源：
  DIR     现网工作区（C:\\x3-project\\client ... Character Portraits）
  BAK     08-04 入库版备份（本次改动前的原图）
  NEW_DIR 美术 2026-08-07 重做版（commit 10ceb8122a1，从 origin/dev 取出）
          ⚠️ 这些 PNG 走 **Git LFS**：`git show <ref>:<path>` 只会拿到 130B 指针，
             必须 `git show <ref>:<path> | git lfs smudge > out.png` 才是真图。
备份/新版目录没了就只出还有的列。
"""
import os, sys, base64, io, glob
import numpy as np
from PIL import Image

SCRATCH = r"C:\Users\linkang\AppData\Local\Temp\claude\C--Users-linkang\9f9fd6b8-ab4f-41fc-bf61-e7530bbce406\scratchpad"
DIR = r"C:\x3-project\client\Assets\Res\UI\Spirits\Role\Character Portraits"
BAK = os.path.join(SCRATCH, "backup_portraits")
NEW_DIR = os.path.join(SCRATCH, "upstream_new")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "X3_英雄头像超框体检与修复_20260807.html")
THR = 8

# 本地已裁切、保留（08-07 用户拍板：只修这两张）
LOCAL_FIXED = [
    ("Img_C_H_9_Skin01.png", "皮肤·马戏节琥珀", "07-29 linkang"),
    ("Img_C_H_34_Skin04.png", "皮肤·英雄34 Skin04（兔耳）", "06-30 zengcheng11"),
]
# 08-07 用户拍板：本次不处理，本地裁切已 git restore 还原
SKIPPED = [
    ("Img_C_H_61.png", "本体·英雄61", "07-23 X3NEW-2194 wangjuanhan"),
    ("Img_C_H_60.png", "本体·英雄60", "07-23 X3NEW-2194 wangjuanhan"),
]
# 已被美术 08-07 重做替代，本地裁切已 git restore 还原（废弃）
SUPERSEDED = [
    ("Img_C_H_40_Skin02.png", "皮肤·英雄40 Skin02", "08-04 入库 → 08-07 美术重做"),
    ("Img_C_H_44_Skin01.png", "皮肤·英雄44 Skin01", "08-04 入库 → 08-07 美术重做"),
    ("Img_C_H_51_Skin01.png", "皮肤·英雄51 Skin01", "08-04 入库 → 08-07 美术重做"),
    ("Img_C_H_45_Skin01.png", "皮肤·英雄45 Skin01（女巫帽）", "08-04 入库 → 08-07 美术重做"),
]
SILHOUETTE_RISK = {"Img_C_H_34_Skin04.png"}
REF_OK = ["Img_C_H_59_Skin01.png", "Img_C_H_40_Skin01.png"]
ALL_TOUCHED = [f[0] for f in LOCAL_FIXED + SUPERSEDED + SKIPPED]


def measure(a, w, h):
    cx, cy = (w - 1) / 2.0, (h - 1) / 2.0
    r = min(w, h) / 2.0
    yy, xx = np.mgrid[0:h, 0:w]
    d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
    vis = a > THR
    if not vis.any():
        return 0.0, 0.0, 0.0
    low = yy >= cy
    vl = vis & low
    return (100.0 * (vis & (d > r)).sum() / vis.sum(),
            100.0 * ((vis & (d > r)) & low).sum() / vl.sum() if vl.any() else 0.0,
            float(d[vis].max() / r))


def b64(path, size=220):
    im = Image.open(path).convert("RGBA").resize((size, size), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def stats(path):
    im = Image.open(path).convert("RGBA")
    w, h = im.size
    return measure(np.array(im)[:, :, 3], w, h)


def shot(path, cap, cls):
    if not path or not os.path.exists(path):
        return f'<figure><div class="shot empty">（无）</div><figcaption>{cap}</figcaption></figure>'
    s = stats(path)
    return (f'<figure><div class="shot"><img src="{b64(path)}"><i></i></div>'
            f'<figcaption>{cap}<br>下半 <b class="{cls}">{s[1]:.2f}%</b> · maxR {s[2]:.3f}</figcaption></figure>')


# ---- 全量扫描：剩余上半部溢出的老资源（本次动过的 8 张排除）----
legacy = []
for p in sorted(glob.glob(os.path.join(DIR, "*.png"))):
    n = os.path.basename(p)
    if n in ALL_TOUCHED:
        continue
    o, ol, mr = stats(p)
    if o >= 0.005:
        legacy.append((n, o, ol, mr))
legacy.sort(key=lambda t: -t[1])

# ---- KPI：按「合并后应有的真源」计 = 工作区 + 上游新版覆盖那 4 张 ----
total, clean = 0, 0
for p in sorted(glob.glob(os.path.join(DIR, "*.png"))):
    n = os.path.basename(p)
    src = os.path.join(NEW_DIR, n) if (n in [f[0] for f in SUPERSEDED] and os.path.exists(os.path.join(NEW_DIR, n))) else p
    total += 1
    if stats(src)[1] < 0.005:
        clean += 1

cards_local = "".join(f"""
    <article class="card">
      <header><h3>{t} {'<span class="tag risk">剪影敏感</span>' if n in SILHOUETTE_RISK else ''}</h3>
        <code>{n}</code><small>{s}</small></header>
      <div class="pair">{shot(os.path.join(BAK, n), '改前（08-04 入库版）', 'bad')}
        {shot(os.path.join(DIR, n), '改后（本地裁切）', 'ok')}</div>
    </article>""" for n, t, s in LOCAL_FIXED)

cards_sup = "".join(f"""
    <article class="card dim">
      <header><h3>{t} <span class="tag gone">本地裁切已废弃</span></h3>
        <code>{n}</code><small>{s}</small></header>
      <div class="pair">{shot(os.path.join(BAK, n), '08-04 入库版', 'bad')}
        {shot(os.path.join(NEW_DIR, n), '08-07 美术重做版 <b>FINAL</b>', 'ok')}</div>
    </article>""" for n, t, s in SUPERSEDED)

cards_skip = "".join(f"""
    <article class="card dim">
      <header><h3>{t} <span class="tag gone">本次不处理</span></h3>
        <code>{n}</code><small>{s}</small></header>
      <div class="pair single">{shot(os.path.join(DIR, n), '现状 · 维持原样（方图满幅未收边）', 'bad')}</div>
    </article>""" for n, t, s in SKIPPED)

refs = "".join(f"""<figure><div class="shot"><img src="{b64(os.path.join(DIR, n), 160)}"><i></i></div>
  <figcaption>{n.replace('Img_C_H_', '')}<br><small>下半 {stats(os.path.join(DIR, n))[1]:.2f}%</small></figcaption></figure>"""
               for n in REF_OK if os.path.exists(os.path.join(DIR, n)))

legacy_rows = "".join(f"<tr><td><code>{n}</code></td><td>{o:.2f}%</td><td>{ol:.2f}%</td><td>{mr:.3f}</td></tr>"
                      for n, o, ol, mr in legacy)

HTML = f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>X3 英雄头像超框体检与修复 · 2026-08-07</title>
<style>
:root{{--bg:#14151a;--panel:#1d1f27;--line:#2e3140;--fg:#e8e9ee;--dim:#9aa0b0;--ok:#4ade80;--bad:#f87171;--acc:#7dd3fc}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--fg);font:15px/1.7 "Microsoft YaHei",system-ui,sans-serif}}
.wrap{{max-width:1180px;margin:0 auto;padding:32px 20px 64px}}
h1{{font-size:26px;margin:0 0 6px}}
.sub{{color:var(--dim);margin:0 0 20px}}
.kpis{{display:flex;flex-wrap:wrap;gap:12px;margin:0 0 24px}}
.kpi{{flex:1 1 170px;background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:14px 16px}}
.kpi b{{display:block;font-size:26px;line-height:1.2}}
.kpi span{{color:var(--dim);font-size:13px}}
h2{{font-size:18px;margin:34px 0 6px;padding-top:16px;border-top:1px solid var(--line)}}
h2 small{{color:var(--dim);font-weight:400;font-size:13px;margin-left:8px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(500px,1fr));gap:16px;margin-top:16px}}
.card{{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:14px}}
.card.dim{{opacity:.86;border-style:dashed}}
.card header h3{{margin:0 0 2px;font-size:15px}}
.card code{{color:var(--acc);font-size:12px}}
.card small{{display:block;color:var(--dim);font-size:12px;margin-top:2px}}
.pair{{display:flex;gap:12px;margin-top:12px}}
.pair.single figure{{flex:0 0 48%}}
figure{{margin:0;flex:1;text-align:center}}
.shot{{position:relative;border-radius:10px;overflow:hidden;
  background-image:linear-gradient(45deg,#5d5f68 25%,transparent 25%),linear-gradient(-45deg,#5d5f68 25%,transparent 25%),linear-gradient(45deg,transparent 75%,#5d5f68 75%),linear-gradient(-45deg,transparent 75%,#5d5f68 75%);
  background-size:16px 16px;background-position:0 0,0 8px,8px -8px,-8px 0;background-color:#797c86}}
.shot img{{display:block;width:100%;height:auto}}
.shot i{{position:absolute;inset:0;border:2px solid #ff3b3b;border-radius:50%;pointer-events:none}}
.shot.empty{{display:flex;align-items:center;justify-content:center;aspect-ratio:1;color:#3a3a3a;font-size:13px}}
figcaption{{font-size:12px;color:var(--dim);margin-top:6px}}
.ok{{color:var(--ok)}} .bad{{color:var(--bad)}}
.tag{{font-size:11px;padding:2px 7px;border-radius:99px;vertical-align:middle}}
.tag.risk{{background:#4a3410;color:#fbbf24;border:1px solid #7c5a15}}
.tag.gone{{background:#3a2226;color:#fca5a5;border:1px solid #6b2f36}}
.refs{{display:flex;gap:14px;flex-wrap:wrap;margin-top:12px}}
.refs figure{{flex:0 0 160px}}
table{{width:100%;border-collapse:collapse;margin-top:12px;font-size:13px}}
th,td{{text-align:left;padding:7px 10px;border-bottom:1px solid var(--line)}}
th{{color:var(--dim);font-weight:500}}
td code{{color:var(--acc)}}
.note{{background:#1b2430;border:1px solid #2b3d52;border-left:3px solid var(--acc);border-radius:8px;padding:14px 16px;margin-top:14px}}
.note.warn{{background:#2a2113;border-color:#4a3a15;border-left-color:#fbbf24}}
.note.alert{{background:#2b1a1d;border-color:#5a2a30;border-left-color:#f87171}}
.note p{{margin:0 0 8px}} .note p:last-child{{margin:0}}
ul{{margin:8px 0 0;padding-left:20px}} li{{margin:4px 0}}
@media(prefers-color-scheme:light){{
 :root{{--bg:#f5f6f8;--panel:#fff;--line:#e2e4ea;--fg:#1b1d22;--dim:#666c79;--ok:#15803d;--bad:#b91c1c;--acc:#0369a1}}
 .note{{background:#eff6ff;border-color:#bfdbfe}} .note.warn{{background:#fffbeb;border-color:#fde68a}}
 .note.alert{{background:#fef2f2;border-color:#fecaca}}
 .tag.risk{{background:#fef3c7;color:#92400e;border-color:#fcd34d}}
 .tag.gone{{background:#fee2e2;color:#991b1b;border-color:#fca5a5}}
}}
</style></head><body><div class="wrap">

<h1>X3 英雄头像「超框」体检与修复</h1>
<p class="sub">2026-08-07 · 目录 <code>client\\Assets\\Res\\UI\\Spirits\\Role\\Character Portraits</code> · 分支 <code>dev</code></p>

<div class="note alert">
  <p><b>最终范围（08-07 用户拍板）</b>：8 张体检出超框的图里，<b>只修 2 张</b>——
  <code>Img_C_H_9_Skin01</code>（马戏节琥珀）、<code>Img_C_H_34_Skin04</code>（兔耳）。其余 6 张不动：</p>
  <ul>
    <li><b>4 张美术已重做</b>：commit <code>10ceb8122a1</code>「四皮肤静态图取景修正（8 张，同名替换）」已推 origin/dev + origin/master，
      本地裁切已 <code>git restore</code> 还原作废，以美术新版为准。实测新版 <code>maxR</code> 统一 <b>1.014</b>、下半圆外 <b>0.53~1.40%</b>，
      已是正经圆形收弧，残留只是比内切圆大约 2px 的均匀一圈。</li>
    <li><b>2 张（60 / 61）按需求不处理</b>，本地裁切已还原，维持方图满幅现状。</li>
  </ul>
</div>

<div class="kpis">
  <div class="kpi"><b>{total}</b><span>头像总数</span></div>
  <div class="kpi"><b class="ok">{clean}/{total}</b><span>下半部圆外 = 0.00%<br><small>（工作区 + 美术新版计）</small></span></div>
  <div class="kpi"><b>2</b><span>本地已修（待提交）</span></div>
  <div class="kpi"><b>4 + 2</b><span>美术重做 / 按需求不处理</span></div>
</div>

<div class="note">
  <p><b>判据</b>：头像框是圆的，可见像素（alpha&gt;8）必须落在<b>内切圆</b>内。<code>maxR</code> = 最远可见像素 / 半径，
  <b>maxR≈1.414（√2）代表整张方图满幅、根本没做圆形收边</b>——这是最常见的入库事故形态。</p>
  <p><b>为什么必须在图上解决</b>：<code>Res\\UI\\Prefab\\Map\\HeroHeadTemplate.prefab</code> 只有 <code>Frame</code> + <code>Img_head</code> 两个 Image，
  <b>没挂 Mask / RectMask2D</b>（<code>m_Maskable:1</code> 是 Graphic 的默认标志位，不是遮罩组件）。PNG 的 alpha 就是最终形状，超出去的会直接压在圆框外面露出来，代码不会裁。</p>
  <p><b>修法</b>：alpha ∩ 内切圆，4× 超采样 + 半径内缩 1px + 羽化 1.5px。只乘 alpha，<b>RGB 不动、<code>.meta</code> 不动</b>
  （X3 头像 meta 本就是 <code>textureType:8</code> + <code>alphaUsage:1</code> + <code>alphaIsTransparency:1</code>，新 alpha 运行时直接生效）。</p>
</div>

<h2>① 本地已修 · 保留<small>未提交未推，灰格＝透明区，红圈＝内切圆</small></h2>
<div class="grid">{cards_local}</div>

<h2>② 美术已重做 · 本地裁切作废<small>以 08-07 美术新版为 FINAL</small></h2>
<div class="grid">{cards_sup}</div>

<h2>③ 按需求不处理 · 已还原<small>维持方图满幅现状，留档备查</small></h2>
<div class="grid">{cards_skip}</div>

<h2>合规对照<small>现网本来就做对的：剪影蛋形、下缘顺弧收</small></h2>
<div class="refs">{refs}</div>

<h2>⚠️ 待拍板：上半部要不要放宽</h2>
<div class="note warn">
  <p>硬取交集把<b>上半部也一刀切平了</b>。但现网惯例是允许上半小幅出头——除本次动过的 8 张外还有 {len(legacy)} 张属于「下半 0.00%、上半溢出」，最大也才 {legacy[0][1]:.2f}%。</p>
  <p>范围收窄后只剩 <b>1 张</b>受影响：<b><code>34_Skin04</code> 兔耳</b>被削尖顶，而同英雄的 Skin03 / Skin05 兔耳还留着 2.2% 出头 → 同英雄各皮之间不一致。</p>
  <p><b>两个选项（默认按 A 走，未再改动）：</b></p>
  <ul>
    <li><b>A 保持现状</b>：统一成正圆，最保险，但兔耳尖被削。</li>
    <li><b>B 折中重跑</b>：下半部严格顺弧收不变，上半部放宽到 r×1.02（与老资源同档），保住兔耳。备份还在，一条命令：<br>
      <code>python KB\\方法论\\tools\\avatar_circle_fit.py apply &lt;目录&gt; Img_C_H_34_Skin04.png --upper-relax 0.02</code></li>
  </ul>
</div>

<h2>其余仍有上半部溢出的老资源<small>下半部都是 0.00%，本次未动</small></h2>
<table><thead><tr><th>文件</th><th>全图圆外%</th><th>下半圆外%</th><th>maxR</th></tr></thead><tbody>{legacy_rows}</tbody></table>

<h2>落地状态</h2>
<ul>
  <li>仓库 <code>C:\\x3-project\\client</code>，分支 <b>dev</b>，<code>git status</code> 只剩 2 个 png 是 M（<code>Img_C_H_9_Skin01</code> / <code>Img_C_H_34_Skin04</code>），<b>无 .meta 改动，未提交未推</b>。</li>
  <li>原图备份在 scratchpad <code>backup_portraits\\</code>；也可直接 <code>git restore</code> 回滚。</li>
  <li>复用工具已固化：<code>C:\\ADHD_agent\\KB\\方法论\\tools\\avatar_circle_fit.py</code>（<code>check</code> 体检 / <code>apply</code> 修复 / <code>sheet</code> 目检图）。</li>
  <li>规则已写入 memory <code>reference_x3_cosmetic_resource_paths.md</code> 头像段：<b>美术批量入库后必跑一次 check；动图前先 fetch 比对上游有没有重做</b>。</li>
</ul>

</div></body></html>"""

with open(OUT, "w", encoding="utf-8") as f:
    f.write(HTML)
print(OUT, os.path.getsize(OUT) // 1024, "KB")
