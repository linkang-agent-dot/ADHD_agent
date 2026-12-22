# -*- coding: utf-8 -*-
"""万圣第一周活动动效方案 HTML 生成器（单文件自包含：视频/图片全部 base64 内嵌）。"""
import base64, json, pathlib, sys
HERE = pathlib.Path(__file__).parent
K = HERE / "k"; C = HERE / "clip"
OUT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "万圣第一周_活动动效方案.html"
FW, FH = 468, 870  # 关键帧像素

def b64(p, mime):
    return "data:%s;base64,%s" % (mime, base64.b64encode(p.read_bytes()).decode())

IMG = {}
def img(n):
    if n not in IMG:
        IMG[n] = b64(K / (n + ".jpg"), "image/jpeg")
    return n

def vid(n):
    return b64(C / (n + ".mp4"), "video/mp4")

def cut(frame, x, y, w, h, cls="", extra="", inner=""):
    """在关键帧原位置抠出一块（同一张图做背景），可单独加动效。"""
    bs = "%.4f%% %.4f%%" % (FW / w * 100, FH / h * 100)
    bx = 0 if w == FW else x / (FW - w) * 100
    by = 0 if h == FH else y / (FH - h) * 100
    return ('<div class="cut %s" style="left:%.3f%%;top:%.3f%%;width:%.3f%%;height:%.3f%%;'
            'background-image:var(--f-%s);background-size:%s;background-position:%.4f%% %.4f%%;%s">%s</div>'
            % (cls, x / FW * 100, y / FH * 100, w / FW * 100, h / FH * 100, frame, bs, bx, by, extra, inner))

def box(x, y, w, h, cls, extra="", inner=""):
    return ('<div class="%s" style="left:%.3f%%;top:%.3f%%;width:%.3f%%;height:%.3f%%;%s">%s</div>'
            % (cls, x / FW * 100, y / FH * 100, w / FW * 100, h / FH * 100, extra, inner))

CHECK = ('<svg viewBox="0 0 40 40"><circle cx="20" cy="20" r="17" fill="#3d9a2f" stroke="#e9f7c8" stroke-width="3"/>'
         '<path d="M11 20.5l6 6 12-13" fill="none" stroke="#fff" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"/></svg>')

def stage(frame, layers):
    return '<div class="stage" style="background-image:var(--f-%s)">%s</div>' % (img(frame), "".join(layers))

# ---------------- 各活动「新版」演示（坐标 = 468×870 关键帧像素） ----------------
DEMO = {}
# 签到：今天这格领取瞬间闪一下 + 勾砸下；第 7 天大奖条每 3 秒一道扫光
DEMO["signin"] = stage("signin", [
    cut("signin", 33, 404, 123, 101, "a-punch"),
    box(118, 470, 36, 36, "stamp a-stamp", inner=CHECK),
    cut("signin", 35, 618, 400, 93, "sweep"),
])
# 每日礼包：神龛主奖轻浮 + 背光呼吸；购买按钮呼吸（礼包方案 P1）
DEMO["daily"] = stage("daily", [
    box(150, 380, 140, 170, "halo"),
    cut("daily", 173, 404, 124, 124, "a-float sweep"),
    cut("daily", 176, 728, 120, 38, "a-breath sweep"),
])
# 福箱：开箱后额外奖励进度条走一格，到达的节点跳一下；计数 0→1
DEMO["box"] = stage("box", [
    box(126, 679, 50, 12, "barfill"),
    cut("box", 112, 616, 50, 50, "a-nodepop"),
    box(29, 669, 66, 22, "countup", inner='<span class="n0">0/2,400</span><span class="n1">1/2,400</span>'),
])
# 福箱开箱光效：同一帧，绿 → 暗红（换色示意）
DEMO["boxfx"] = stage("boxfx", [
    cut("boxfx", 0, 300, 468, 330, "hue"),
])
# 福箱礼包：领完的免费档原位打勾 → 压暗 → 收起，下面两行补位（礼包方案 P2 同一套）
DEMO["boxpack"] = stage("boxpack", [
    box(35, 398, 398, 260, "cover"),
    cut("boxpack", 35, 260, 398, 117, "a-collapse", inner='<div class="stamp2">%s</div>' % CHECK),
    cut("boxpack", 35, 398, 398, 117, "a-shiftup"),
    cut("boxpack", 35, 536, 398, 120, "a-shiftup"),
])
# 万圣累充：领一档 → 原位打勾 → 收起 → 下面补位
DEMO["leichong"] = stage("leichong", [
    box(9, 328, 447, 390, "cover2"),
    cut("leichong", 9, 328, 447, 92, "a-collapse", inner='<div class="stamp2 r">%s</div>' % CHECK),
    cut("leichong", 9, 427, 447, 92, "a-shiftup2"),
    cut("leichong", 9, 527, 447, 92, "a-shiftup2"),
    cut("leichong", 9, 626, 447, 92, "a-shiftup2"),
])
# 许愿池：奖池泡泡错峰上下浮动；许愿按钮呼吸
bub = [(240, 269, 60), (68, 415, 46), (150, 467, 46), (240, 486, 46), (325, 462, 46), (404, 421, 46)]
DEMO["wish"] = stage("wish", [
    cut("wish", cx - r, cy - r, 2 * r, 2 * r, "bob", "border-radius:50%%;animation-delay:-%.1fs" % (i * 0.37))
    for i, (cx, cy, r) in enumerate(bub)
] + [cut("wish", 143, 702, 187, 43, "a-breath sweep")])
# 酒馆：进页积分滚动；可领的领取按钮错峰呼吸
DEMO["tavern"] = stage("tavern", [
    cut("tavern", 348, 465, 92, 36, "a-breath", "animation-delay:0s"),
    cut("tavern", 348, 565, 92, 36, "a-breath", "animation-delay:-.6s"),
    cut("tavern", 348, 665, 92, 36, "a-breath", "animation-delay:-1.2s"),
    cut("tavern", 22, 287, 70, 28, "a-pulse"),
])
# 挚礼（节日总累充）：满额条扫光；领取按钮呼吸
DEMO["zhili"] = stage("zhili", [
    cut("zhili", 76, 156, 318, 50, "sweep"),
    cut("zhili", 173, 718, 122, 40, "a-breath sweep"),
])
# 拼图：点亮一格不再弹窗，格子闪 + 飘字（需拍板）
DEMO["p1puzzle"] = stage("p1puzzle", [
    cut("p1puzzle", 163, 234, 66, 66, "a-punch"),
    box(150, 220, 92, 30, "floattxt", inner="罗盘 +2"),
])
# 巡游通行证：经验条走动；一键领取呼吸
DEMO["p1pass"] = stage("p1pass", [
    box(131, 307, 288, 24, "xpfill"),
    cut("p1pass", 330, 252, 126, 40, "a-breath sweep"),
])

# ---------------- 文案 ----------------
sys.path.insert(0, str(HERE)); from content import S
import re
def still(m):
    return '<figure class="ph"><figcaption>实机截图</figcaption><div class="stage" style="background-image:var(--f-%s);cursor:default"></div></figure>' % img(m.group(1))
S["head"] = re.sub(r"\{\{IMG:(\w+)\}\}", still, S["head"]); S["tail"] = re.sub(r"\{\{IMG:(\w+)\}\}", still, S["tail"])

def phone_pair(key, demo_key=None, label_new="新版"):
    blk = S["acts"][key]
    v = '<figure class="ph"><figcaption>现版 · 实录</figcaption><video src="%s" muted playsinline loop autoplay></video></figure>' % vid(blk["clip"])
    if demo_key:
        n = '<figure class="ph new"><figcaption>%s · 同一帧加动效</figcaption>%s</figure>' % (label_new, DEMO[demo_key])
    else:
        n = '<figure class="ph none"><figcaption>新版</figcaption><div class="nodemo">%s</div></figure>' % blk.get("nodemo", "只有文字规则")
    return v + n

def block(key):
    b = S["acts"][key]
    extra = "".join('<figure class="ph new"><figcaption>%s</figcaption>%s</figure>' % (cap, DEMO[d]) for d, cap in b.get("more", []))
    facts = "".join('<div class="fact"><h4>%s</h4>%s</div>' % (h, t) for h, t in b["facts"])
    tags = "".join('<span class="pp %s">%s</span>' % (c, t) for t, c in b.get("tags", []))
    return ('<section class="blk" id="%s"><div class="bh"><h2>%s</h2>%s<span class="ids">%s</span></div>'
            '<div class="pair" data-sync>%s%s</div><div class="facts">%s</div></section>'
            % (key, b["title"], tags, b["ids"], phone_pair(key, b.get("demo")), extra, facts))

css_vars = ";".join("--f-%s:url(%s)" % (n, u) for n, u in ((n, b64(K / (n + '.jpg'), 'image/jpeg')) for n in IMG))
tpl = (HERE / "tpl.html").read_text(encoding="utf-8")
body = "".join(block(k) for k in S["order"])
html = (tpl.replace("/*FRAMES*/", ":root{%s}" % css_vars)
           .replace("<!--BLOCKS-->", body)
           .replace("<!--HEAD-->", S["head"])
           .replace("<!--TAIL-->", S["tail"]))
OUT.write_text(html, encoding="utf-8")
print(OUT, len(html) // 1024, "KB")
