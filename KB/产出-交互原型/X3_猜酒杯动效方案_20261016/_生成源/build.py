# -*- coding: utf-8 -*-
"""猜酒杯（船长的酒窖）动效优化方案 HTML 生成器：单文件自包含（帧图 + 美术件 base64 内嵌）。

现版依据 = 代码审计（origin/dev_festival，34 个玩家时刻逐条看现有 tween/特效）+ 实机帧（本地服 3080 Unity Play 截图 540x960）。
新版演示 = 同一张实机帧原位抠块（background-position）+ 实际出图的美术件（assets/，透明底、图内无字）+ CSS 动效，坐标单位 = 540x960 帧像素。
v2（10-16）：横幅/对勾/叉/红酒飞溅/星光/A1 火漆印全部换成自出图；多语言文字由程序叠在横幅上。
复用：换 frames/ 下的帧、assets/ 下的件，改 ITEMS 表与 DEMOS 坐标即可。
"""
import base64
import pathlib
import sys

HERE = pathlib.Path(__file__).parent
FR = HERE / "frames"
OUT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parent / "猜酒杯_动效优化方案_v3_实机.html"
FW, FH = 540, 960


def b64(p):
    return "data:image/png;base64," + base64.b64encode(p.read_bytes()).decode()


FRAMES = {n: b64(FR / (n + ".png")) for n in ("main", "reveal23", "reveal50")}
ASSETS = {n: b64(HERE / "assets" / (n + ".png")) for n in ("banner", "tick", "cross", "splash", "sparkle", "stamp")}


def pct(v, full):
    return v / full * 100


def cut(frame, x, y, w, h, cls="", inner=""):
    bs = "%.4f%% %.4f%%" % (FW / w * 100, FH / h * 100)
    bx = 0 if w == FW else x / (FW - w) * 100
    by = 0 if h == FH else y / (FH - h) * 100
    return ('<div class="cut %s" style="left:%.3f%%;top:%.3f%%;width:%.3f%%;height:%.3f%%;'
            'background-image:var(--f-%s);background-size:%s;background-position:%.4f%% %.4f%%">%s</div>'
            % (cls, pct(x, FW), pct(y, FH), pct(w, FW), pct(h, FH), frame, bs, bx, by, inner))


def box(x, y, w, h, cls, inner="", style=""):
    return ('<div class="%s" style="left:%.3f%%;top:%.3f%%;width:%.3f%%;height:%.3f%%;%s">%s</div>'
            % (cls, pct(x, FW), pct(y, FH), pct(w, FW), pct(h, FH), style, inner))


def art(name, x, y, w, h, cls, inner=""):
    """美术件层：w/h 按件的原始宽高比给，background-size:contain 防拉伸。"""
    return box(x, y, w, h, "art " + cls, inner, "background-image:var(--a-%s)" % name)


def stage(frame, layers):
    return '<div class="stage" style="background-image:var(--f-%s)">%s</div>' % (frame, "".join(layers))


CUPS = [(176, 540), (246, 540), (318, 540)]

DEMOS = {}
# P0 逐杯开奖（金色火漆勾逐杯砸下）→ 木桶盖横幅落下 + 红酒飞溅 → 顶部关卡号上滚
DEMOS["clear"] = stage("main", [
    *[cut("main", x, y, 46, 90, "cup c%d" % i) for i, (x, y) in enumerate(CUPS)],
    *[art("tick", x + 6, y - 38, 34, 37, "tick t%d" % i) for i, (x, y) in enumerate(CUPS)],
    art("splash", 160, 380, 220, 216, "burst"),
    art("banner", 40, 350, 460, 136, "banner", '<span class="l1">第 1 关</span><span class="l2">通关！</span>'),
    box(150, 126, 100, 30, "lvroll", '<span class="a">第 1 关</span><span class="b">第 2 关</span>'),
])
# P0 猜错：错杯抖动 + 灰色火漆叉，对的杯照样出金勾
DEMOS["wrong"] = stage("main", [
    cut("main", 176, 540, 46, 90, "cup c0"), cut("main", 246, 540, 46, 90, "shake"), cut("main", 318, 540, 46, 90, "cup c2"),
    art("tick", 182, 502, 34, 37, "tick t0"), art("cross", 252, 502, 34, 36, "xmark"), art("tick", 324, 502, 34, 37, "tick t2"),
])
# P0 倒酒液面 + 杯口溅起 + P1 扣券 -1
DEMOS["pour"] = stage("main", [
    box(254, 568, 30, 26, "wine"),
    art("splash", 238, 536, 62, 61, "dropsplash"),
    box(412, 488, 60, 30, "minus", "-1"),
    cut("main", 182, 738, 50, 104, "bottle"),
])
# P1 奖励带星光拖尾飞向木牌 + 放大镜赠送扫光 + x0→x1
DEMOS["fly"] = stage("main", [
    art("sparkle", 252, 518, 36, 39, "flyer f1"),
    art("sparkle", 256, 522, 24, 26, "flyer f2"),
    art("sparkle", 259, 525, 16, 17, "flyer f3"),
    cut("main", 122, 98, 296, 140, "boardpunch"),
    cut("main", 395, 440, 140, 60, "tipsweep"),
    art("sparkle", 395, 452, 28, 30, "sweepstar"),
    box(408, 480, 36, 22, "magroll", '<span class="a">x0</span><span class="b">x1</span>'),
])
# P2 蜕变入口新段提醒
DEMOS["entry"] = stage("main", [
    cut("main", 20, 440, 70, 90, "entrypulse"),
    box(22, 444, 66, 66, "ring"),
    art("sparkle", 64, 436, 24, 26, "twinkle"),
])
# P2 蜕变页：掀帘洒星光金粉 + 满段 A1 火漆印砸下
DEMOS["reveal"] = stage("reveal23", ["".join(art("sparkle", 40 + i * 46, 380, 14, 15, "dust d%d" % (i % 6)) for i in range(11))])
DEMOS["reveal50"] = stage("reveal50", [box(170, 140, 200, 760, "spot"), art("stamp", 340, 640, 170, 176, "stamp")])


# ------------------------------------------------------------------ 实机连拍（10-16 Unity Play + 本地服 3080，真实倒酒提交流程）
import glob
import io as _io
import json as _json
import os as _os
from PIL import Image as _Image

REAL_ROOT = pathlib.Path(r"D:/KB_录屏过程稿/产出-交互原型/X3_猜酒杯动效方案_20261016/实机")
# (标题, 说明, 连拍目录, 裁切框 x0,y0,x1,y1(1080x1920), 起止 ms, 输出宽)
REAL = [
    ("猜错一轮：逐杯火漆勾 / 叉", "第 2 关故意错两杯：金勾、灰叉依次砸下，猜对的杯子弹一下；重置后杯位不再掉位（BUG②已修）", "r3_wrong", (160, 820, 920, 1360), (2900, 6800), 380),
    ("全对通关：横幅 + 飞溅 → 旧杯下沉 → 关卡号上滚", "第 3 关全对：最后一杯揭晓后木桶盖横幅落下、红酒在横幅后溅开，横幅收起后旧杯依次下沉，顶部 第 3 关 → 第 4 关", "r6_clear", (0, 150, 1080, 1360), (3300, 10000), 380),
    ("倒酒：酒液自下而上涨满", "倒酒动画后杯中酒液 0→满，到顶轻晃；空杯垫底不再闪成「只剩杯脚」（BUG③已修）", "r6_clear", (560, 980, 820, 1290), (2900, 4100), 260),
    ("关卡号上滚（放大）", "旧数字上移淡出、新数字从下方弹入", "r6_clear", (300, 200, 800, 330), (8900, 10000), 380),
]


def real_seq(sub, box, rng, w):
    frames = []
    for f in sorted(glob.glob(str(REAL_ROOT / sub / "f*.png"))):
        ms = int(_os.path.basename(f)[5:10])
        if not (rng[0] <= ms <= rng[1]):
            continue
        im = _Image.open(f).convert("RGB").crop(box)
        im = im.resize((w, round(im.height * w / im.width)), _Image.LANCZOS)
        buf = _io.BytesIO()
        im.save(buf, "JPEG", quality=78)
        frames.append((ms, "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()))
    return frames


real_html = ""
for i, (title, desc, sub, box, rng, w) in enumerate(REAL):
    fr = real_seq(sub, box, rng, w)
    if not fr:
        continue
    t0 = fr[0][0]
    data = _json.dumps([[ms - t0, src] for ms, src in fr])
    real_html += ('<figure class="demo real"><figcaption><b>%s</b><span>%s</span></figcaption>'
                  '<div class="player"><img id="rp%d" alt=""><div class="pbar"><button data-p="%d">⏸</button>'
                  '<input type="range" min="0" max="%d" value="0" data-r="%d"><span data-t="%d"></span></div></div>'
                  '<script>window.RP=window.RP||[];RP[%d]=%s;</script></figure>' % (title, desc, i, i, len(fr) - 1, i, i, i, data))

# ------------------------------------------------------------------ 条目
# (优先级, 时刻, 现状(审计), 新版, 工作量, 演示key)
ITEMS = [
    ("P0", "提交后逐杯开奖", "所有杯子同一帧出结果（代码注释写「逐杯翻牌」但循环里一次全设）；勾直接出现无动画",
     "每杯间隔 0.18s 依次揭晓；对：杯身 1.0→1.15→1.0 OutBack 0.3s + 金色火漆勾从 1.7 倍砸下；错：保留现有抖动 + 灰色火漆叉砸下。全部揭晓完再进下一步", "程序 0.5d · 勾/叉已出图", "clear"),
    ("P0", "全对通关 ✅已认可", "与「部分猜对」几乎一样，只有船长 Happy 视频；没有通关时刻",
     "最后一杯揭晓后 0.2s：木桶盖横幅从上落下 OutBack 0.45s、停 0.8s，盖板上程序叠多语言「第 N 关 / 通关！」；红酒飞溅在横幅后炸开（备选：已注册未用的 Fx_Ui_21201635_Soup）；三杯同时轻跳（碰杯感）", "程序 0.5d · 横幅/飞溅已出图", "clear"),
    ("P0", "切关 ✅数字滚动已认可", "关卡文字瞬间变、旧杯子一帧消失，再重播入场",
     "旧杯子从左到右依次下沉+淡出（0.25s，间隔 0.06s）→ 顶部木牌「第 N 关」数字上滚到 N+1（0.4s）→ 现有新杯入场", "程序 0.5d", "clear"),
    ("P0", "倒酒", "先等服务器回包再播倒酒动画，酒液一帧出现；没有液面、没有溅起",
     "本地先播（失败再回滚）；杯中酒液 fillAmount 自下而上 0→1 0.35s，到顶液面 scaleY 1.06→1 轻晃 + 杯口小溅（复用飞溅图缩小）；酒瓶清空后变空瓶保持现状", "程序 1d（含失败回滚）", "pour"),
    ("P1", "每倒一杯扣券", "无任何反馈", "酒券图标处「-1」上飘淡出 0.5s，图标轻缩 0.95", "程序 0.2d", "pour"),
    ("P1", "奖励到账", "通关奖励 / 挂机领奖 / 放大镜赠送都只弹通用获得窗，没有东西飞向任何地方",
     "通用获得窗保留；同时奖励图标带星光拖尾从桌面沿弧线飞向顶部木牌（0.6s），到达木牌 punch 1.04；挂机酒票飞向补给站按钮", "程序 1d · 星光已出图", "fly"),
    ("P1", "放大镜赠送达成 / 数量变化", "「再消耗 N 可获得 1」到档无反应；xN 数字直接跳",
     "到档：提示条星光扫过一次 + 放大镜图标飞入计数位；xN 数字上滚 0.3s 并闪一下", "程序 0.3d", "fly"),
    ("P1", "顶部木牌「下个大奖」更新", "奖励图标瞬间换", "翻牌：rotateX 0→90°换图→0 共 0.4s", "程序 0.2d", None),
    ("P2", "窖藏蜕变入口新段提醒", "红点静态；头像遮罩深浅瞬间变",
     "有未看的新段：铜圈外金光描边呼吸（1.2s 循环）+ 星光闪一下 + 红点轻跳；遮罩变浅用 0.6s 过渡", "程序 0.3d", "entry"),
    ("P2", "窖藏蜕变页 ✅印章已认可", "掀帘动画已做（过冲回落 + 布料收拢 + 下摆轻晃）；进度数字静态",
     "掀帘时帘子下沿洒落星光金粉（UI 粒子 1s）；满段时舞台聚光增亮 + A1 火漆印（酒红蜡封·金杯葡萄藤，无字）砸下 0.35s（代码已接）；进度牌数字滚动", "程序 0.5d · 星光/火漆印已出图", "reveal"),
    ("P2", "全部通关", "全屏提示瞬间出现", "沿用通关横幅（叠「全部通关」字）+ 金色彩带落下 1.5s，再出提示", "程序 0.3d", None),
    ("P2", "音效（整个玩法目前 0 个）", "无", "5 个音效位：倒酒、猜对、猜错、通关、掀帘", "程序 0.3d + 音频 5 个", None),
]

NOT_DO = [
    "选中酒瓶的放大动画、拖拽时的选中框（用户 09-20 否）",
    "倒酒时酒瓶留在架上（已否）",
    "开奖视频播放期间弹奖励窗（已改为 1.0s 后出）",
    "船长立绘不播完就切回待机（旧 2.5s 方案已否）",
    "蜕变页：阶段奖、台词气泡、幕帘后暗色剪影、预览皮肤按钮（10-16 已删）",
    "美术件里烤字（横幅/印章一律无字，文字由程序叠，免多语言重出图）",
]

ASSET_LIST = [
    ("banner", "通关横幅", "木桶盖+酒红绸带+葡萄藤，椭圆盖板留空给程序叠字"),
    ("tick", "猜对", "金色火漆勾"),
    ("cross", "猜错", "灰色火漆叉"),
    ("splash", "飞溅", "红酒飞溅，通关大号 / 倒酒小号复用"),
    ("sparkle", "星光", "金色四芒星，拖尾 / 扫光 / 金粉复用"),
    ("stamp", "满段印章", "A1：酒红蜡封·金杯葡萄藤"),
]

css = open(HERE / "style.css", encoding="utf-8").read()
rows = "".join(
    '<tr class="%s"><td><b>%s</b></td><td>%s</td><td class="muted">%s</td><td>%s</td><td class="nowrap">%s</td></tr>'
    % (p.lower(), p, m, now, new, cost) for p, m, now, new, cost, _ in ITEMS)
demo_cards = [
    ("clear", "逐杯开奖 → 通关横幅 → 关卡号上滚", "P0 · 金勾逐杯砸下；最后一杯后木桶盖横幅落下、红酒溅开；顶部关卡号上滚（横幅上的字是程序叠的）"),
    ("wrong", "猜错：杯子抖动 + 灰色火漆叉", "P0 · 对的杯照样出金勾，错的杯抖一下、盖灰叉"),
    ("pour", "倒酒液面上涨 + 溅起 + 扣券 -1", "P0/P1 · 酒液自下而上灌满、杯口溅一下；酒券位飘出 -1"),
    ("fly", "奖励飞向木牌 + 放大镜赠送达成", "P1 · 星光拖尾沿弧线飞到顶部木牌、木牌一顿；提示条星光扫过，x0→x1"),
    ("entry", "窖藏蜕变入口：有新段未看", "P2 · 铜圈金光呼吸 + 星光闪一下"),
    ("reveal", "蜕变页：掀帘洒金粉", "P2 · 帘子下沿洒落星光金粉"),
    ("reveal50", "蜕变页：满段 A1 火漆印", "P2 · 已选定的 A1 火漆印砸在右下角，舞台中央聚光增亮"),
]
demos = "".join('<figure class="demo"><figcaption><b>%s</b><span>%s</span></figcaption>%s</figure>' % (t, d, DEMOS[k])
                for k, t, d in demo_cards)
assets = "".join('<figure class="asset"><div class="asset-img" style="background-image:var(--a-%s)"></div>'
                 '<figcaption><b>%s</b><span>%s</span></figcaption></figure>' % (k, t, d) for k, t, d in ASSET_LIST)
html = open(HERE / "tpl.html", encoding="utf-8").read()
html = (html.replace("{{CSS}}", css)
        .replace("{{FRAMEVARS}}", ";".join("--f-%s:url(%s)" % (k, v) for k, v in FRAMES.items()))
        .replace("{{ASSETVARS}}", ";".join("--a-%s:url(%s)" % (k, v) for k, v in ASSETS.items()))
        .replace("{{REAL}}", real_html).replace("{{ROWS}}", rows).replace("{{DEMOS}}", demos).replace("{{ASSETS}}", assets)
        .replace("{{NOTDO}}", "".join("<li>%s</li>" % x for x in NOT_DO)))
OUT.write_text(html, encoding="utf-8")
print("written", OUT, round(OUT.stat().st_size / 1024), "KB")
