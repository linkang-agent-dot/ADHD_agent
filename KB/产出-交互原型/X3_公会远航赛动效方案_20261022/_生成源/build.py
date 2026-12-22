# -*- coding: utf-8 -*-
r"""公会远航赛动效方案 HTML 生成器（单文件自包含：视频/图片全部 base64 内嵌）。
范式同 KB\产出-交互原型\X3_2026万圣节\第一周活动动效方案_20261015\_生成源（cut() 原位抠块）。
关键帧 = 540×960；*_c.jpg 是 mkclean.py 抹掉船/锁后的「干净底图」，用来让抠出来的物件能移动而不留残影。
用法：python build.py [输出路径]
"""
import base64, pathlib, re, sys
HERE = pathlib.Path(__file__).parent
K = HERE / "k"; C = HERE / "clip"
OUT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parent / "公会远航赛_动效优化方案_20261022.html"
FW, FH = 540, 960

def b64(p, mime):
    return "data:%s;base64,%s" % (mime, base64.b64encode(p.read_bytes()).decode())

IMG = []
def img(n):
    if n not in IMG:
        IMG.append(n)
    return n

def vid(n):
    return b64(C / (n + ".mp4"), "video/mp4")

def cut(frame, x, y, w, h, cls="", extra="", inner=""):
    """从 frame 帧把 (x,y,w,h) 抠出来放回原位置（可来自与底图不同的帧），单独加动效。"""
    img(frame)
    bs = "%.4f%% %.4f%%" % (FW / w * 100, FH / h * 100)
    bx = 0 if w == FW else x / (FW - w) * 100
    by = 0 if h == FH else y / (FH - h) * 100
    return ('<div class="cut %s" style="left:%.3f%%;top:%.3f%%;width:%.3f%%;height:%.3f%%;'
            'background-image:var(--f-%s);background-size:%s;background-position:%.4f%% %.4f%%;%s">%s</div>'
            % (cls, x / FW * 100, y / FH * 100, w / FW * 100, h / FH * 100, frame, bs, bx, by, extra, inner))

def box(x, y, w, h, cls, extra="", inner=""):
    return ('<div class="%s" style="left:%.3f%%;top:%.3f%%;width:%.3f%%;height:%.3f%%;%s">%s</div>'
            % (cls, x / FW * 100, y / FH * 100, w / FW * 100, h / FH * 100, extra, inner))

def stage(frame, layers):
    return '<div class="stage" style="background-image:var(--f-%s)">%s</div>' % (img(frame), "".join(layers))

def roll(a, b, c):
    return '<span class="r0">%s</span><span class="r1">%s</span><span class="r2">%s</span>' % (a, b, c)

DEMO = {}
# P0-2 船前进：底图抹掉航道 2/3 的船，原帧的船+胶囊从「上次看到的位置」开到现在位置；分数滚动
DEMO["race"] = stage("main_c", [
    cut("main", 128, 430, 110, 128, "a-sail", "--from:-75%",
        inner='<div class="roll" style="left:34%;top:83.5%;width:48%;height:14.5%">' + roll("52,000", "56,800", "61,000") + '</div>'),
    cut("main", 104, 578, 118, 126, "a-sail", "--from:-30%"),
])
# P0-3 名次翻牌 + ↑2 ；P0-4 即将升段提示弹出；本盟积分滚动
DEMO["rank"] = stage("tierup", [
    box(40, 281, 27, 23, "oldrank", inner="3"),
    cut("tierup", 38, 278, 32, 28, "a-flipin"),
    box(72, 278, 60, 24, "uptxt", inner="↑2"),
    cut("tierup", 428, 268, 70, 22, "a-tagpop"),
    box(447, 391, 56, 20, "roll", "border-radius:12px", roll("36,500", "41,200", "45,000")),
])
# P0-1 领任务奖：按钮压下 → 格子闪 → +250 飘起 → 飞向底部「远航赛」页签 → 页签跳一下
DEMO["claim"] = stage("board_sel", [
    cut("board_sel", 312, 822, 111, 28, "a-press"),
    cut("board_sel", 55, 528, 130, 137, "a-punch2"),
    box(70, 560, 100, 34, "flypts", inner="+250"),
    cut("board_sel", 104, 872, 74, 82, "a-tabbump"),
])
# P1-1 刷新任务：按钮压下 → 格子翻牌换新 → 详情面板淡出淡入
DEMO["refresh"] = stage("board_sel", [
    cut("board_sel", 200, 822, 98, 28, "a-press"),
    cut("board_sel", 55, 528, 130, 137, "a-flip"),
    cut("board_sel", 50, 738, 440, 117, "a-dip"),
])
# P1-3 船改装升阶：进度条走到第 3 点 → 第 3 点弹 → 船白闪 → Lv 标签跳
DEMO["stage"] = stage("fleet", [
    box(212, 243, 183, 9, "trackcover"),
    cut("fleet", 316, 232, 30, 30, "a-nodepop2"),
    cut("fleet", 55, 62, 430, 160, "a-flash"),
    cut("fleet", 65, 76, 150, 26, "a-tagpop2"),
])
# P1-4 解锁通行证：底图抹掉 6 把锁，原帧的锁依次掉落；两列各扫一次光
locks = [(x, y) for y in (564, 653, 745) for x in (302, 435)]
DEMO["unlock"] = stage("fleet_c", [
    cut("fleet", x, y, 26, 30, "a-lockdrop", "animation-delay:%.2fs" % (i * 0.06)) for i, (x, y) in enumerate(locks)
] + [box(217, 562, 123, 240, "sweep1"), box(347, 562, 123, 240, "sweep1")])

sys.path.insert(0, str(HERE)); from content import S

def still(m):
    return ('<figure class="ph"><figcaption>%s</figcaption><div class="stage" style="background-image:var(--f-%s);cursor:default"></div></figure>'
            % (S["stillcap"].get(m.group(1), "实机截图"), img(m.group(1))))

def left(b):
    if b.get("clip"):
        return '<figure class="ph"><figcaption>%s</figcaption><video src="%s" muted playsinline loop autoplay></video></figure>' % (b["clipcap"], vid(b["clip"]))
    if b.get("still"):
        return still(re.match(r"(\w+)", b["still"]))
    return '<figure class="ph none"><figcaption>现版</figcaption><div class="nodemo">%s</div></figure>' % b.get("nofootage", "没有实录")

def block(key):
    b = S["acts"][key]
    news = "".join('<figure class="ph new"><figcaption>%s</figcaption>%s</figure>' % (cap, DEMO[d]) for d, cap in b.get("demos", []))
    if not news:
        news = '<figure class="ph none"><figcaption>新版</figcaption><div class="nodemo">%s</div></figure>' % b.get("nodemo", "只写规则")
    facts = "".join('<div class="fact"><h4>%s</h4>%s</div>' % (h, t) for h, t in b["facts"])
    tags = "".join('<span class="pp %s">%s</span>' % (c, t) for t, c in b.get("tags", []))
    return ('<section class="blk" id="%s"><div class="bh"><h2>%s</h2>%s<span class="ids">%s</span></div>'
            '<div class="pair" data-sync>%s%s</div><div class="facts">%s</div></section>'
            % (key, b["title"], tags, b["ids"], left(b), news, facts))

body = "".join(block(k) for k in S["order"])
head = re.sub(r"\{\{IMG:(\w+)\}\}", still, S["head"]); tail = re.sub(r"\{\{IMG:(\w+)\}\}", still, S["tail"])
css_vars = ";".join("--f-%s:url(%s)" % (n, b64(K / (n + ".jpg"), "image/jpeg")) for n in IMG)
tpl = (HERE / "tpl.html").read_text(encoding="utf-8")
html = (tpl.replace("/*FRAMES*/", ":root{%s}" % css_vars)
           .replace("<!--BLOCKS-->", body).replace("<!--HEAD-->", head).replace("<!--TAIL-->", tail))
OUT.write_text(html, encoding="utf-8")
print(OUT, len(html) // 1024, "KB", "frames:", IMG)
