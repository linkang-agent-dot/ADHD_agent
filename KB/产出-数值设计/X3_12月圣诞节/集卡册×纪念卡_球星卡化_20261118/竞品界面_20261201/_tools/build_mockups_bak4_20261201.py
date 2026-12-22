# -*- coding: utf-8 -*-
"""X3 球星卡（收藏卡）界面效果图 4 屏 —— 离线 HTML/CSS 拼图 + Playwright 截图。
- 顶栏/底栏 = 现役「酒馆回忆 > 纪念卡册」实机截图切片（Unity实机_20261109/纪念卡16语_cn.png），页签文字用 PIL 重写。
- 卡面 = 现役纪念卡真卡面 MemorialCardUpgrade/*face1.png（只读）。12-01 重构为纯广度：一套 12 张按稀有度（普通原样 / 稀有 Refractor / 传说 Prizm+编号+钢印 / 特卡 Superfractor+签名），无升档。
- 5 屏：总览 / 系列页（按稀有度分区）/ 单卡详情 / 开包结果弹窗 / 开卡包（4 层抽卡道具）。
- 不碰共享 Unity、不改代码仓。
用法：python -X utf8 build_mockups.py   → ../效果图_N_*.png + ../_mock_screens.html
"""
import base64, io, os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
SHOT = r"C:\ADHD_agent\KB\产出-数值设计\X3_11月黑五节日\第3包_20261030\接手_20261105\Unity实机_20261109\纪念卡16语_cn.png"
FACE_DIR = r"C:\x3-project\client\Assets\Res\UI\Spirits\MemorialCardUpgrade"
FONT = r"C:\Windows\Fonts\msyhbd.ttc"

FACES = {  # 与 v7 同一组示意卡（圣诞系列角色未定）；已开图看过，排除了带南瓜的万圣卡 luna/nightrose/hani
    "tiamat": (r"Tiamat\img_memorial_card_111_face1.png", "提亚马特"),
    "elina": (r"Elina\elina_t2_face1.png", "艾琳娜"),
    "crystal": (r"Crystal\crystal_t2_face1.png", "克里斯塔尔"),
    "celeste": (r"Celeste\celeste_t2_face1.png", "星璃"),
    "samira": (r"Samira\samira_t2_face1.png", "萨米拉"),
    "amina": (r"Amina\img_memorial_card_101_face1.png", "阿米娜"),
    # 下期预告示意
    "hopkins": (r"Hopkins\hopkins_t2_face1.png", ""),
    "cleopatra": (r"Cleopatra\cleopatra_t2_face1.png", ""),
    "marina": (r"Marina\marina_t2_face1.png", ""),
}


def uri(im, fmt="WEBP", q=86):
    buf = io.BytesIO()
    im.save(buf, format=fmt, quality=q)
    mime = "image/webp" if fmt == "WEBP" else "image/png"
    return f"data:{mime};base64," + base64.b64encode(buf.getvalue()).decode()


def tab_blank(src, x0, x1, sx0, sx1):
    """把页签中间的字抹掉：用无字的竖条横向拉伸覆盖。"""
    t = src.copy()
    strip = t.crop((sx0, 0, sx1, t.height)).resize((x1 - x0, t.height))
    t.paste(strip, (x0, 0))
    return t


def build_chrome():
    im = Image.open(SHOT).convert("RGBA")
    W = 1080
    # 顶栏：标题条 + 页签行（0..232）
    top = im.crop((0, 0, W, 232))
    top.paste(top.crop((600, 0, 740, 50)), (262, 0))  # 抹掉 Fps 调试字
    unsel = im.crop((62, 140, 382, 232))
    unsel = tab_blank(unsel, 40, 300, 8, 36)  # 去「相册」+红点
    sel = im.crop((413, 128, 733, 232))
    sel = tab_blank(sel, 30, 296, 10, 28)
    f = ImageFont.truetype(FONT, 40)
    def label(tab, text, color):
        t = tab.copy(); d = ImageDraw.Draw(t)
        w = d.textlength(text, font=f)
        d.text(((t.width - w) / 2, t.height / 2 - 28 + (6 if t.height < 100 else 10)), text, font=f, fill=color)
        return t
    top.alpha_composite(label(unsel, "相册", (95, 62, 32)), (40, 140))
    top.alpha_composite(label(unsel, "纪念卡册", (95, 62, 32)), (372, 140))
    top.alpha_composite(label(sel, "球星卡", (92, 56, 24)), (712, 128))
    # 新页签小红点 NEW
    d = ImageDraw.Draw(top)
    d.rounded_rectangle((960, 120, 1048, 156), 14, fill=(214, 40, 40), outline=(255, 220, 160), width=3)
    d.text((972, 120), "NEW", font=ImageFont.truetype(FONT, 26), fill="white")
    # 底栏：木条 + 返回 + 加成总览（抠掉上方卡图）
    bot = Image.new("RGBA", (W, 170), (0, 0, 0, 0))
    bot.paste(im.crop((0, 1798, W, 1920)), (0, 48))
    back = im.crop((0, 1796, 176, 1920))
    px = back.load()
    for y in range(back.height):
        for x in range(back.width):
            r, g, b, a = px[x, y]
            if y < 18 and r > 200 and g > 185:
                px[x, y] = (0, 0, 0, 0)
    bot.alpha_composite(back, (0, 46))
    cx, cy, R = 958, 1832, 78
    circ = im.crop((cx - R, cy - R, cx + R, 1920))
    m = Image.new("L", circ.size, 0)
    ImageDraw.Draw(m).ellipse((0, 0, 2 * R, 2 * R), fill=255)
    mk = Image.new("L", circ.size, 0); md = ImageDraw.Draw(mk)
    md.ellipse((0, 0, 2 * R, 2 * R), fill=255); md.rectangle((0, (1798 - (cy - R)), circ.width, circ.height), fill=255)
    circ.putalpha(mk)
    bot.alpha_composite(circ, (cx - R, 170 - circ.height))
    # 纸面底色采样
    cream = im.getpixel((20, 600))[:3]
    return uri(top, "PNG"), uri(bot, "PNG"), cream


def faces():
    out = {}
    for k, (p, _, _) in CARDS.items():
        im = Image.open(os.path.join(FACE_DIR, p)).convert("RGB").resize((340, 512), Image.LANCZOS)
        out[k] = uri(im, "WEBP", 84)
    return out


# 12-01 纯广度：一套 12 张 = 普通 6 / 稀有 4 / 传说 2 + 特卡（示意角色，同 v7）
CARDS = {
    "tiamat": (r"Tiamat\img_memorial_card_111_face1.png", "提亚马特", "l"),
    "celeste": (r"Celeste\celeste_t2_face1.png", "星璃", "l"),
    "elina": (r"Elina\elina_t2_face1.png", "艾琳娜", "r"),
    "crystal": (r"Crystal\crystal_t2_face1.png", "克里斯塔尔", "r"),
    "liuliu": (r"Liuliu\liuliu_t2_face1.png", "柳柳", "r"),
    "marina": (r"Marina\marina_t2_face1.png", "玛丽娜", "r"),
    "samira": (r"Samira\samira_t2_face1.png", "萨米拉", "c"),
    "amina": (r"Amina\img_memorial_card_101_face1.png", "阿米娜", "c"),
    "elysia": (r"Elysia\elysia_t2_face1.png", "爱丽希雅", "c"),
    "frost": (r"Frost\frost_t2_face1.png", "弗洛斯特", "c"),
    "hopkins": (r"Hopkins\hopkins_t2_face1.png", "霍普金斯", "c"),
    "cleopatra": (r"Cleopatra\cleopatra_t2_face1.png", "克娄巴特拉", "c"),
}
OWNED = {"tiamat", "elina", "crystal", "liuliu", "samira", "amina", "elysia", "frost", "cleopatra"}  # 9/12；缺 星璃(传)/玛丽娜(稀)/霍普金斯(普)
DUP = {"samira": 3, "amina": 2, "elina": 1, "tiamat": 1}
SERIAL = {"tiamat": "No.0213", "celeste": "No.0087"}
RN = {"c": ("普通", "#8aa9c8"), "r": ("稀有", "#9db3d6"), "l": ("传说", "#e0a640"), "sp": ("特卡", "#d0508a")}
HOW = {"c": "补给包 普通 70%", "r": "典藏礼盒 稀有 42%", "l": "珍藏盒 传说 20%<br>至尊盒 必出"}


def card(face, rar, cls="", serial=None, mark=""):
    s = serial if serial is not None else (SERIAL.get(face, "") if rar == "l" else ("1 OF 1" if rar == "sp" else ""))
    m = f'<b class="mk">{mark}</b>' if mark else ""
    return (f'<div class="cd {rar} {cls}"><img src="{{{{{face}}}}}"><i class="foil"></i><i class="glare"></i><i class="ring"></i>'
            f'<b class="ser">{s}</b><b class="first">2026.12 · 1ST</b>{m}'
            f'<span class="sig"><em>SIGNED FOR</em>Captain Lin</span></div>')


def locked(face, rar, how):
    return card(face, rar, "off").replace("</div>", f'<span class="offtxt"><b>?</b>{how}</span></div>', 1)


def badge(n, x, y):
    return f'<b class="bd" style="left:{x}px;top:{y}px">{n}</b>'


def rtag(r):
    return f'<span class="tg" style="background:{RN[r][1]}">{RN[r][0]}</span>'


CSS = r"""
*{box-sizing:border-box;margin:0;padding:0}
body{background:#222;font-family:"Microsoft YaHei",sans-serif;padding:20px;display:flex;gap:20px;flex-wrap:wrap}
.scr{width:540px;height:960px;position:relative;overflow:hidden;background:var(--cream);color:#5a3a1e}
.top{position:absolute;left:0;top:0;width:540px}
.bot{position:absolute;left:0;bottom:0;width:540px;z-index:5}
.paper{position:absolute;left:8px;right:8px;top:116px;bottom:50px;background:linear-gradient(#f3e6c8,#ead9b2);border:2px solid #c9a46a;border-top:none;border-radius:0 0 8px 8px}
.cd{position:relative;aspect-ratio:680/1024;border-radius:7px;overflow:hidden;background:#111;box-shadow:0 3px 8px rgba(60,30,10,.45)}
.cd img{width:100%;height:100%;object-fit:cover;display:block}
.cd i,.cd b,.cd .sig{position:absolute;pointer-events:none}
.cd .foil,.cd .glare,.cd .ring{inset:0;opacity:0}
.cd .ser{left:6%;top:4.5%;font:800 9px Consolas,monospace;color:#ffe8a6;background:linear-gradient(135deg,rgba(38,20,10,.92),rgba(96,50,16,.92));border:1px solid #e9b75c;border-radius:4px;padding:1px 4px;display:none}
.cd .first{right:6%;top:4.5%;font:800 7px sans-serif;color:#1a1007;background:linear-gradient(135deg,#ffd778,#f29d38);padding:2px 3px;border-radius:4px;display:none}
.cd .sig{left:8%;right:8%;bottom:6%;text-align:right;background:linear-gradient(90deg,transparent,rgba(20,10,4,.72));color:#ffe2a0;font:16px "Segoe Script",cursive;display:none;line-height:1.1;padding:2px 4px}
.cd .sig em{display:block;font:700 5px sans-serif;letter-spacing:2px;color:#e8c88a;font-style:normal}
.cd .mk{left:6%;bottom:6%;width:28%;aspect-ratio:1;border-radius:50%;display:grid;place-items:center;font:800 8px/1 Georgia,serif;color:#3a2003;background:radial-gradient(circle at 35% 30%,#fffbe6,#f6d27a 45%,#b47a1e 80%);box-shadow:0 0 0 2px #fff3c4,0 0 10px rgba(255,210,110,.9);text-align:center;z-index:3}
/* 稀有 Refractor：细斜彩线 + 银边 */
.cd.r{box-shadow:0 0 0 2px #e6ebf2,0 0 10px rgba(220,230,245,.8)}
.cd.r .foil{opacity:.55;mix-blend-mode:color-dodge;background:repeating-linear-gradient(112deg,rgba(255,70,140,.55) 0 1.5px,rgba(255,215,70,.55) 1.5px 3px,rgba(70,255,190,.55) 3px 4.5px,rgba(80,160,255,.55) 4.5px 6px,transparent 6px 8px);
  -webkit-mask-image:linear-gradient(112deg,transparent 30%,#000 50%,transparent 70%)}
/* 传说 Prizm：棱镜格 + 放射光束 + 金箔边 + 编号 + 钢印 */
.cd.l{box-shadow:0 0 0 3px #f3cf7c,0 0 14px rgba(255,200,100,.8)}
.cd.l .foil{opacity:.42;mix-blend-mode:color-dodge;background:linear-gradient(60deg,transparent 48%,rgba(255,255,255,.5) 50%,transparent 52%) 0 0/16px 28px,linear-gradient(-60deg,transparent 48%,rgba(255,255,255,.5) 50%,transparent 52%) 0 0/16px 28px,
  repeating-conic-gradient(from 0deg at 65% 32%,rgba(255,60,120,.4) 0 3deg,rgba(255,210,60,.4) 3deg 6deg,rgba(60,255,190,.4) 6deg 9deg,rgba(70,160,255,.4) 9deg 12deg,transparent 12deg 24deg)}
.cd.l .ser,.cd.l .first,.cd.sp .ser,.cd.sp .first,.cd.sp .sig{display:block}
/* 特卡 Superfractor：金漩涡 + 彩虹外圈 + 铭牌 + 签名 */
.cd.sp{box-shadow:0 0 16px rgba(255,205,110,.9)}
.cd.sp .foil{opacity:.45;mix-blend-mode:color-dodge;background:repeating-conic-gradient(from 20deg at 50% 56%,rgba(255,214,120,.5) 0 2deg,transparent 2deg 6deg)}
.cd.sp .ring{opacity:1;padding:4px;border-radius:7px;background:conic-gradient(#ff3c6e,#ffd741,#41ffc3,#41afff,#c350ff,#ff3c6e);-webkit-mask:linear-gradient(#000 0 0) content-box,linear-gradient(#000 0 0);-webkit-mask-composite:xor}
.cd.sp .ser{background:linear-gradient(100deg,#b8862e,#fff3c8 30%,#d9a646 45%,#fffbe8 50%,#c8922f);color:#2b1a05;border:1px solid #fff6d6;font-family:Georgia,serif}
.cd.off img{filter:grayscale(1) brightness(.28) contrast(1.2)}
.cd.off .foil,.cd.off .glare,.cd.off .ring,.cd.off .ser,.cd.off .first,.cd.off .sig,.cd.off .mk{display:none}
.cd.off{box-shadow:0 0 0 1px #8a6a3a}
.cd.sm .first{display:none}
span.dupe{top:3px;right:3px;bottom:auto}
.cd .offtxt{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;color:#f3e2bd;font-size:9px;text-align:center;padding:4px;line-height:1.35}
.cd .offtxt b{position:static;display:block;font-size:18px;color:#c9a46a;margin-bottom:3px}
.tg{display:inline-block;font:700 10px sans-serif;color:#fff;border-radius:9px;padding:1px 6px;text-shadow:0 1px 1px rgba(0,0,0,.5)}
.bd{position:absolute;z-index:20;width:22px;height:22px;border-radius:50%;background:#e02424;color:#fff;font:800 13px/20px sans-serif;text-align:center;border:2px solid #fff;box-shadow:0 2px 5px rgba(0,0,0,.5)}
.h{font-weight:800;color:#5a3a1e}
.dim{color:#9a7a52;font-size:11px}
.btn{display:inline-block;background:linear-gradient(#f9d977,#e3a536);border:2px solid #8a5a20;border-radius:10px;color:#4a2a0c;font-weight:800;font-size:15px;padding:7px 16px;box-shadow:0 3px 0 #6a4214;text-align:center}
.btn.g{background:linear-gradient(#8fd36a,#4f9c32);color:#fff;border-color:#2f6a1a;box-shadow:0 3px 0 #2a5a14;text-shadow:0 1px 1px #224}
.btn.s{font-size:12px;padding:4px 10px}
.dupe{position:absolute;right:3px;bottom:3px;z-index:4;font:800 9px sans-serif;color:#fff;background:rgba(40,110,40,.92);border-radius:6px;padding:1px 4px}
.mile3{display:flex;gap:6px}.mile3>div{flex:1;border-radius:8px;padding:5px 7px;font-size:11px;background:#f8edd2;border:2px solid #d6b47a;line-height:1.35}
.mile3>div.ok{background:#e6f5d6;border-color:#6aa84f}.mile3 b{display:block;font-size:12px}
.mile3 .pb{height:5px;background:#e0cfa8;border-radius:3px;margin-top:3px}.mile3 .pb i{display:block;height:5px;border-radius:3px;background:linear-gradient(90deg,#e3a536,#f9d977)}
.panel{background:#5a3a1e;color:#f6e3b8;border-radius:10px;padding:8px 12px}
.boxart{border-radius:10px;display:grid;place-items:center;font:800 12px/1.15 Georgia,serif;letter-spacing:1px;text-align:center;color:#1b1206}
.bx1{background:linear-gradient(135deg,#d9c7a2,#a88a5a)}.bx2{background:linear-gradient(135deg,#9fd0ff,#cfe6ff 40%,#7aa6d8);box-shadow:inset 0 0 0 3px #e8f2ff}
.bx3{background:linear-gradient(135deg,#7a5212,#ffe9a8 35%,#b07a22 60%,#fff3c4);box-shadow:inset 0 0 0 3px #3a2408}
.bx4{background:radial-gradient(circle at 50% 40%,#3a2608,#120b04 75%);color:#ffe6a6;box-shadow:0 0 0 3px #f6d27a,0 0 14px rgba(255,205,110,.7)}
.odds{display:flex;height:7px;border-radius:4px;overflow:hidden;margin:3px 0}.odds i{display:block;height:100%}
.oc{background:#8aa9c8}.or{background:#9db3d6;background:linear-gradient(90deg,#c7d3e6,#9db3d6)}.ol{background:#e0a640}
"""


def screen1():
    miss = [(f, CARDS[f][2]) for f in ("celeste", "marina", "hopkins")]
    missing = "".join(f'<div style="width:46px">{locked(f, r, "")}</div>' for f, r in miss)
    past = "".join(f'<div style="width:40px;margin-left:-14px">{card(f, r)}</div>' for f, r in [("cleopatra", "c"), ("elina", "r"), ("tiamat", "l")])
    return f"""
    <div style="position:absolute;left:18px;right:18px;top:126px">
      <div class="panel" style="display:flex;justify-content:space-between;align-items:center">
        <div><div style="font-size:11px;opacity:.8">本期收录</div><div style="font:800 22px sans-serif">9<span style="font-size:12px">/12</span></div></div>
        <div style="font-size:11px;line-height:1.6">{rtag('c')} 5/6<br>{rtag('r')} 3/4</div>
        <div style="font-size:11px;line-height:1.6">{rtag('l')} 1/2<br>{rtag('sp')} 0</div>
        <div><div style="font-size:11px;opacity:.8">集齐加成</div><div style="font:800 14px sans-serif;color:#ffd66a">0 / 3 项</div></div>
      </div>
      <div style="position:relative;height:132px;margin-top:10px;border-radius:10px;overflow:hidden;border:3px solid #c9a46a;background:#2a160a">
        <div style="position:absolute;right:-4px;top:8px;display:flex">
          {''.join(f'<div style="width:70px;margin-left:-20px;transform:rotate({r}deg) translateY({abs(r)}px)">{card(f, k)}</div>' for f, k, r in [("samira","c",-10),("elina","r",-4),("tiamat","l",3),("crystal","r",9)])}
        </div>
        <div style="position:absolute;left:12px;top:8px;color:#ffe9b8">
          <div style="font:800 20px sans-serif;text-shadow:0 2px 3px #000">雪夜童话 · S1</div>
          <div style="font-size:11px;opacity:.85">12 张 · 跨 2 期大富翁 · 剩余 12 天</div>
          <div style="margin-top:8px;font-size:12px">收录 <b style="font-size:18px;color:#ffd66a">9/12</b></div>
          <div style="width:170px;height:8px;background:#5b3a20;border-radius:4px;margin-top:3px"><div style="width:75%;height:8px;background:linear-gradient(90deg,#f9d977,#e3a536);border-radius:4px"></div></div>
        </div>
      </div>
      <div style="display:flex;align-items:center;gap:8px;margin-top:8px;background:#f8edd2;border:2px solid #d6b47a;border-radius:10px;padding:6px 10px">
        <div class="h" style="font-size:13px;width:62px;line-height:1.3">还差<br>3 张</div>{missing}
        <div style="font-size:11px;line-height:1.5;margin-left:4px">星璃 {rtag('l')}<br>玛丽娜 {rtag('r')}<br>霍普金斯 {rtag('c')}</div>
      </div>
      <div class="mile3" style="margin-top:8px">
        <div><b>集齐普通 5/6</b>全兵种 +1%<div class="pb"><i style="width:83%"></i></div></div>
        <div><b>集齐稀有 3/4</b>全兵种 +1.5%<div class="pb"><i style="width:75%"></i></div></div>
        <div><b>全套 9/12</b>全兵种 +4.4% + 称号<div class="pb"><i style="width:75%"></i></div></div>
      </div>
      <div style="display:flex;gap:8px;margin-top:10px">
        <div class="panel" style="flex:1.2"><div style="font-size:11px;opacity:.8">回收分</div><div style="font:800 22px sans-serif;color:#9fe3a0">86</div>
          <div style="font-size:11px">够换：补给包 ×8 <b>或</b> 典藏礼盒 ×2</div><div class="btn s" style="margin-top:5px">兑换</div></div>
        <div style="flex:1;display:flex;flex-direction:column;gap:6px;justify-content:center">
          <div class="btn g" style="font-size:17px;padding:10px 0">开卡包</div>
          <div class="dim" style="text-align:center">持有：补给包 ×3 · 典藏礼盒 ×1</div></div>
      </div>
      <div class="h" style="margin:12px 2px 6px;font-size:14px">往期系列 <span class="dim">（集齐的加成永久保留，往期卡不下架）</span></div>
      <div style="display:flex;gap:8px">
        <div style="flex:1;display:flex;align-items:center;gap:8px;background:#e9dbb8;border:2px solid #b08c58;border-radius:10px;padding:6px 10px 6px 22px">
          {past}<div style="margin-left:6px"><div class="h" style="font-size:12px">海港之夜 · S0（示意）</div><div style="font-size:11px;color:#3f7a2a;font-weight:800">12/12 已集齐 ✓</div></div></div>
        <div style="flex:1;display:flex;align-items:center;gap:8px;background:#e2cfa6;border:2px dashed #b08c58;border-radius:10px;padding:6px 10px">
          <div style="width:34px">{locked("hopkins","c","")}</div><div><div class="h" style="font-size:12px">S2 · 下期预告</div><div class="dim">1 月上线</div></div></div>
      </div>
      <div class="h" style="margin:12px 2px 6px;font-size:14px">本期集卡积分榜 <span class="dim">（跨服组 · 开 1 张按稀有度计分，重复也算）</span></div>
      <div class="panel" style="display:flex;align-items:center;gap:10px">
        <div style="display:flex;gap:4px">{''.join(f'<div style="width:34px">{locked("tiamat","sp","")}</div>' for _ in range(3))}</div>
        <div style="flex:1;font-size:11.5px;line-height:1.6">我的积分 <b style="color:#ffd66a">214</b> · 第 <b>37</b> 名<br>TOP20 线 980 · TOP3 线 2,460<br><span style="opacity:.75">1~3 名得 TOP3 特卡，4~20 名得 TOP20 特卡</span></div>
        <div class="btn s">榜单</div>
      </div>
    </div>""" + badge(1, 506, 120) + badge(2, 506, 192) + badge(3, 506, 334) + badge(4, 506, 424) + badge(5, 270, 488) + badge(6, 506, 634) + badge(7, 506, 726)


def screen2():
    def owned(f, w):
        r = CARDS[f][2]
        d = DUP.get(f)
        dup = f'<span class="dupe">重复 ×{d} 已回收</span>' if d else ""
        return f'<div style="width:{w}px;position:relative">{card(f, r)}{dup}<div style="font-size:10px;font-weight:800;text-align:center;margin-top:2px">{CARDS[f][1]}</div></div>'
    def miss(f, w):
        r = CARDS[f][2]
        return f'<div style="width:{w}px">{locked(f, r, HOW[r])}<div style="font-size:10px;font-weight:800;text-align:center;margin-top:2px;color:#9a7a52">{CARDS[f][1]}</div></div>'
    def cell(f, w):
        return owned(f, w) if f in OWNED else miss(f, w)
    leg = "".join(cell(f, 96) for f in ("tiamat", "celeste"))
    leg = leg.replace('class="cd l "', 'class="cd l sm"')
    sp = "".join(f'<div style="width:58px">{locked("tiamat", "sp", how)}<div style="font-size:9px;text-align:center;font-weight:800">{n}</div></div>'
                 for n, how in [("TOP3", "跨服榜<br>1~3 名"), ("TOP20", "跨服榜<br>4~20 名"), ("抽奖", "珍藏/至尊盒<br>极低概率")])
    rare = "".join(cell(f, 112) for f in ("elina", "crystal", "liuliu", "marina"))
    com = "".join(cell(f, 76) for f in ("samira", "amina", "elysia", "frost", "hopkins", "cleopatra"))
    sec = lambda r, txt: f'<div style="margin:8px 0 4px;font-size:12px;font-weight:800">{rtag(r)} {txt}</div>'
    return f"""
    <div style="position:absolute;left:16px;right:16px;top:124px">
      <div style="display:flex;align-items:center;justify-content:space-between">
        <div><span class="h" style="font-size:17px">◀ 雪夜童话 · S1</span> <span class="dim">剩余 12 天</span></div>
        <div class="dim">收录 <b style="color:#5a3a1e;font-size:15px">9/12</b> · 回收分 <b style="color:#3f7a2a">86</b> <span class="btn s" style="padding:2px 8px;font-size:11px">兑换</span></div>
      </div>
      <div class="mile3" style="margin-top:6px">
        <div><b>集齐普通 5/6</b>全兵种 +1%<div class="pb"><i style="width:83%"></i></div></div>
        <div><b>集齐稀有 3/4</b>全兵种 +1.5%<div class="pb"><i style="width:75%"></i></div></div>
        <div><b>全套 9/12</b>+4.4% + 称号<div class="pb"><i style="width:75%"></i></div></div>
      </div>
      <div style="display:flex;gap:14px">
        <div>{sec('l', '传说 1/2 · +10%')}<div style="display:flex;gap:8px">{leg}</div></div>
        <div>{sec('sp', '特卡 0/3 · 外观')}<div style="display:flex;gap:6px">{sp}</div></div>
      </div>
      {sec('r', '稀有 3/4 · +6%')}<div style="display:flex;gap:8px">{rare}</div>
      {sec('c', '普通 5/6 · +4%')}<div style="display:flex;gap:6px">{com}</div>
      <div style="display:flex;align-items:center;gap:10px;margin-top:10px;background:#f8edd2;border:2px solid #d6b47a;border-radius:10px;padding:8px 10px">
        <div style="flex:1;font-size:11.5px;line-height:1.6"><b>还差 3 张</b>：缺传说 → 珍藏盒（传说 20%）/ 至尊盒（必出）；缺稀有、普通 → 典藏礼盒 / 补给包<br><span class="dim">重复卡开到时就自动转回收分，格子上只记「已回收几张」；兑换走右上角弹窗，不单开一屏</span></div>
        <div class="btn g">去开包</div></div>
    </div>""" + badge(1, 506, 150) + badge(2, 14, 236) + badge(3, 230, 222) + badge(4, 506, 410) + badge(5, 14, 860) + badge(6, 506, 800)


def screen3():
    return f"""
    <div style="position:absolute;inset:0;background:radial-gradient(circle at 50% 30%,#4a2b14,#1c0f06 70%)"></div>
    <div style="position:absolute;left:0;right:0;top:0;height:58px;background:linear-gradient(#3b2414,#2a170a);color:#f6e3b8;font:800 20px/58px sans-serif;padding-left:16px;border-bottom:2px solid #c9a46a">◀ 提亚马特 {rtag('l')} <span style="font-size:12px;font-weight:400;opacity:.75">雪夜童话 · S1</span></div>
    <div style="position:absolute;left:125px;top:76px;width:290px">{card("tiamat", "l")}</div>
    <div style="position:absolute;left:115px;top:66px;width:310px;height:456px;border:2px dashed rgba(120,220,255,.85);border-radius:12px"></div>
    <div style="position:absolute;left:250px;top:530px;font-size:10px;color:#9fe4ff;background:rgba(0,40,60,.75);padding:2px 6px;border-radius:4px">倾斜手机：深度视差 + Prizm 棱镜光（稀有起都会动）</div>
    <div style="position:absolute;left:22px;right:22px;top:560px;color:#f6e3b8">
      <div style="display:flex;justify-content:space-between;align-items:flex-end">
        <div><div style="font:800 15px Consolas,monospace;color:#ffd66a">No.0213</div><div style="font-size:11px;opacity:.8">全服第 213 张「提亚马特 · 传说」 · 2026.12.24 收录</div></div>
        <div style="text-align:right"><div style="font-size:11px;opacity:.8">猎人攻击（固定）</div><div style="font:800 22px sans-serif;color:#8fe36a">+10%</div><div style="font-size:10px;opacity:.7">战力 4,000</div></div>
      </div>
      <div style="margin-top:10px;display:flex;flex-wrap:wrap;gap:6px;font-size:11px">
        <span style="border:1px solid #c9a46a;border-radius:10px;padding:2px 8px">Prizm 棱镜</span><span style="border:1px solid #c9a46a;border-radius:10px;padding:2px 8px">烫金箔边</span>
        <span style="border:1px solid #c9a46a;border-radius:10px;padding:2px 8px">首发钢印 2026.12 · 1ST</span><span style="border:1px solid #9fe4ff;color:#9fe4ff;border-radius:10px;padding:2px 8px">深度视差</span></div>
      <div style="margin-top:10px;background:rgba(30,16,6,.7);border:1px solid #8a6a3a;border-radius:10px;padding:8px 12px;font-size:12px;line-height:1.7">
        <div>重复 <b>1</b> 张 · 已自动回收 <b style="color:#9fe3a0">+15 回收分</b></div>
        <div>本套还差 <b>3</b> 张 · 集齐全套再得全兵种 <b>+4.4%</b></div></div>
      <div style="display:flex;gap:8px;margin-top:14px;justify-content:center">
        <div class="btn s">回忆 1</div><div class="btn s">动态卡面</div><div class="btn g s">展示到主页</div><div class="btn g s">分享</div></div>
      <div style="margin-top:14px;font-size:11px;opacity:.85">在本套里的位置（左右滑切换卡）</div>
      <div style="display:flex;gap:4px;margin-top:5px">{''.join(f'<div style="width:36px;{"outline:2px solid #ffd66a;outline-offset:1px;border-radius:6px" if f=="tiamat" else ""}">{card(f, CARDS[f][2], "sm") if f in OWNED else locked(f, CARDS[f][2], "")}</div>' for f in CARDS)}</div>
    </div>""" + badge(1, 100, 66) + badge(2, 6, 556) + badge(3, 506, 624) + badge(4, 506, 660) + badge(5, 506, 726) + badge(6, 506, 768)


def screen4():
    flips = [("samira", "c", "+1 回收分", "#9fe3a0", 74, 18), ("liuliu", "r", "+4 回收分", "#9fe3a0", 84, 6), ("celeste", "l", "NEW 收录", "#ffd66a", 132, 0),
             ("marina", "r", "NEW 收录", "#ffd66a", 84, 6), ("amina", "c", "+1 回收分", "#9fe3a0", 74, 18)]
    row = ""
    for f, r, lab, col, w, dy in flips:
        glow = {"c": "", "r": "box-shadow:0 0 18px rgba(200,220,255,.8)", "l": "box-shadow:0 0 40px rgba(255,200,90,.95)"}[r]
        row += (f'<div style="width:{w}px;margin-top:{dy}px;text-align:center"><div style="border-radius:8px;{glow}">{card(f, r)}</div>'
                f'<div style="font:800 11px sans-serif;color:{col};margin-top:4px">{lab}</div><div style="margin-top:2px">{rtag(r)}</div></div>')
    return f"""
    <div style="position:absolute;inset:0;background:radial-gradient(circle at 50% 36%,#7a4a18 0%,#2a1608 45%,#0c0603 80%)"></div>
    <div style="position:absolute;left:50%;top:300px;width:900px;height:900px;margin:-450px 0 0 -450px;background:repeating-conic-gradient(rgba(255,220,140,.13) 0 8deg,transparent 8deg 20deg);border-radius:50%"></div>
    <div style="position:absolute;left:0;right:0;top:50px;text-align:center;font:900 32px sans-serif;color:#ffe08a;text-shadow:0 3px 0 #8a4a10,0 0 18px rgba(255,190,80,.8)">开包结果</div>
    <div style="position:absolute;left:0;right:0;top:92px;text-align:center;color:#f6e3b8;font-size:12px">典藏礼盒 ×5 · 依次翻开（稀有度越高演出越强）</div>
    <div style="position:absolute;left:14px;right:14px;top:150px;display:flex;gap:8px;justify-content:center;align-items:flex-start">{row}</div>
    <div style="position:absolute;left:236px;top:128px;font:800 10px sans-serif;color:#fff;background:#e02424;padding:2px 6px;border-radius:4px">传说！</div>
    <div style="position:absolute;left:28px;right:28px;top:440px;color:#f6e3b8;font-size:13px;line-height:1.9;background:rgba(30,16,6,.75);border:1px solid #c9a46a;border-radius:10px;padding:8px 14px">
      <div style="font-weight:800;color:#ffd66a">本次汇总</div>
      <div>新收录 <b style="color:#ffd66a">2 张</b>：星璃 {rtag('l')} · 玛丽娜 {rtag('r')}</div>
      <div>重复 <b>3 张</b> → 回收分 <b style="color:#9fe3a0">+6</b>（余额 86 → 92）</div>
      <div>雪夜童话：<b>9/12 → 11/12</b> · 集齐稀有 <b style="color:#8fe36a">达成！全兵种 +1.5%</b></div>
      <div style="border-top:1px dashed #8a6a3a;margin-top:4px;padding-top:4px">只差 <b>霍普金斯</b>（普通）就集齐全套</div>
    </div>
    <div style="position:absolute;left:28px;right:28px;top:640px;color:#d8c39a;font-size:11.5px;line-height:1.7;background:rgba(30,16,6,.5);border-radius:10px;padding:6px 12px">
      演出分级：<b>普通</b> 直接翻面 · <b>稀有</b> 银光扫过 · <b>传说</b> 金光柱 + 卡面视差轻晃 2 秒 · <b>特卡</b> 专属卡背 → 外圈流光一圈 → 翻面 → 铭牌砸下（全屏）</div>
    <div style="position:absolute;left:28px;right:28px;top:712px;color:#f6e3b8;font-size:12px;background:rgba(30,16,6,.6);border:1px solid #8a6a3a;border-radius:10px;padding:6px 12px">集卡积分 <b style="color:#ffd66a">+32</b> → 本期第 <b>37</b> 名（距 TOP20 线还差 766 分）</div>
    <div style="position:absolute;left:0;right:0;top:790px;display:flex;gap:14px;justify-content:center"><div class="btn">再开 5 个</div><div class="btn g">去系列页</div></div>
    <div style="position:absolute;left:0;right:0;top:850px;text-align:center;color:#a88a5a;font-size:11px">连开时可点「跳过」直接看汇总；传说 / 特卡演出不可跳过首次</div>
    """ + badge(1, 14, 150) + badge(2, 506, 136) + badge(3, 506, 436) + badge(4, 506, 636) + badge(5, 506, 708)


def screen5():
    rows = [
        ("bx1", "补给卡包", "RETAIL", [("oc", 70), ("or", 25), ("ol", 5)], "普通 70 · 稀有 25 · 传说 5", "保底：无 · 特卡：不判定", "持有 ×3", "回收 10 分", True),
        ("bx2", "典藏礼盒", "BLASTER", [("oc", 55), ("or", 42), ("ol", 3)], "普通 55 · 稀有 42 · 传说 3", "保底：无 · 特卡：不判定", "持有 ×1", "$4.99 / 回收 40 分", True),
        ("bx3", "珍藏盒", "HOBBY", [("or", 80), ("ol", 20)], "稀有 80 · 传说 20", "保底：必出稀有以上 · 抽奖特卡 1/10,000", "", "$19.99", False),
        ("bx4", "至尊盒", "FLAWLESS", [("ol", 100)], "传说 100%（传说齐了改出缺的卡）", "抽奖特卡 1/1,000 · 每期限购 5", "", "$99.99", False),
    ]
    html = ""
    for cls, name, en, odds, otxt, guar, hold, price, exch in rows:
        bar = "".join(f'<i class="{c}" style="width:{w}%"></i>' for c, w in odds)
        ex = '<span style="color:#3f7a2a;font-weight:800">✓ 回收分够换</span>' if exch else '<span class="dim">只能购买</span>'
        html += f"""<div style="display:flex;gap:10px;align-items:center;background:#f8edd2;border:2px solid #d6b47a;border-radius:12px;padding:8px 10px;margin-bottom:8px">
          <div class="boxart {cls}" style="width:84px;height:84px;flex-shrink:0">{name}<br>{en}</div>
          <div style="flex:1;font-size:11px;line-height:1.45"><div class="h" style="font-size:15px">{name} <span class="dim">{hold}</span></div>
            <div class="odds">{bar}</div><div>{otxt}</div><div style="font-weight:800">{guar}</div><div>{ex}</div></div>
          <div style="width:96px;text-align:center"><div style="font:800 13px sans-serif;margin-bottom:4px">{price}</div><div class="btn g s" style="display:block">开 1 个</div><div class="btn s" style="display:block;margin-top:4px">开 10 个</div></div></div>"""
    return f"""
    <div style="position:absolute;left:16px;right:16px;top:126px">
      <div style="display:flex;justify-content:space-between;align-items:center"><span class="h" style="font-size:18px">◀ 开卡包 · 雪夜童话 S1</span><span class="dim">每个盒子开 1 张</span></div>
      <div class="panel" style="display:flex;align-items:center;justify-content:space-between;margin:8px 0">
        <div><div style="font-size:11px;opacity:.8">回收分</div><div style="font:800 22px sans-serif;color:#9fe3a0">86</div></div>
        <div style="font-size:12px;line-height:1.6">够换 <b>补给包 ×8</b>（10 分/个）<br>或 <b>典藏礼盒 ×2</b>（40 分/个）</div><div class="btn s">兑换</div></div>
      {html}
      <div class="panel" style="display:flex;align-items:center;gap:10px;margin-top:2px">
        <div style="display:flex;gap:4px">{''.join(f'<div style="width:34px">{card("tiamat","sp","sm")}</div>' for _ in range(1))}</div>
        <div style="flex:1;font-size:11.5px;line-height:1.55"><b style="color:#ffd66a">抽奖特卡</b>：只在珍藏盒 / 至尊盒里额外判定，中了多送 1 张，不顶掉本次的卡<br>回收分换不到这两种盒 ⇒ 回收永远刷不出特卡</div></div>
      <div class="dim" style="text-align:center;margin-top:8px">重复卡自动转回收分：普 1 · 稀 4 · 传 15 · 特卡 100 · <u>概率公示</u></div>
    </div>""" + badge(1, 506, 158) + badge(2, 6, 230) + badge(3, 6, 346) + badge(4, 6, 576) + badge(5, 506, 690)


SCREENS = [("1", "收藏总览", screen1, True), ("2", "系列页", screen2, True), ("3", "单卡详情", screen3, False),
           ("4", "开包结果弹窗", screen4, False), ("5", "开卡包_抽卡道具", screen5, True)]


def main():
    top, bot, cream = build_chrome()
    fc = faces()
    parts = []
    for n, name, fn, chrome in SCREENS:
        body = fn()
        if chrome:
            body = f'<img class="top" src="{top}"><div class="paper"></div>' + body + f'<img class="bot" src="{bot}">'
        parts.append(f'<div class="scr" id="s{n}">{body}</div>')
    html = f'<!doctype html><html><head><meta charset="utf-8"><style>:root{{--cream:rgb{cream}}}{CSS}</style></head><body>{"".join(parts)}</body></html>'
    for k, v in fc.items():
        html = html.replace("{{" + k + "}}", v)
    mock = os.path.join(OUT, "_mock_screens.html")
    open(mock, "w", encoding="utf-8").write(html)
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome")
        pg = b.new_page(viewport={"width": 3000, "height": 1100}, device_scale_factor=2)
        pg.goto("file:///" + mock.replace("\\", "/"))
        pg.wait_for_timeout(800)
        for n, name, fn, chrome in SCREENS:
            path = os.path.join(OUT, f"效果图_{n}_{name}.png")
            pg.locator(f"#s{n}").screenshot(path=path)
            print("saved", path)
        b.close()


if __name__ == "__main__":
    main()
