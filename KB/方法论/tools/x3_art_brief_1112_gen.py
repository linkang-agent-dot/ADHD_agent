# -*- coding: utf-8 -*-
"""
X3 2026 年 11-12 月节日美需（美术执行单）生成器
版式沿用 9/10 月美需（X3_2026九月海盗节_*.html / X3_2026十月万圣节_*.html）：
每件 = 需求/交付/尺寸/避坑 四行表 + 内嵌参考图。

只收「需要美术组做」的件（3D/特效/人工），AI 自产件不进本单。
参考图从图池取并 base64 内嵌 => 单文件自包含可转发。

用法: python x3_art_brief_1112_gen.py
编号真源: KB\\产出-本地化与美术\\X3_9-12月美需缺口盘点_20260904.md
图池:     KB\\产出-本地化与美术\\X3\\_美术单看板图池\\
"""
import io, os, re, glob, base64, sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

POOL = os.path.join(r"C:\ADHD_agent\KB\产出-本地化与美术\X3", "_美术单看板图池")
OUT = os.path.join(r"C:\ADHD_agent\KB\产出-本地化与美术", "X3_2026_11-12月节日美需_美术执行单.html")

# 条目数据拆到独立文件，改单只改那个文件
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from x3_art_brief_1112_data import NOV, DEC


def load_pool():
    d = {}
    for f in sorted(glob.glob(os.path.join(POOL, "*.jpg"))):
        parts = os.path.splitext(os.path.basename(f))[0].split("__")
        if len(parts) < 3:
            continue
        d[(parts[0], parts[1])] = ("__".join(parts[2:]),
                                   base64.b64encode(open(f, "rb").read()).decode())
    return d


IMGS = load_pool()
NUM = "①②③④⑤⑥⑦⑧⑨⑩"


def refs(spec):
    if not spec:
        return ('<div class="warn">本件<b>暂无参考图</b>——不可搬 P2、需新做或从 X3 往期船皮改，'
                '概念方向确认后再补图。</div>')
    out = []
    for mid, seq, cap in spec:
        hit = IMGS.get((mid, seq))
        if not hit:
            print("[warn] pool miss %s %s" % (mid, seq))
            continue
        label, b64 = hit
        out.append('<div class="ref"><img src="data:image/jpeg;base64,%s">%s</div>'
                   % (b64, cap or label))
    return '<div class="refs">%s</div>' % "".join(out)


def block(i, item):
    no, title, tag, need, deliv, size, warn, imgs = item
    return ('<div class="item"><h3><span class="no">%s</span>%s'
            '<span class="tag">%s</span><span class="mid">%s</span></h3>'
            '<table>'
            '<tr><th>需求</th><td>%s</td></tr>'
            '<tr><th>交付</th><td>%s</td></tr>'
            '<tr><th>尺寸</th><td>%s</td></tr>'
            '<tr><th>避坑</th><td>%s</td></tr>'
            '</table>%s</div>' % (NUM[i], title, tag, no, need, deliv, size, warn, refs(imgs)))


CSS = """<style>
body{font-family:"Microsoft YaHei",sans-serif;background:#f4f5f7;margin:0;padding:26px;color:#222;max-width:1060px}
h1{font-size:22px;margin-bottom:4px}
h2{margin-top:34px;border-left:5px solid #4a6cf7;padding-left:10px;font-size:17px}
.d{color:#666;font-size:13px;line-height:1.7;margin:6px 0 14px}
.ddl{display:inline-block;background:#fff1f0;border:1px solid #ffccc7;color:#cf1322;border-radius:5px;padding:1px 8px;margin-left:8px;font-weight:700}
.item{background:#fff;border-radius:10px;box-shadow:0 1px 4px rgba(0,0,0,.08);padding:16px 20px;margin:14px 0}
.item h3{margin:0 0 8px;font-size:15px}
.item h3 .no{background:#4a6cf7;color:#fff;border-radius:5px;padding:1px 8px;font-size:12px;margin-right:8px}
.item h3 .mid{color:#aab;font-size:12px;font-weight:400;margin-left:8px;font-family:Consolas,monospace}
table{border-collapse:collapse;font-size:13px;width:100%;margin:8px 0}
td,th{border:1px solid #e3e6ee;padding:6px 10px;text-align:left;vertical-align:top;line-height:1.65}
th{background:#f0f2f8;white-space:nowrap;width:92px}
.refs{display:flex;gap:14px;flex-wrap:wrap;margin-top:10px}
.ref{background:#fafbfe;border:1px solid #e7eaf3;border-radius:8px;padding:8px;text-align:center;font-size:12px;color:#666;max-width:320px}
.ref img{display:block;margin:0 auto 6px;max-width:300px;border-radius:6px;background:repeating-conic-gradient(#eceef2 0 25%,#f7f8fa 0 50%) 50%/14px 14px}
.warn{background:#fff7e8;border:1px solid #f0d9a8;border-radius:6px;padding:8px 12px;font-size:12.5px;color:#7a5b00;line-height:1.7;margin-top:8px}
.tag{background:#e5f7e9;color:#2c8a43;border-radius:4px;padding:1px 7px;font-size:11px;margin-left:6px}
code{background:#eef;border-radius:3px;padding:1px 5px;font-size:12px}
.meta{color:#999;font-size:12px;margin-top:26px;line-height:1.8}
.note{background:#eef3ff;border:1px solid #cfdcff;border-radius:8px;padding:10px 14px;font-size:12.5px;line-height:1.8;color:#33406b;margin:10px 0}
</style>"""

P = ['<!doctype html><meta charset="utf-8"><title>X3 11-12月节日美需 · 美术执行单</title>', CSS]
P.append("<h1>X3 · 11–12 月节日美需 —— 美术执行单</h1>")
P.append('<p class="d">版式沿用 9／10 月美需。<b>本单只含需要美术组做的件</b>（3D／特效／人工），'
         'AI 管线自产的件（英雄皮主稿、活动包装、头像框/头衔/表情、礼包头图等）不在此单。'
         '编号与《X3 9-12月美术单总览》看板一致。'
         '<span class="ddl">11 月批 DDL：2026-10-31</span>'
         '<span class="ddl">12 月批 DDL：2026-11-30</span></p>')
P.append('<div class="note">📌 <b>12 月 09-04 已关闭三件</b>（M22 圣诞主城皮／M24 圣诞航迹／M38 圣诞行军模型）'
         '⇒ 12 月只剩 <b>M21 行军套装</b>一件真出图（M37 特效纯内容、M23 复用现网），<b>全是搬运、零人工新做</b>。'
         'M21 体量最大，建议与 11 月批同批启动。<br>'
         '📌 <b>标「搬运」不等于源都在本机</b>：M13 钓鱼皮的全套源确认在 <code>E:\P2\...\FishingSkin2025\</code>'
         '（真源分支 <code>bugfix</code>），<b>但 M31 章鱼装饰在本机没找到、M21 行军套装源款也还没定位</b> —— '
         '这两件<b>先取到源再开工，别按图重建模</b>。标「新做」的件（M22／M32／M30）不要按搬运估工。<br>'
         '📌 <b>外显位别混</b>：<b>主城特效</b>＝主城地面环绕光效（M14／M37）· '
         '<b>行军套装</b>＝队伍载体的 5 部位集齐款（M21）。'
         '（另两个位——航迹拖尾 <code>类型14</code>、单件行军船皮 <code>类型9</code>——本轮 12 月已关闭，不在本单。）</div>')

P.append("<h2>11 月 · 黑五 ＋ 感恩节（双主题月）· 共 %d 件</h2>" % len(NOV))
for i, it in enumerate(NOV):
    P.append(block(i, it))

P.append("<h2>12 月 · 圣诞 · 共 %d 件</h2>" % len(DEC))
for i, it in enumerate(DEC):
    P.append(block(i, it))

P.append('<p class="meta">提出：林康 · 2026-09-04<br>'
         '本单只列需美术组产出的件；AI 自产件与配置侧工作见《X3 9-12月美术单总览》看板与'
         '《X3 9-12月美需缺口盘点》台账。<br>'
         '<b>2026-09-04 已关闭（不做，本单不含）</b>：'
         'M22 圣诞主城皮肤·直售 · M24 圣诞行军特效（航迹/拖尾） · M38 圣诞行军模型（船只装扮）'
         '——三件都是「新做／不可搬 P2」性质，关闭后 12 月全为搬运件。<br>'
         '<b>待拍板／待办</b>：'
         '① M21 行军套装能否复用 10 月建的主城套装系统（<b>挡程序，不挡出图</b>）；'
         '② M31 章鱼装饰、M21 行军套装的 <b>P2 源资源路径待定位</b>（本机未找到，取到源再开工）；'
         '③ M30 钓鱼门头的元素池待需求方给；'
         '④ M23 已查证现网有圣诞门头 ⇒ <b>默认不做</b>，要第二套需另拍；'
         '⑤ <b>门头位拥有量红旗</b>：历史三期只有 5~50 人/期拿到（拥有率 0.05~0.5%）'
         '⇒ M30／M32 两套新门头开工前建议先修投放（门槛/曝光）。</p>')

html = "".join(P)
tmp = OUT + ".tmp"
io.open(tmp, "w", encoding="utf-8", newline="\n").write(html)
os.replace(tmp, OUT)
print("OK ->", OUT)
print("大小 %.1f KB ｜ 11月 %d 件 ｜ 12月 %d 件 ｜ 内嵌图 %d 张"
      % (len(html.encode()) / 1024, len(NOV), len(DEC), html.count("data:image/jpeg;base64,")))
