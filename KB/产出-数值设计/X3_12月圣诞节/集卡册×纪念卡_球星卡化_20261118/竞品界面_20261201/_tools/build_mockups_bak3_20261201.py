# -*- coding: utf-8 -*-
"""X3 球星卡（收藏卡）界面效果图 4 屏 —— 离线 HTML/CSS 拼图 + Playwright 截图。
- 顶栏/底栏 = 现役「酒馆回忆 > 纪念卡册」实机截图切片（Unity实机_20261109/纪念卡16语_cn.png），页签文字用 PIL 重写。
- 卡面 = 现役纪念卡真卡面 MemorialCardUpgrade/*face1.png（只读），档位效果 = v7 同款 CSS（折光/编号/钢印签名/1-1 彩虹框）。
- 不碰共享 Unity、不改代码仓。
用法：python -X utf8 build_mockups.py   → ../效果图_0X_*.png + ../_mock_screens.html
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
    for k, (p, _) in FACES.items():
        im = Image.open(os.path.join(FACE_DIR, p)).convert("RGB").resize((340, 512), Image.LANCZOS)
        out[k] = uri(im, "WEBP", 84)
    return out


TIER = {"t1": ("T1 普卡", "#8aa9c8"), "t2": ("T2 折光", "#c86bff"), "t3": ("T3 编号", "#f0a64a"),
        "t4": ("T4 签名", "#ff6a3d"), "t5": ("T5 1/1", "#ff3c6e")}
SER = {"t3": "No.017", "t4": "No.003", "t5": "1 / 1"}


def card(face, tier, cls="", serial=None):
    s = serial if serial is not None else SER.get(tier, "")
    return (f'<div class="cd {tier} {cls}"><img src="{{{{{face}}}}}"><i class="foil"></i><i class="glare"></i>'
            f'<b class="ser">{s}</b><b class="first">2026.12 · 1ST</b>'
            f'<span class="sig"><em>SIGNED FOR</em>Captain Lin</span></div>')


def pips(tier):
    n = {"t1": 1, "t2": 2, "t3": 3, "t4": 4, "t5": 5, "0": 0}[tier]
    return '<div class="pips">' + "".join(f'<i class="{"on" if i < n else ""} p{i+1}"></i>' for i in range(5)) + "</div>"


def badge(n, x, y):
    return f'<b class="bd" style="left:{x}px;top:{y}px">{n}</b>'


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
.cd .foil{inset:0;opacity:0;mix-blend-mode:color-dodge;background:linear-gradient(115deg,transparent 18%,rgba(255,80,160,.55) 30%,rgba(255,220,80,.5) 40%,rgba(80,240,255,.55) 52%,rgba(170,110,255,.5) 64%,transparent 78%)}
.cd .glare{inset:0;opacity:0;background:linear-gradient(125deg,transparent 35%,rgba(255,255,255,.55) 45%,transparent 55%)}
.cd .ser{left:6%;top:4.5%;font:800 11px Consolas,monospace;color:#ffe8a6;background:linear-gradient(135deg,rgba(38,20,10,.92),rgba(96,50,16,.92));border:1px solid #e9b75c;border-radius:4px;padding:1px 5px;display:none;text-shadow:0 1px 2px #000}
.cd .first{right:6%;top:4.5%;font:800 8px sans-serif;color:#1a1007;background:linear-gradient(135deg,#ffd778,#f29d38);padding:2px 4px;border-radius:4px;display:none}
.cd .sig{left:8%;right:8%;bottom:6%;text-align:center;background:linear-gradient(90deg,transparent,rgba(20,10,4,.72),transparent);color:#ffe2a0;font:20px "Segoe Script",cursive;display:none;line-height:1.1;padding:2px 0}
.cd .sig em{display:block;font:700 6px sans-serif;letter-spacing:2px;color:#e8c88a;font-style:normal}
.cd.t2 .foil,.cd.t3 .foil,.cd.t4 .foil,.cd.t5 .foil{opacity:.55}
.cd.t2 .glare,.cd.t3 .glare,.cd.t4 .glare,.cd.t5 .glare{opacity:.7}
.cd.t3 .ser,.cd.t4 .ser,.cd.t5 .ser{display:block}
.cd.t4 .first,.cd.t5 .first,.cd.t4 .sig,.cd.t5 .sig{display:block}
.cd.t2,.cd.t3{box-shadow:0 0 0 2px #f4cf82,0 4px 12px rgba(244,195,95,.55)}
.cd.t4{box-shadow:0 0 0 3px #ff7a52,0 0 14px rgba(255,120,60,.7)}
.cd.t5{box-shadow:0 0 0 3px #fff,0 0 0 6px transparent;outline:4px solid;outline-color:#ff3c6e;border-image:none}
.cd.t5::after{content:"";position:absolute;inset:0;border-radius:7px;padding:4px;background:conic-gradient(#ff3c6e,#ffd741,#41ffc3,#41afff,#c350ff,#ff3c6e);-webkit-mask:linear-gradient(#000 0 0) content-box,linear-gradient(#000 0 0);-webkit-mask-composite:xor;mask-composite:exclude}
.cd.t5 .ser{background:linear-gradient(95deg,#ff708c,#ffda75,#69ffd8,#7db9ff);color:#160c05;border:none;text-shadow:none}
.cd.off img{filter:grayscale(1) brightness(.28) contrast(1.2)}
.cd.off .foil,.cd.off .glare,.cd.off .ser,.cd.off .first,.cd.off .sig{display:none}
.cd .offtxt{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;color:#f3e2bd;font-size:12px;text-align:center;padding:8px;line-height:1.5}
.cd .offtxt b{position:static;display:block;font-size:22px;color:#c9a46a;margin-bottom:6px}
.pips{display:flex;gap:4px;justify-content:center;margin-top:4px}
.pips i{width:10px;height:10px;transform:rotate(45deg);background:#cdb58a;border:1px solid #a88757}
.pips i.on.p1{background:#8aa9c8}.pips i.on.p2{background:#c86bff}.pips i.on.p3{background:#f0a64a}.pips i.on.p4{background:#ff6a3d}.pips i.on.p5{background:conic-gradient(#ff3c6e,#ffd741,#41ffc3,#41afff,#c350ff)}
.tg{display:inline-block;font:700 11px sans-serif;color:#fff;border-radius:9px;padding:1px 7px;text-shadow:0 1px 1px rgba(0,0,0,.5)}
.bd{position:absolute;z-index:20;width:24px;height:24px;border-radius:50%;background:#e02424;color:#fff;font:800 14px/22px sans-serif;text-align:center;border:2px solid #fff;box-shadow:0 2px 5px rgba(0,0,0,.5)}
.h{font-weight:800;color:#5a3a1e}
.dim{color:#9a7a52;font-size:11px}
.btn{display:inline-block;background:linear-gradient(#f9d977,#e3a536);border:2px solid #8a5a20;border-radius:10px;color:#4a2a0c;font-weight:800;font-size:15px;padding:7px 16px;box-shadow:0 3px 0 #6a4214}
.btn.g{background:linear-gradient(#8fd36a,#4f9c32);color:#fff;border-color:#2f6a1a;box-shadow:0 3px 0 #2a5a14;text-shadow:0 1px 1px #224}
.btn.gray{background:linear-gradient(#ddd,#aaa);color:#555;border-color:#777;box-shadow:0 3px 0 #666}
.mile{display:flex;align-items:center;position:relative;height:46px}
.mile .line{position:absolute;left:18px;right:18px;top:19px;height:6px;background:#cdb58a;border-radius:3px}
.mile .fill{position:absolute;left:18px;top:19px;height:6px;background:linear-gradient(90deg,#8aa9c8,#c86bff);border-radius:3px}
.mile .nd{position:relative;flex:1;text-align:center;font-size:10px;color:#7a5a32;line-height:1.25}
.mile .nd i{display:block;margin:12px auto 3px;width:20px;height:20px;transform:rotate(45deg);background:#efe0bd;border:2px solid #a88757}
.mile .nd.ok i{background:#f4c95a;border-color:#8a5a20}
.mile .nd.cur i{box-shadow:0 0 0 3px #ff6a3d}
"""


def screen1():
    rows = f"""
    <div style="position:absolute;left:18px;right:18px;top:128px">
      <div style="display:flex;justify-content:space-between;align-items:center;background:#5a3a1e;color:#f6e3b8;border-radius:8px;padding:8px 12px">
        <div><div style="font-size:11px;opacity:.8">已收藏</div><div style="font:800 20px sans-serif">5<span style="font-size:12px">/6 张</span></div></div>
        <div><div style="font-size:11px;opacity:.8">最高档</div><div style="font:800 20px sans-serif;color:#ff8a5c">T4</div></div>
        <div><div style="font-size:11px;opacity:.8">系列加成</div><div style="font:800 16px sans-serif">全兵种 +0%</div></div>
        <div class="btn" style="font-size:12px;padding:4px 10px">展示柜</div>
      </div>
      <div class="h" style="margin:12px 2px 6px;font-size:15px">本期系列</div>
      <div style="position:relative;height:150px;border-radius:10px;overflow:hidden;border:3px solid #c9a46a;background:#2a160a">
        <div style="position:absolute;right:-6px;top:10px;display:flex;gap:0">
          {''.join(f'<div style="width:78px;margin-left:-22px;transform:rotate({r}deg) translateY({abs(r)}px)">{card(f, t)}</div>' for f, t, r in [("celeste","t2",-10),("crystal","t3",-4),("tiamat","t4",3),("elina","t3",9)])}
        </div>
        <div style="position:absolute;left:12px;top:10px;color:#ffe9b8">
          <div style="font:800 21px sans-serif;text-shadow:0 2px 3px #000">雪夜童话 · S1</div>
          <div style="font-size:11px;opacity:.85">圣诞系列 · 6 张 · 剩余 12 天</div>
          <div style="margin-top:12px;font-size:12px">进度 <b style="font-size:18px;color:#ffd66a">5/6</b></div>
          <div style="width:160px;height:8px;background:#5b3a20;border-radius:4px;margin-top:4px"><div style="width:83%;height:8px;background:linear-gradient(90deg,#f9d977,#e3a536);border-radius:4px"></div></div>
          <div style="font-size:11px;margin-top:6px;color:#ffb38a">差 1 张集齐 · 阿米娜</div>
        </div>
      </div>
      <div style="background:#f8edd2;border:2px solid #d6b47a;border-top:none;border-radius:0 0 10px 10px;padding:4px 10px 6px">
        <div class="dim" style="margin-top:2px">系列档 = 6 张里最低的那张（木桶）</div>
        <div class="mile"><div class="line"></div><div class="fill" style="width:0"></div>
          <div class="nd cur"><i></i>集齐<br><b>称号</b></div>
          <div class="nd"><i></i>全 ≥T2<br><b>全兵种+1%</b></div>
          <div class="nd"><i></i>全 ≥T3<br><b>+2%</b></div>
          <div class="nd"><i></i>全 ≥T4<br><b>+4%</b></div>
        </div>
      </div>
      <div class="h" style="margin:14px 2px 6px;font-size:15px">下期预告</div>
      <div style="position:relative;height:96px;border-radius:10px;overflow:hidden;border:2px dashed #b08c58;background:#e2cfa6;display:flex;align-items:center;gap:8px;padding:0 10px">
        {''.join(f'<div style="width:48px">{card(f, "t1", "off")}</div>' for f in ("hopkins","cleopatra","marina"))}
        <div style="margin-left:8px"><div class="h">S2 · 待定</div><div class="dim">往期系列保留在这里，不下架（集齐还能继续拿加成）</div></div>
      </div>
      <div style="display:flex;gap:10px;justify-content:center;margin-top:16px">
        <div class="btn g">开卡盒</div><div class="btn">回收分兑换</div>
      </div>
      <div class="dim" style="text-align:center;margin-top:6px">（两个按钮的获取规则属于下一阶段，这里只占位）</div>
    </div>"""
    b = badge(1, 12, 222) + badge(2, 22, 432) + badge(3, 22, 520) + badge(4, 470, 128) + badge(5, 470, 900)
    return rows + b


SERIES = [("tiamat", "t4"), ("elina", "t3"), ("crystal", "t3"), ("celeste", "t2"), ("samira", "t1"), ("amina", "0")]


def screen2():
    cells = []
    for f, t in SERIES:
        name = FACES[f][1]
        if t == "0":
            c = card(f, "t1", "off").replace("</div>", '<span class="offtxt"><b>?</b>未获得<br>圣诞卡盒 · 回收分兑换</span></div>', 1)
            tg = '<span class="tg" style="background:#9a8a70">未获得</span>'
        else:
            c = card(f, t)
            tg = f'<span class="tg" style="background:{TIER[t][1]}">{TIER[t][0]}</span>'
        cells.append(f'<div style="width:150px;text-align:center">{c}<div style="margin-top:5px;font-weight:800;font-size:13px">{name} {tg}</div>{pips(t)}</div>')
    grid = "".join(cells)
    return f"""
    <div style="position:absolute;left:18px;right:18px;top:126px">
      <div style="display:flex;align-items:center;justify-content:space-between">
        <div><span class="h" style="font-size:18px">◀ 雪夜童话 · S1</span> <span class="dim">剩余 12 天</span></div>
        <div class="dim">已获得 <b style="color:#5a3a1e;font-size:15px">5/6</b></div>
      </div>
      <div style="display:flex;flex-wrap:wrap;gap:12px 13px;margin-top:10px">{grid}</div>
      <div style="margin-top:12px;background:#5a3a1e;border-radius:10px;padding:8px 12px;color:#f6e3b8">
        <div style="display:flex;justify-content:space-between;align-items:center"><b>系列加成</b><span style="font-size:11px">当前系列档：<b style="color:#ffb38a">未集齐</b></span></div>
        <div style="display:flex;gap:6px;margin-top:6px;font-size:11px">
          <div style="flex:1;background:#3e2614;border-radius:6px;padding:5px;border:1px solid #ffd66a">集齐 6 张<br><b style="color:#ffd66a">称号「雪夜收藏家」</b><br><span style="color:#ffb38a">差：阿米娜</span></div>
          <div style="flex:1;background:#3e2614;border-radius:6px;padding:5px;opacity:.8">全 ≥T2<br><b>全兵种 +1%</b><br>差 2 张</div>
          <div style="flex:1;background:#3e2614;border-radius:6px;padding:5px;opacity:.7">全 ≥T3<br><b>+2%（累计）</b><br>差 4 张</div>
          <div style="flex:1;background:#3e2614;border-radius:6px;padding:5px;opacity:.6">全 ≥T4<br><b>+4%（累计）</b><br>差 5 张</div>
        </div>
      </div>
    </div>""" + badge(1, 20, 160) + badge(2, 168, 160) + badge(3, 340, 430) + badge(4, 70, 422) + badge(5, 24, 740)


def screen3():
    ladder = ""
    for t in ("t1", "t2", "t3", "t4", "t5"):
        st = "✓" if t in ("t1", "t2", "t3") else ("当前" if t == "t4" else "榜前三")
        col = "#4f9c32" if st == "✓" else ("#ff6a3d" if st == "当前" else "#9a8a70")
        cls = "off" if t == "t5" else ""
        ladder += (f'<div style="width:84px;text-align:center">{card("tiamat", t, cls)}'
                   f'<div style="font-size:11px;font-weight:800;margin-top:3px">{TIER[t][0]}</div>'
                   f'<div style="font-size:10px;color:{col};font-weight:800">{st}</div></div>')
    return f"""
    <div style="position:absolute;inset:0;background:radial-gradient(circle at 50% 30%,#4a2b14,#1c0f06 70%)"></div>
    <div style="position:absolute;left:0;right:0;top:0;height:58px;background:linear-gradient(#3b2414,#2a170a);color:#f6e3b8;font:800 20px/58px sans-serif;padding-left:16px;border-bottom:2px solid #c9a46a">◀ 提亚马特 <span class="tg" style="background:#ff6a3d;font-size:13px;vertical-align:middle">T4 签名</span></div>
    <div style="position:absolute;left:135px;top:78px;width:270px">{card("tiamat", "t4", "big")}</div>
    <div style="position:absolute;left:125px;top:68px;width:290px;height:426px;border:2px dashed rgba(120,220,255,.85);border-radius:12px"></div>
    <div style="position:absolute;left:300px;top:52px;font-size:10px;color:#9fe4ff;background:rgba(0,40,60,.75);padding:2px 6px;border-radius:4px">预留：深度视差（倾斜手机看层次，另案）</div>
    <div style="position:absolute;left:24px;right:24px;top:500px;color:#f6e3b8">
      <div style="display:flex;justify-content:space-between;align-items:flex-end">
        <div><div style="font:800 13px Consolas,monospace;color:#ffd66a">No.003 · 全球第 3 张 T4</div><div style="font-size:11px;opacity:.8">签名 Captain Lin · 2026.12.24 获得</div></div>
        <div style="text-align:right"><div style="font-size:11px;opacity:.8">单兵种攻击</div><div style="font:800 20px sans-serif;color:#8fe36a">+10%</div><div style="font-size:10px;opacity:.7">战力 4,000 · 下一档 T5 +12%</div></div>
      </div>
      <div style="margin-top:10px;font-size:12px;font-weight:800">档位阶梯 <span style="font-weight:400;opacity:.7;font-size:11px">（只算最高档；拿到同档或更低档 → 转回收分）</span></div>
      <div style="display:flex;gap:7px;margin-top:6px;justify-content:space-between">{ladder}</div>
      <div style="display:flex;gap:8px;margin-top:12px;justify-content:center">
        <div class="btn" style="font-size:13px;padding:5px 10px">回忆 1</div>
        <div class="btn" style="font-size:13px;padding:5px 10px">第二卡面</div>
        <div class="btn" style="font-size:13px;padding:5px 10px">动态卡面</div>
        <div class="btn g" style="font-size:13px;padding:5px 10px">展示/分享</div>
      </div>
    </div>""" + badge(1, 112, 70) + badge(2, 24, 492) + badge(3, 24, 640) + badge(4, 84, 752) + badge(5, 468, 744)


def screen4():
    return f"""
    <div style="position:absolute;inset:0;background:radial-gradient(circle at 50% 42%,#7a4a18 0%,#2a1608 45%,#0c0603 80%)"></div>
    <div style="position:absolute;left:50%;top:400px;width:900px;height:900px;margin:-450px 0 0 -450px;background:repeating-conic-gradient(rgba(255,220,140,.13) 0 8deg,transparent 8deg 20deg);border-radius:50%"></div>
    <div style="position:absolute;left:0;right:0;top:56px;text-align:center;font:900 38px sans-serif;color:#ffe08a;text-shadow:0 3px 0 #8a4a10,0 0 18px rgba(255,190,80,.8)">升 档 ！</div>
    <div style="position:absolute;left:0;right:0;top:110px;text-align:center"><span class="tg" style="background:#c86bff;font-size:14px;padding:3px 10px">T2 折光</span><span style="color:#ffe08a;font:800 20px sans-serif;margin:0 10px">➜</span><span class="tg" style="background:#f0a64a;font-size:14px;padding:3px 10px">T3 编号</span></div>
    <div style="position:absolute;left:150px;top:150px;width:240px">{card("elina", "t3")}</div>
    <div style="position:absolute;left:162px;top:150px;font:800 10px sans-serif;color:#fff;background:#e02424;padding:2px 6px;border-radius:4px;transform:translateY(-14px)">NEW 档位</div>
    <div style="position:absolute;left:40px;right:40px;top:528px;color:#f6e3b8;font-size:13px;line-height:1.9;background:rgba(30,16,6,.7);border:1px solid #c9a46a;border-radius:10px;padding:8px 14px">
      <div>新增：<b style="color:#ffd66a">烫金全球编号 No.017</b></div>
      <div>属性：单兵种攻击 <b>+4%</b> ➜ <b style="color:#8fe36a">+7%</b></div>
      <div>解锁：<b>回忆 1</b> · <b>第二卡面</b></div>
      <div style="border-top:1px dashed #8a6a3a;margin-top:4px;padding-top:4px">雪夜童话 · S1：<b>5/6</b>，全 ≥T2 还差 2 张</div>
    </div>
    <div style="position:absolute;left:40px;right:40px;top:720px;display:flex;align-items:center;gap:10px;background:rgba(30,16,6,.55);border-radius:10px;padding:6px 10px;color:#d8c39a;font-size:12px">
      <div style="width:44px">{card("samira", "t1")}</div><div>重复示例：拿到 <b>萨米拉 T1</b>（已有 T1）<br>→ 自动转为 <b style="color:#ffd66a">回收分 +10</b></div>
    </div>
    <div style="position:absolute;left:0;right:0;top:822px;display:flex;gap:18px;justify-content:center"><div class="btn">确 定</div><div class="btn g">去系列页</div></div>
    """ + badge(1, 130, 104) + badge(2, 120, 150) + badge(3, 20, 528) + badge(4, 20, 720)


SCREENS = [("1", "收藏总览", screen1, True), ("2", "系列页", screen2, True), ("3", "单卡详情", screen3, False), ("4", "获得_升档弹窗", screen4, False)]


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
        pg = b.new_page(viewport={"width": 2400, "height": 1100}, device_scale_factor=2)
        pg.goto("file:///" + mock.replace("\\", "/"))
        pg.wait_for_timeout(800)
        for n, name, fn, chrome in SCREENS:
            path = os.path.join(OUT, f"效果图_{n}_{name}.png")
            pg.locator(f"#s{n}").screenshot(path=path)
            print("saved", path)
        b.close()


if __name__ == "__main__":
    main()
