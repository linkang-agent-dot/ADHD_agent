# -*- coding: utf-8 -*-
"""11 月至尊皮（艾琳娜 / 星璃）审阅页：单文件自包含 HTML（图片 webp、视频压成 540 宽 mp4，全部 base64 内嵌）。
用法: python _build_review_page.py   → 同目录 11月至尊皮_审阅页.html
视频走 data-b64 + 滚到可视区才转 Blob URL（Chrome 对 <video src="data:..."> 不能按范围读，会卡死）。
"""
import base64, io, os, subprocess, sys, html
from PIL import Image

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
B = os.path.dirname(os.path.abspath(__file__))
F = os.path.join(B, "_FINAL_可落库")
T = os.path.join(F, "派生三件"); P = os.path.join(F, "配套件_落库规格")
V = os.path.join(B, "R9_互动", "视频源片")
ROLE = r"C:\x3-project\client\Assets\Res\UI\Spirits\Role\FullLength"
FF = r"C:\x3-project\client\Tools\VideoTools\ffmpeg\ffmpeg.exe"
TMP = os.path.join(os.environ.get("TEMP", "."), "x3_review_tmp"); os.makedirs(TMP, exist_ok=True)


def img(path, maxw=520, q=82):
    im = Image.open(path)
    im = im.convert("RGBA") if im.mode in ("RGBA", "LA", "P") else im.convert("RGB")
    im.thumbnail((maxw, maxw * 3))
    b = io.BytesIO(); im.save(b, "WEBP", quality=q)
    return "data:image/webp;base64," + base64.b64encode(b.getvalue()).decode()


def vid(path, w=540, crf="30"):
    out = os.path.join(TMP, os.path.basename(path) + f".{w}.mp4")
    if not os.path.exists(out) or os.path.getmtime(out) < os.path.getmtime(path):
        # SBS（左彩右 alpha）先合成深灰底再缩
        if "_sbs" in os.path.basename(path).lower() or "entrance_sbs" in os.path.basename(path):
            import cv2
            c = cv2.VideoCapture(path); hw, hh = int(c.get(3)) // 2, int(c.get(4)); c.release()
            vf = "[0]split[x][y];[x]crop=iw/2:ih:0:0[c];[y]crop=iw/2:ih:iw/2:0,format=gray[a];[c][a]alphamerge[fg];color=0x2a2a33:s=%dx%d:r=30[bg];[bg][fg]overlay=shortest=1:format=auto,scale=%d:-2" % (hw, hh, w // 2 + 100)
            subprocess.run([FF, "-v", "error", "-y", "-i", path, "-filter_complex", vf, "-an", "-c:v", "libx264", "-crf", crf, "-preset", "slow", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], check=True)
        else:
            subprocess.run([FF, "-v", "error", "-y", "-i", path, "-vf", f"scale={w}:-2", "-an", "-c:v", "libx264", "-crf", crf, "-preset", "slow", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], check=True)
    return base64.b64encode(open(out, "rb").read()).decode()


def card(src, cap, note="", tag="", w=None, checker=False):
    st = f' style="max-width:{w}px"' if w else ""
    cls = "chk" if checker else ""
    t = f'<span class="tag {tag}">{ {"ok":"✅ 已定","warn":"⚠️ 待定","bad":"🔧 要修"}.get(tag,"") }</span>' if tag else ""
    return f'<figure{st}><div class="pic {cls}"><img loading="lazy" src="{src}"></div><figcaption>{t}<b>{html.escape(cap)}</b>{("<br><span class=n>" + note + "</span>") if note else ""}</figcaption></figure>'


def vcard(path, cap, note="", tag="", w=540):
    if not os.path.exists(path):
        return f'<figure><div class="pic miss">（还在生成）</div><figcaption><b>{html.escape(cap)}</b></figcaption></figure>'
    t = f'<span class="tag {tag}">{ {"ok":"✅ 可用","warn":"⚠️ 待定","bad":"🔧 要修"}.get(tag,"") }</span>' if tag else ""
    return f'<figure class="v"><video muted loop playsinline controls preload="none" data-b64="{vid(path, w)}"></video><figcaption>{t}<b>{html.escape(cap)}</b>{("<br><span class=n>" + note + "</span>") if note else ""}</figcaption></figure>'


H = {
    "艾琳娜": dict(id="47", title="艾琳娜 · 传说「月下猎手」→ 至尊「月神阿尔忒弥斯」", leg="02", sup="03", sid="104703",
                 legf="01_艾琳娜_传说_月下猎手.png", supf="02_艾琳娜_至尊_月神阿尔忒弥斯.png", sbs="03_艾琳娜_至尊_展示SBS_1216x1080.mp4", legsid="104702",
                 cg=[("艾琳娜_宣传CG_v1.mp4", "宣传 CG", "月下林间拉满月光箭 → 射向夜空化星 → 定格", "ok"),
                     ("艾琳娜_获取CG_变身_v2.mp4", "获取 CG · 变身 v2", "v1 的问题已修：木弓化光重组成银色月牙长弓并保持到结尾；变身时约 1 秒侧背身（用户已接受）", "ok")],
                 clubnote={"104702": "传说首帧辫子与手臂间有两处没抠净的白缝，转 SBS 时已逐帧清掉；绿衣服角色用品红幕"},
                 clubfix={"104703_touch_hand_low": ("v2：v1 松弦后箭悬空，已重出", "ok"), "104703_touch_hand_high": ("v2：v1 松弦后箭悬空，已重出", "ok"),
                          "104703_touch_body_high": ("v2：v1 转侧身、月亮缺半，已重出", "ok")},
                 inter=[("drink", "互动 1 · 邀约", "圣泉台阶：抬眼 → 拍空位 → 勾指 → 托腮", "ok"),
                        ("whisper", "互动 2 · 赠送", "银叶林：摘新月发饰 → 握心口 → 递给你（只有一枚）", "ok"),
                        ("intimate", "互动 3 · 脱衣亲密", "白纱亭：卸肩甲护臂 → 脱袍 → 银白蕾丝两件式；⚠️ 末 4 秒推成贴脸特写，鹿角冠顶出画（用户已接受）", "ok")]),
    "星璃": dict(id="44", title="星璃 · 传说「星夜女巫」→ 至尊「魔法女神赫卡忒」", leg="03", sup="04", sid="104404",
                legf="04_星璃_传说_星夜女巫.png", supf="05_星璃_至尊_魔法女神赫卡忒.png", sbs="06_星璃_至尊_展示SBS_1216x1080.mp4", legsid="104403",
                cg=[("星璃_宣传CG_v1.mp4", "宣传 CG", "三岔路口落地 → 钥匙权杖击地起法阵 → 星图连线定格", "ok"),
                    ("星璃_获取CG_变身_v1.mp4", "获取 CG · 变身", "读咒 → 金色符文旋涡 → 帽子化光、换法袍、水晶杖变钥匙权杖 → 定格（用户已过）", "ok")],
                inter=[("drink", "互动 1 · 邀约", "秘法书房：魔典自翻 → 抬眼 → 举杖 → 勾指；⚠️ 中途变出的是新月头金杖，不是她的钥匙权杖（用户已接受）", "ok"),
                       ("whisper", "互动 2 · 赠送", "三岔路口：解金钥匙 → 握心口 → 递给你（腰间不留）", "ok"),
                       ("intimate", "互动 3 · 脱衣亲密", "天文塔卧房：脱法袍 → 黑色蕾丝两件式＋吊袜带；⚠️ 后半段从床沿站起、末段推成近景，月冠顶出画（用户已接受）", "ok")]),
}
CGD = os.path.join(B, "R11_宣传CG"); CLUB = os.path.join(B, "R12_俱乐部")
ACTS = [("idle", "idle 待机"), ("greet", "greet 打招呼"), ("reject", "reject 拒绝"), ("touch_head_low", "摸头 · 低好感"), ("touch_head_high", "摸头 · 高好感"),
        ("touch_hand_low", "摸手 · 低好感"), ("touch_hand_high", "摸手 · 高好感"), ("touch_body_low", "摸身体 · 低好感"), ("touch_body_high", "摸身体 · 高好感")]
PIECES = [("07_专属头像框_256x256", "专属头像框 256"), ("08_专属头衔框_璀璨_752x192", "头衔条 · 璀璨"), ("08_专属头衔框_黄金_752x192", "头衔条 · 黄金"),
          ("08_专属头衔框_白银_752x192", "头衔条 · 白银"), ("15_头衔道具图标_璀璨_256x256", "头衔图标 · 璀璨"), ("15_头衔道具图标_黄金_256x256", "头衔图标 · 黄金"),
          ("15_头衔道具图标_白银_256x256", "头衔图标 · 白银"), ("10_典藏图标_198x72", "典藏图标 198×72"), ("11_皮肤卡片边框_271x340", "皮肤卡片边框 271×340"),
          ("14_进阶组件图标_256x256", "进阶组件图标 256"), ("12_英雄界面背景_1080x1713", "英雄界面背景 1080×1713"), ("13_互动界面边框_1000x1600", "互动界面边框 1000×1600")]

sec = []
for n, h in H.items():
    s = [f'<section id="{n}"><h2>{h["title"]}</h2>']
    s.append('<h3>① 三档对比</h3><div class="row">' + card(img(os.path.join(ROLE, f'Role_F_{h["id"]}.png')), "原皮", checker=True)
             + card(img(os.path.join(F, h["legf"])), "传说（凡人伪装）", tag="ok") + card(img(os.path.join(F, h["supf"])), "至尊（神格）", tag="ok") + "</div>")
    s.append('<h3>② 派生三件（落库规格）</h3><div class="row">')
    for sk, lab in [(h["leg"], "传说"), (h["sup"], "至尊")]:
        s.append(card(img(os.path.join(T, f'Role_F_{h["id"]}_Skin{sk}.png'), 300), f"{lab} · 立绘 1024×1536", checker=True, tag="ok", w=260))
        s.append(card(img(os.path.join(T, f'Role_C_{h["id"]}_Skin{sk}.png'), 308), f"{lab} · 英雄卡 308×420", checker=True, tag="ok", w=240))
        s.append(card(img(os.path.join(T, f'Img_C_H_{h["id"]}_Skin{sk}.png'), 256), f"{lab} · 头像 256", checker=True, tag="ok", w=180))
    s.append("</div>")
    s.append('<h3>③ 至尊配套件（12 件）</h3><div class="row">')
    for k, lab in PIECES:
        pth = os.path.join(P, f"{n}_至尊_{k}.png")
        if os.path.exists(pth):
            wide = "752" in k
            s.append(card(img(pth, 760 if wide else 360), lab, checker=True, tag="ok", w=380 if wide else 200))
    s.append("</div>")
    s.append('<h3>④ 展示 SBS（深灰底预览）</h3><div class="row">' + vcard(os.path.join(F, h["sbs"]), "传说 → 至尊 变身展示", "1216×1080 / 30fps 已验收", "ok") + "</div>")
    s.append('<h3>⑤ 女仆俱乐部互动三层</h3><div class="row">')
    for slot, lab, note, tag in h["inter"]:
        s.append(vcard(os.path.join(V, f'RoleF10{h["id"]}_{h["sid"]}_interact_{slot}_v1.mp4'), lab, note, tag))
    s.append("</div>")
    s.append('<h3>⑤b 互动未解锁首帧（1000×1600，从视频高光段抽帧）</h3><div class="row">')
    for slot, lab, _n, _t in h["inter"]:
        s.append(card(img(os.path.join(F, "未解锁首帧", f'RoleF10{h["id"]}_{h["sid"]}_interact_{slot}_未解锁首帧.png'), 320), lab, tag="ok", w=220))
    s.append("</div>")
    s.append('<h3>⑥ 宣传 CG / 获取 CG（1080×1920）</h3><div class="row">')
    for f, lab, note, tag in h["cg"]:
        s.append(vcard(os.path.join(CGD, f), lab, note, tag))
    s.append("</div>")
    for sk, lab in [(h["legsid"], "传说"), (h["sid"], "至尊")]:
        s.append(f'<h3>⑦ 女仆俱乐部部位互动 · {lab} {sk}（9 支，1620×1080 SBS，深灰底预览）</h3>' + (f'<p class="n">{h["clubnote"][sk]}</p>' if sk in h.get("clubnote", {}) else "") + '<div class="row">')
        for act, al in ACTS:
            fx = h.get("clubfix", {}).get(f"{sk}_{act}")
            s.append(vcard(os.path.join(CLUB, f'10{h["id"]}_{sk}', "SBS", f'RoleF10{h["id"]}_{sk}_{act}_sbs.mp4'), al, fx[0] if fx else "", fx[1] if fx else "ok", w=400))
        s.append("</div>")
    s.append("</section>")
    sec.append("".join(s))

PV = os.path.join(B, "R10_私密"); P3 = os.path.join(PV, "三件定稿")
ps = ['<section id="私密"><h2>私密皮肤（预定 艾琳娜 104704 / Skin04 · 星璃 104405 / Skin05）</h2>']
for n, h, sk, ff, sbs, note in [("艾琳娜", "47", "04", "艾琳娜_私密_v4_gpt弱尺度_alt1.png", "elena_skin04_entrance_sbs_v2.mp4", "8s 循环：手扶冠 → 扭胯 → 撩发 → 回原姿；全程正对镜头、无特效"),
                                ("星璃", "44", "05", "星璃_私密_v3_gpt画风.png", "xingli_skin05_entrance_sbs_v2.mp4", "8s 循环：叉腰 → 扭胯、手顺大腿滑下 → 拂发 → 回原姿；全程正对镜头、无特效；黑纱透绿已修")]:
    ps.append(f'<h3>{n}</h3><div class="row">' + card(img(os.path.join(PV, ff)), "定稿", tag="ok")
              + card(img(os.path.join(P3, f"Role_F_{h}_Skin{sk}.png"), 300), "立绘 1024×1536", checker=True, tag="ok", w=260)
              + card(img(os.path.join(P3, f"Role_C_{h}_Skin{sk}.png"), 308), "英雄卡 308×420", checker=True, tag="ok", w=240)
              + card(img(os.path.join(P3, f"Img_C_H_{h}_Skin{sk}.png"), 256), "头像 256", checker=True, tag="ok", w=180)
              + vcard(os.path.join(PV, sbs), "展示 SBS 1216×1080", note, "ok") + "</div>")
    key = f"10{h}_10{h}{'04' if h == '47' else '05'}"
    ps.append(f'<h3>{n} · 女仆俱乐部部位互动（9 支）</h3><p class="n">首帧前已把透明主稿里头发 / 手臂间没抠净的灰白缝清掉{"；摸身体·高为 v2（v1 中段转成背对镜头）" if h == "44" else ""}</p><div class="row">')
    for act, al in ACTS:
        ps.append(vcard(os.path.join(CLUB, key, "SBS", f"RoleF{key}_{act}_sbs.mp4"), al, "", "ok", w=400))
    ps.append("</div>")
ps.append("</section>"); sec.append("".join(ps))

BOX = r"C:\ADHD_agent\KB\产出-数值设计\X3_11月黑五节日\福箱包装_P1_艾琳娜"
bs = ['<section id="福箱"><h2>皮肤抽奖 P1 · 艾琳娜福箱包装（7 件，已进仓 + DK 已注册）</h2><p class="n">规格 1:1 照万圣夜玫瑰福箱；主题对齐「月神阿尔忒弥斯」午夜蓝 + 银；钥匙 / 勋章两期共用</p><div class="row">']
bs.append(card(img(os.path.join(BOX, "_预览_福箱页组合.png"), 360), "福箱页组合预览（背景 + 台子 + 闭箱）", tag="ok", w=300))
for f, lab, chk in [("img_Activity_bf_box_elina_close.png", "闭箱 720", 1), ("img_Activity_bf_box_elina_open.png", "开箱 720（箱口光雾边缘略块状，v2 可再修）", 1),
                    ("img_Activity_bf_box_elina_icon.png", "页签图标 124×136", 1), ("img_Activity_bf_crafting_table_elina.png", "台子 540×364", 0),
                    ("img_Activity_bf_crafting_bg_elina.png", "活动背景 540×960", 0), ("icon_global_bf_key.png", "钥匙代币 1242", 1), ("icon_global_bf_medal.png", "勋章代币 1243", 1)]:
    s_ = card(img(os.path.join(BOX, f), 360), lab, checker=bool(chk), tag="ok", w=220)
    bs.append(s_)
bs.append("</div></section>"); sec.append("".join(bs))

HL = os.path.join(os.path.dirname(B), "11月主城皮肤_感恩节_20261016")
hs = ['<section id="主城"><h2>主城皮肤 · 感恩节「丰收神殿」（Skin 1019 / 道具 81158，预购 D0 付费档）</h2>'
      '<p class="n">白大理石神殿 + 金色丰收女神像，感恩节只靠配色点题；属性照万圣南瓜灯岬：所有水手攻击 +5%，战力 50000。已接进游戏，<b>还没在 Unity 里实看</b></p><div class="row">']
hs.append(card(img(os.path.join(HL, "Homeland_thanksgiving.png"), 420), "岛本体 512×512", checker=True, tag="ok", w=320))
hs.append(card(img(os.path.join(HL, "Homeland_thanksgiving_ripple.png"), 256), "倒影 256×384（照万圣规律派生）", checker=True, tag="ok", w=200))
hs.append(card(img(os.path.join(HL, "icon_island_thanksgiving.png"), 256), "道具 / 皮肤图标 256", checker=True, tag="ok", w=180))
hs.append(card(img(os.path.join(HL, "_预览_游戏内真实叠法_神殿vs万圣.png"), 900), "游戏内叠法模拟：神殿 vs 万圣", tag="warn", w=620))
hs.append("</div></section>"); sec.append("".join(hs))

CSS = """
:root{--bg:#f4f4f6;--fg:#1d1d22;--card:#fff;--mut:#666;--line:#ddd}
@media (prefers-color-scheme:dark){:root:not([data-theme=light]){--bg:#17171c;--fg:#ececf1;--card:#222229;--mut:#9a9aa6;--line:#33333c}}
:root[data-theme=dark]{--bg:#17171c;--fg:#ececf1;--card:#222229;--mut:#9a9aa6;--line:#33333c}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:14px/1.55 -apple-system,"Microsoft YaHei",sans-serif}
header{position:sticky;top:0;z-index:5;background:var(--bg);border-bottom:1px solid var(--line);padding:10px 16px;display:flex;gap:16px;align-items:center;flex-wrap:wrap}
header a{color:var(--fg);text-decoration:none;font-weight:600}main{padding:0 16px 60px;max-width:1500px;margin:0 auto}
h2{margin:28px 0 6px;font-size:20px}h3{margin:18px 0 8px;font-size:15px;color:var(--mut)}
.row{display:flex;flex-wrap:wrap;gap:12px;align-items:flex-start}
figure{margin:0;background:var(--card);border:1px solid var(--line);border-radius:8px;padding:8px;max-width:300px}
figure.v{max-width:300px}.pic img{display:block;max-width:100%;height:auto}
.chk{background:repeating-conic-gradient(#6a6a74 0 25%,#4a4a52 0 50%) 0 0/16px 16px;border-radius:4px}
video{width:100%;border-radius:4px;background:#000;display:block}figcaption{margin-top:6px;font-size:13px}
.n{color:var(--mut)}.tag{font-size:12px;margin-right:4px}.miss{height:200px;display:flex;align-items:center;justify-content:center;color:var(--mut)}
.todo{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:10px 16px;margin-top:16px}
"""
JS = """
const io=new IntersectionObserver(es=>{for(const e of es){if(!e.isIntersecting)continue;const v=e.target;if(v.src)continue;
const b=atob(v.dataset.b64),u=new Uint8Array(b.length);for(let i=0;i<b.length;i++)u[i]=b.charCodeAt(i);
v.src=URL.createObjectURL(new Blob([u],{type:'video/mp4'}));v.play().catch(()=>{});io.unobserve(v);}},{rootMargin:'300px'});
document.querySelectorAll('video[data-b64]').forEach(v=>io.observe(v));
"""
TODO = """<div class="todo"><b>当前进度（10-16）</b>：两款至尊 + 两款私密的美术全部做完，已进 11 月分支 <code>feature/festival-202611</code>（MR !3803，勿合）
<ul>
<li>✅ 资源进仓 118 件 · ✅ DK 注册 52 个 · ✅ 皮肤表 HeroSkin 6 行（104702-04 / 104403-05）</li>
<li>✅ 艾琳娜投放：皮肤抽奖开箱 + BP 已配（克隆万圣夜玫瑰福箱线）；福箱包装 7 件已进仓 → 见下「福箱包装」</li>
<li>✅ 主城皮肤「丰收神殿」已接进游戏（预购 D0）→ 见下「主城皮肤」</li>
<li>⏳ 星璃走第 3 段老虎机（等老虎机界面定）· 私密皮走累充，档位未定</li>
<li>🔍 还没在 Unity 里实看：至尊皮借位效果、主城皮肤（镜像 / 倒影位置）</li>
<li>⏳ 多语言（皮肤名、主城皮肤名都是暂名）· 宣传 / 获取 CG 未进仓（放哪待定）</li>
</ul></div>"""
page = f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>11月至尊皮审阅</title><style>{CSS}</style></head><body>
<header><b>X3 11 月皮肤 · 艾琳娜 / 星璃 / 主城</b><a href="#艾琳娜">艾琳娜</a><a href="#星璃">星璃</a><a href="#私密">私密皮</a><a href="#福箱">福箱包装</a><a href="#主城">主城皮肤</a><span class="n">产物目录 KB\\产出-本地化与美术\\X3\\黑五英雄皮_设计稿_20261014\\</span></header>
<main>{TODO}{''.join(sec)}</main><script>{JS}</script></body></html>"""
out = os.path.join(B, "11月至尊皮_审阅页.html")
open(out, "w", encoding="utf-8").write(page)
print(out, round(os.path.getsize(out) / 1e6, 1), "MB")
