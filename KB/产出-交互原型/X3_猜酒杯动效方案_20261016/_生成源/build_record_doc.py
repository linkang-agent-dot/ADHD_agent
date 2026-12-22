# -*- coding: utf-8 -*-
"""猜酒杯动效优化 · 录屏说明（本地单文件 HTML：视频 / 图片全部 base64 内嵌，可直接转发）。

内容 = 两段原速实机录屏（带可点击章节）+ 动效清单落地状态 + 实测修掉的 BUG + 待验项 + 美术件 + 改动文件清单。
录屏源在 D:\\KB_录屏过程稿\\产出-交互原型\\X3_猜酒杯动效方案_20261016\\实机\\（30fps gdigrab 实录，见 GUI 知识「录屏」条）。
复用：改 VIDEOS 的章节时间点、ITEMS 状态，重跑即可。
"""
import base64
import html
import io
import pathlib
import shutil
import sys

from PIL import Image

# --folder：输出「HTML + 录屏 mp4」文件夹版（页面用相对路径引用本地视频，不内嵌），默认仍出单文件版
FOLDER = "--folder" in sys.argv

HERE = pathlib.Path(__file__).parent
OUT = HERE.parent / "猜酒杯_动效优化_录屏说明_20261019.html"
DIR = HERE.parent / "猜酒杯_动效优化_录屏说明_20261019"
if FOLDER:
    (DIR / "录屏").mkdir(parents=True, exist_ok=True)
    OUT = DIR / "录屏说明.html"
REC = pathlib.Path(r"D:/KB_录屏过程稿/产出-交互原型/X3_猜酒杯动效方案_20261016/实机")
SPR = pathlib.Path(r"C:/x3-project/client/Assets/Res/UI/Spirits/ActvWineCup")
BG_OLD = pathlib.Path(r"D:/KB_录屏过程稿/产出-本地化与美术/X3/猜酒杯皮肤_窖藏侍酒师_20261015/蜕变页背景/SeaRevealBg_原版_地毯在台前.png")


def b64file(p, mime):
    return "data:%s;base64,%s" % (mime, base64.b64encode(pathlib.Path(p).read_bytes()).decode())


def thumb(p, w, fmt="PNG", bg=None):
    im = Image.open(p).convert("RGBA")
    im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    if fmt == "JPEG":
        base = Image.new("RGB", im.size, bg or (40, 28, 20))
        base.paste(im, mask=im.split()[3])
        im = base
    buf = io.BytesIO()
    im.save(buf, fmt, **({"quality": 82} if fmt == "JPEG" else {"optimize": True}))
    return "data:image/%s;base64,%s" % (fmt.lower(), base64.b64encode(buf.getvalue()).decode())


# ---------------------------------------------------------------- 录屏 + 章节（秒）
VIDEOS = [
    ("rec1", "录屏一 · 开奖、错误区联动、通关切关", "第 10 关：先故意错两杯，再全对通关。按真实流程倒酒、提交，服务端回结果。",
     REC / "猜酒杯动效_错误区联动_30fps_20261019.mp4", [
         (1.5, "倒酒：杯中酒液自下而上涨满、到顶轻晃"),
         (8.5, "逐杯开奖：金色火漆勾、灰色火漆叉依次砸下"),
         (10.0, "错杯排空，一滴同色酒从杯口落进下方错误区，落点闪星光"),
         (15.0, "再倒两杯（这次都对）"),
         (22.0, "全对：错误区里的旧标记放大飞回杯里"),
         (23.0, "通关横幅落下，红酒在横幅后溅开"),
         (24.5, "横幅收起，旧杯依次下沉，顶部关卡号上滚到下一关"),
     ]),
    ("rec2", "录屏二 · 窖藏蜕变页", "先模拟「上次看到第 1 段、现在打到 20 关」，再模拟「打满 50 关」。",
     REC / "猜酒杯_窖藏蜕变页_修正_30fps_20261019.mp4", [
         (0.0, "打开蜕变页：进度条涨到 20 关，帘子从第 1 段掀到第 3 段"),
         (2.5, "帘子是半透明的：没揭开的部分能隐约看到人影"),
         (7.1, "打满 50 关：帘子全部掀起，人站在地毯上"),
         (9.6, "满段火漆印砸在进度条终点（第 50 关）上"),
     ]),
]

# ---------------------------------------------------------------- 动效清单（优先级, 动效, 怎么动, 状态, 录屏位置）
DONE, PART, TODO = "done", "part", "todo"
ITEMS = [
    ("P0", "逐杯开奖", "每杯间隔 0.18s 依次揭晓；对 = 金色火漆勾从 1.7 倍砸下 + 杯身弹一下；错 = 灰色火漆叉砸下 + 原有抖动", DONE, ("rec1", 8.5)),
    ("P0", "通关横幅", "木桶盖横幅落下停 0.8s，盖板上程序叠「第 N 关 / 已通关」；红酒在横幅后溅开；三杯轻跳", DONE, ("rec1", 23.0)),
    ("P0", "切关", "旧杯从左到右下沉淡出；顶部「第 N 关」上滚到 N+1", DONE, ("rec1", 24.5)),
    ("P0", "倒酒液面", "倒完后酒液 0→满（0.35s），到顶轻晃", PART, ("rec1", 1.5)),
    ("新增", "杯子 ↔ 错误区联动", "猜错：错杯排空、酒滴落进错误区成为新标记；猜对：错误区旧标记飞回杯里消失", DONE, ("rec1", 10.0)),
    ("P1", "每倒一杯扣券 -1", "酒券图标处「-1」上飘淡出", TODO, None),
    ("P1", "奖励飞向木牌", "奖励图标带星光拖尾沿弧线飞到顶部木牌，木牌一顿", TODO, None),
    ("P1", "放大镜赠送达成", "提示条星光扫过，xN 数字上滚", TODO, None),
    ("P1", "木牌「下个大奖」翻牌", "rotateX 翻牌换图", TODO, None),
    ("P2", "窖藏蜕变入口提醒", "铜圈金光呼吸 + 星光闪一下", TODO, None),
    ("P2", "蜕变页满段火漆印", "满段时 A1 火漆印从 2.2 倍砸到进度条终点节点上", DONE, ("rec2", 9.6)),
    ("P2", "蜕变页掀帘金粉", "掀帘时帘子下沿洒星光金粉", TODO, None),
    ("P2", "全部通关", "沿用通关横幅 + 彩带", TODO, None),
    ("P2", "音效", "倒酒 / 猜对 / 猜错 / 通关 / 掀帘 5 个音效位", TODO, None),
]
STATE_TXT = {DONE: "已做 · 已实机", PART: "已做主体", TODO: "未开工"}
NOTE = {"倒酒液面": "「本地先播、失败回滚」没做：牵涉网络回滚，单独评估"}

# ---------------------------------------------------------------- 实测修掉的 BUG
BUGS = [
    ("全对通关时横幅、下沉整段没播，上一关的勾留到下一关", "补组件时判空写法不对（Unity 假 null），抛异常打断演出", "改显式判空；演出段再包一层保护，出错只记日志、不卡结算"),
    ("一轮结束后猜对的杯子掉到桌面下 60 像素", "复位时用了模板的坐标，模板和克隆体尺寸不同", "统一按锚点坐标复位"),
    ("倒酒时杯子一闪只剩杯脚", "灌酒期间垫底的空杯图被界面刷新藏掉", "灌酒期间空杯图一直垫着"),
    ("错杯排空后杯子闪回一帧满杯", "排空结束先复位液面、后刷新界面", "排空结束先藏酒液再复位"),
    ("错误区标记太小，看不出是从杯里掉下去的", "原图只有十来像素", "飞行中放大 2.4 倍并拖两颗残影，落点闪星光"),
    ("红酒飞溅压在杯子上，太重", "位置偏低", "挪到横幅正后方、缩小一档"),
    ("蜕变页人物只露出一块深色方块", "人物视频节点上有个复制来的裁剪遮罩，放大后把下半身切掉", "删掉遮罩，全身完整显示"),
    ("蜕变页人踩在虚空上、不在地毯上", "地毯在台前，人在帘子后面的舞台上", "背景里把地毯挪到人脚下的光圈里、按透视缩小，原位置补成地板；人缩到 1.08 倍站在地毯中央"),
    ("蜕变页标题是空的", "标题文字组件本身是关着的", "打开组件；新文案「侍酒师在帘后等你」16 语已合 df（!3927）"),
    ("满段火漆印压在右下角文字上，位置别扭", "放在右下角，跟进度没关系", "改盖在进度条终点节点（第 50 关）上"),
]

PENDING = [
    "通关奖励弹窗的时机：本地测试号的弹窗队列被一个旧的补签到弹窗卡住（与本次改动无关），这里看不到。演出拉长后，奖励窗应在横幅收起后弹出，需换号或真机确认。",
    "录屏里蜕变页标题和底部文字是运行时写入的：本地服还没更新多语言包。df 上已是正式配置（标题 !3927，底部「已获得皮肤！」10-16 已合），导表 Jenkins #953 已触发。",
    "火漆印会盖住「第 50 关」这几个字，满段后这个标签已没有信息量；不接受的话可以缩小或挪到节点上方。",
    "脚下接地阴影没做成：贴图在游戏里显示不出来，原因没查清，节点已拿掉，接地感靠地毯。阴影图 SeaRevealFigShadow.png 还在工程目录里，待你确认后删。",
    "客户端改动都还没提交。你过完这一版后，开独立分支推 dev_festival（动效 + 蜕变页修复一起）。",
]

ASSETS = [
    (SPR / "SeaFxBanner.png", "通关横幅", "木桶盖 + 酒红绸带，盖板留空给程序叠字"),
    (SPR / "SeaFxSeal.png", "猜对", "金色火漆勾"),
    (SPR / "SeaFxSealX.png", "猜错", "灰色火漆叉"),
    (SPR / "SeaFxSplash.png", "红酒飞溅", "通关大号 / 倒酒小号复用"),
    (SPR / "SeaFxSparkle.png", "星光", "落点 / 收回 / 金粉复用"),
    (SPR / "SeaRevealStamp.png", "满段火漆印", "A1：酒红蜡封 · 金杯葡萄藤"),
]

FILES = [
    ("新增", "client/Assets/Scripts/UI/WineCup/UIWineCup.Motion.cs", "全部动效逻辑（逐杯开奖 / 横幅 / 切关 / 液面 / 错误区联动）"),
    ("修改", "client/Assets/Scripts/UI/WineCup/UIWineCup.cs", "约 40 行：开奖循环、排空、复位、液面的调用点"),
    ("修改", "client/Assets/Res/UI/Prefab/ActvWineCup/UIWineCup.prefab", "加隐藏节点：杯上勾 / 叉，整屏横幅 / 飞溅 / 星光模板"),
    ("新增", "client/Assets/Res/UI/Spirits/ActvWineCup/SeaFx*.png ×5", "横幅 / 勾 / 叉 / 飞溅 / 星光"),
    ("修改", "client/Assets/Scripts/UI/WineCup/UIWineCupReveal.cs", "标题改读新 key、火漆印挂终点节点、判空修正"),
    ("修改", "client/Assets/Res/UI/Prefab/ActvWineCup/UIWineCupReveal.prefab", "人物位置 / 删遮罩 / 帘子 0.94 / 标题启用 / 火漆印节点"),
    ("修改", "client/Assets/Res/UI/Spirits/ActvWineCup/SeaRevealBg.png", "地毯挪到人脚下（原版已备份到 D 盘过程稿）"),
    ("已合 df", "gdconfig/tsv/i18n/Text__Text.tsv", "新增 TXT_ActvWineCup_RevealHeader（MR !3927，b6158a94f7f）"),
]

# ---------------------------------------------------------------- 渲染
e = html.escape


def video_src(path):
    if not FOLDER:
        return b64file(path, "video/mp4")
    dst = DIR / "录屏" / pathlib.Path(path).name
    shutil.copyfile(path, dst)
    return "录屏/" + dst.name
vid_html = ""
for vid, title, desc, path, chapters in VIDEOS:
    chips = "".join('<li><button type="button" class="ch" data-v="%s" data-t="%.1f"><span class="ts">%d:%04.1f</span>%s</button></li>'
                    % (vid, t, int(t // 60), t % 60, e(txt)) for t, txt in chapters)
    vid_html += ('<section class="rec" id="%s"><h2>%s</h2><p class="lede">%s</p><div class="rec-body">'
                 '<div class="player"><video id="v-%s" controls loop muted playsinline preload="auto" src="%s"></video></div>'
                 '<ol class="chapters">%s</ol></div></section>'
                 % (vid, e(title), e(desc), vid, video_src(path), chips))

rows = ""
for pri, name, how, st, at in ITEMS:
    link = ('<button type="button" class="ch mini" data-v="%s" data-t="%.1f">%s %.1fs</button>' % (at[0], at[1], "录屏一" if at[0] == "rec1" else "录屏二", at[1])) if at else '<span class="muted">—</span>'
    note = ('<div class="note">%s</div>' % e(NOTE[name])) if name in NOTE else ""
    rows += ('<tr><td><span class="pri p-%s">%s</span></td><td><b>%s</b>%s</td><td class="muted">%s</td><td><span class="st st-%s">%s</span></td><td>%s</td></tr>'
             % ("new" if pri == "新增" else pri.lower(), e(pri), e(name), note, e(how), st, STATE_TXT[st], link))
done_n = sum(1 for i in ITEMS if i[3] != TODO)

bug_rows = "".join('<tr><td>%d</td><td>%s</td><td class="muted">%s</td><td>%s</td></tr>' % (i + 1, e(a), e(b), e(c)) for i, (a, b, c) in enumerate(BUGS))
pend = "".join("<li>%s</li>" % e(x) for x in PENDING)
assets = "".join('<figure class="asset"><img alt="%s" src="%s"><figcaption><b>%s</b><span>%s</span></figcaption></figure>'
                 % (e(t), thumb(p, 220), e(t), e(d)) for p, t, d in ASSETS)
bg_cmp = ('<div class="bgcmp"><figure><img alt="原背景" src="%s"><figcaption>原背景：地毯在台前</figcaption></figure>'
          '<figure><img alt="新背景" src="%s"><figcaption>新背景：地毯挪到人脚下，原位置补成地板</figcaption></figure></div>'
          % (thumb(BG_OLD, 300, "JPEG"), thumb(SPR / "SeaRevealBg.png", 300, "JPEG")))
files = "".join('<tr><td><span class="tag">%s</span></td><td><code>%s</code></td><td class="muted">%s</td></tr>' % (e(a), e(b), e(c)) for a, b, c in FILES)

page = (HERE / "record_doc_tpl.html").read_text(encoding="utf-8")
page = (page.replace("{{VIDEOS}}", vid_html).replace("{{ROWS}}", rows).replace("{{BUGS}}", bug_rows)
        .replace("{{PENDING}}", pend).replace("{{ASSETS}}", assets).replace("{{BGCMP}}", bg_cmp).replace("{{FILES}}", files)
        .replace("{{DONE_N}}", str(done_n)).replace("{{ALL_N}}", str(len(ITEMS))).replace("{{BUG_N}}", str(len(BUGS))))
OUT.write_text(page, encoding="utf-8")
print("written", OUT, round(OUT.stat().st_size / 1024), "KB")
