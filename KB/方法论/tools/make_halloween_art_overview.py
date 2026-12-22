# -*- coding: utf-8 -*-
"""万圣两款至尊皮 · 美术定稿总览 HTML 生成器（自包含单文件，图内嵌 base64 缩略图）。
用法: python make_halloween_art_overview.py
改了美术件之后重跑一次即可。"""
import os, io, base64, html
from PIL import Image
R = r"C:\ADHD_agent\KB\产出-本地化与美术\X3\万圣至尊首帧候选_20260909"
OUT = os.path.join(R, "_万圣两款至尊皮_美术定稿总览.html")
J = os.path.join
F = "_FINAL_可落库"

def thumb(rel, maxside=520):
    p = J(R, rel)
    if not os.path.exists(p): return None, None
    im = Image.open(p); size = "%d\u00d7%d" % im.size
    im = im.convert("RGBA")
    im = Image.alpha_composite(Image.new("RGBA", im.size, (28,28,34,255)), im).convert("RGB")
    w,h = im.size; s = min(maxside/max(w,h), 1.0)
    im = im.resize((max(1,int(w*s)), max(1,int(h*s))), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, "JPEG", quality=84, optimize=True)
    return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode(), size

def card(rel, label, note="", maxside=520):
    d, size = thumb(rel, maxside)
    if d is None:
        return '<div class="card miss"><div class="ph">\u7f3a</div><div class="cap"><b>%s</b><span class="note">\u6587\u4ef6\u4e0d\u5b58\u5728</span></div></div>' % html.escape(label)
    n = ('<span class="note">%s</span>' % html.escape(note)) if note else ""
    return '<div class="card"><img src="%s" loading="lazy"><div class="cap"><b>%s</b><span class="sz">%s</span>%s</div></div>' % (d, html.escape(label), size, n)

def gap(label, note):
    return '<div class="card miss"><div class="ph">\u2717</div><div class="cap"><b>%s</b><span class="note">%s</span></div></div>' % (html.escape(label), html.escape(note))

SEC = []
def sec(title, sub, cards):
    SEC.append('<section><h2>%s</h2><p class="sub">%s</p><div class="grid">%s</div></section>' % (title, sub, "".join(cards)))

sec("\u2460 \u963f\u8fea\u5a1c 1022 \u00b7 \u81f3\u5c0a\uff08\u730e\u9b54\u4eba\uff09", "Skin03 \u00b7 9 \u4ef6\u5168\u9f50", [
 card(J(F,"阿迪娜_至尊","01_阿迪娜至尊_首帧_侧后回眸提灯.png"),"首帧 侧后回眸提灯"),
 card(J(F,"阿迪娜_至尊","02_阿迪娜至尊_尾帧_正面落定.png"),"尾帧 正面落定"),
 card(J(F,"阿迪娜_至尊","09_阿迪娜至尊_镰刀秀_中段关键帧.png"),"镰刀秀 中段关键帧"),
 card(J(F,"阿迪娜_至尊","03_阿迪娜至尊_透明主稿.png"),"透明主稿"),
 card(J(F,"阿迪娜_至尊","04_阿迪娜至尊_立绘_Role_F_1022_Skin03.png"),"立绘 Role_F"),
 card(J(F,"阿迪娜_至尊","05_阿迪娜至尊_英雄卡_Role_C_1022_Skin03.png"),"英雄卡 Role_C"),
 card(J(F,"阿迪娜_至尊","06_阿迪娜至尊_头像_Img_C_H_1022_Skin03.png"),"头像 Img_C_H"),
 card(J(F,"阿迪娜_至尊","07_阿迪娜至尊_专属头像框.png"),"专属头像框","已去绿边，落库用这张"),
 card(J(F,"阿迪娜_至尊","08_阿迪娜至尊_专属头衔框_752x192.png"),"专属头衔框"),
 card(J(F,"阿迪娜_至尊","10_阿迪娜至尊_典藏图标_198x72.png"),"典藏图标 🆕 col17","198×72，中间留空给「至尊」二字"),
 card(J(F,"阿迪娜_至尊","11_阿迪娜至尊_皮肤卡片边框_271x340.png"),"皮肤卡片边框 🆕 col19","271×340，中间透明"),
 card(J(F,"阿迪娜_至尊","12_阿迪娜至尊_英雄界面背景_1152x2048.png"),"英雄界面背景 🆕 col24","落库规格 1080×1713，需适配"),
])
sec("\u2461 \u963f\u8fea\u5a1c 1022 \u00b7 \u4f20\u5947", "Skin02 \u00b7 5 \u4ef6\u5168\u9f50", [
 card(J(F,"阿迪娜_传奇","01_阿迪娜传奇_首帧_侧后回眸持弩.png"),"首帧 侧后回眸持弩"),
 card(J(F,"阿迪娜_传奇","02_阿迪娜传奇_透明主稿.png"),"透明主稿"),
 card(J(F,"阿迪娜_传奇","03_阿迪娜传奇_立绘_Role_F_1022_Skin02.png"),"立绘 Role_F"),
 card(J(F,"阿迪娜_传奇","04_阿迪娜传奇_英雄卡_Role_C_1022_Skin02.png"),"英雄卡 Role_C"),
 card(J(F,"阿迪娜_传奇","05_阿迪娜传奇_头像_Img_C_H_1022_Skin02.png"),"头像 Img_C_H"),
])
sec("\u2462 \u591c\u73ab\u7470 1042 \u00b7 \u81f3\u5c0a\uff08\u5438\u8840\u9b3c\u771f\u8eab\uff09", "Skin03 \u00b7 <b>8 \u4ef6\uff0c\u5df2\u4e0e\u963f\u8fea\u5a1c\u81f3\u5c0a\u5bf9\u7b49</b>\uff08\u5934\u50cf\u6846/\u5934\u8854\u6846 09-17 \u8865\uff09", [
 card(J(F,"夜玫瑰_至尊","01_夜玫瑰至尊_首帧_正面大展翼.png"),"首帧 正面大展翼"),
 card(J(F,"夜玫瑰_至尊","02_夜玫瑰至尊_透明主稿.png"),"透明主稿"),
 card(J(F,"夜玫瑰_至尊","03_夜玫瑰至尊_立绘_Role_F_1042_Skin03.png"),"立绘 Role_F"),
 card(J(F,"夜玫瑰_至尊","04_夜玫瑰至尊_英雄卡_Role_C_1042_Skin03.png"),"英雄卡 Role_C"),
 card(J(F,"夜玫瑰_至尊","05_夜玫瑰至尊_头像_Img_C_H_1042_Skin03.png"),"头像 Img_C_H"),
 card(J(F,"夜玫瑰_至尊","06_夜玫瑰至尊_CG定格帧.png"),"CG 定格帧"),
 card(J(F,"夜玫瑰_至尊","07_夜玫瑰至尊_专属头像框.png"),"专属头像框 🆕","黑银+深红，顶角恶魔角/红宝石/荆棘玫瑰/垂银链"),
 card(J(F,"夜玫瑰_至尊","08_夜玫瑰至尊_专属头衔框_752x192.png"),"专属头衔框 🆕","已收到与阿迪娜同规格 752×192"),
 card(J(F,"夜玫瑰_至尊","09_夜玫瑰至尊_背面_转身中段.png"),"背面 转身中段 🆕","「正面尾帧」实为不缺——大展翼本身就是正面落定"),
 card(J(F,"夜玫瑰_至尊","10_夜玫瑰至尊_典藏图标_198x72.png"),"典藏图标 🆕 col17","198×72，中间留空给「至尊」二字"),
 card(J(F,"夜玫瑰_至尊","11_夜玫瑰至尊_皮肤卡片边框_271x340.png"),"皮肤卡片边框 🆕 col19","271×340，中间透明"),
 card(J(F,"夜玫瑰_至尊","12_夜玫瑰至尊_英雄界面背景_1152x2048.png"),"英雄界面背景 🆕 col24","落库规格 1080×1713，需适配"),
])
sec("\u2463 \u591c\u73ab\u7470 1042 \u00b7 \u4f20\u8bf4\uff08\u4f2a\u88c5\u8d35\u65cf\uff09", "Skin02 \u00b7 5 \u4ef6\u5168\u9f50\uff08\u5df2\u9009 01\uff09", [
 card(J(F,"夜玫瑰_传说","01_夜玫瑰传说_首帧_伪装贵族内收姿势.png"),"首帧 伪装贵族内收姿势"),
 card(J(F,"夜玫瑰_传说","02_夜玫瑰传说_透明主稿.png"),"透明主稿"),
 card(J(F,"夜玫瑰_传说","03_夜玫瑰传说_立绘_Role_F_1042_Skin02.png"),"立绘 Role_F"),
 card(J(F,"夜玫瑰_传说","04_夜玫瑰传说_英雄卡_Role_C_1042_Skin02.png"),"英雄卡 Role_C"),
 card(J(F,"夜玫瑰_传说","05_夜玫瑰传说_头像_Img_C_H_1042_Skin02.png"),"头像 Img_C_H"),
])
sec("\u2464 \u4e24\u6863\u843d\u5dee / \u4fee\u590d\u5bf9\u7167", "", [
 card(J("_夜玫瑰两档对比","_对比_01vs02_并排.png"),"夜玫瑰传说 01 vs 02（已选 01）","",700),
 card(J("_夜玫瑰两档对比","_预览图.png"),"夜玫瑰 传说→至尊 三件总览","",700),
 card(J("CG定格帧","_对比_鞋腿三版放大.png"),"阿迪娜 鞋腿修复三版","左=原01厚底 / 中=04 / 右=03推荐细跟",700),
])
sec("\u2465 12 \u683c\u5206\u955c", "\u9759\u5e27\u5b9a\u6784\u56fe\uff0c\u518d\u9a71\u52a8\u89c6\u9891", [
 card(J("CG变身分镜_12格","11_推荐_阿迪娜_传奇到至尊_变身12格分镜_正确口径.png"),"★ 阿迪娜 变身分镜【传奇→至尊·正确口径】","弩→月牙镰刀的重铸是关键帧",640),
 card(J("CG变身分镜_12格","03_阿迪娜_南瓜灯火变身_12格分镜.png"),"阿迪娜 至尊→爆发态分镜","口径已改，转皮肤展示用途留档",640),
 card(J("CG变身分镜_12格","07_推荐_夜玫瑰至尊_皮肤变身_12格分镜_正确口径.png"),"夜玫瑰 至尊→爆发态分镜","口径已改，转皮肤展示用途留档",640),
 card(J("CG变身分镜_12格","09_推荐_主题A战斗CG_12格分镜_修订版_砍7改12.png"),"双人战斗分镜 修订版","",640),
 card(J("CG变身分镜_12格","01_推荐_夜玫瑰_传说到至尊_撕开伪装_12格分镜.png"),"★ 夜玫瑰 变身分镜【传说→至尊·撕开伪装】","09-16 曾误判降级，09-17 口径翻回后恢复",640),
])
sec("\u2466 CG \u6210\u7247\uff08\u89c6\u9891\u5728\u5404\u81ea\u76ee\u5f55\uff0c\u8fd9\u91cc\u653e\u5e27\u68c0\u67e5\u56fe\uff09", "", [
 card(J("皮肤变身CG_阿迪娜","_帧检查_传奇到至尊_13帧平铺.png"),"★ 阿迪娜 变身CG v2【传奇→至尊·正确口径】","兼作获取CG",700),
 card(J("皮肤变身CG_夜玫瑰","_帧检查_v3_18帧平铺.png"),"★ 夜玫瑰 变身CG v3【定版】","大远景开场／红纹蔓延／逆光剪影张臂展翼；兼作获取CG",700),
 card(J("皮肤变身CG_夜玫瑰","_帧检查_v4_18帧平铺.png"),"夜玫瑰 变身CG v4","分镜驱动但全程一个机位，留档对照",700),
 card(J("CG双人对峙","_成片_主题A_v9v10_回归元素参考","_帧检查_v10_15帧平铺.png"),"★ v10 双人战斗CG【采用版】15s","",700),
 card(J("皮肤变身CG_阿迪娜","_SBS验收_彩色半_alpha半_合成三联.png"),"阿迪娜 变身 SBS 透明版验收","左=彩色半 中=alpha 右=合成"),
 card(J("皮肤变身CG_阿迪娜","_帧检查_13帧平铺.png"),"阿迪娜 变身CG v1（至尊→爆发态）","口径已改，转皮肤展示用途留档",700),
 card(J("转身展示视频_夜玫瑰","_帧检查_13帧平铺.png"),"★ 夜玫瑰 转身展示视频 🆕","fflf驱动，执行度最高的一支；白底，落库需转透明",700),
 gap("夜玫瑰 转身视频 透明版","白底→绿幕重出或直接抠；⚠️变身CG 走纯视频不做 SBS，别混"),
 gap("阿迪娜 转身展示视频","首尾帧齐，可开工"),
])
sec("\u2467 \u672c\u8282\u65e5\u5176\u4ed6\u7f8e\u672f\u7f3a\u53e3", "\u4e0d\u5c5e\u4e8e\u76ae\u80a4\u672c\u4f53\uff0c\u4f46\u540c\u4e00\u8282\u65e5\u8981\u4ea4", [
 gap("互动未解锁首帧 ×6","col25/26/27 共饮·耳语·亲昵，每款3张【带角色的完整场景插画】1000×1600 不透明，工作量最大"),
 gap("互动界面背景 ×2","col28，1000×1600 不透明"),
 gap("皮肤视频 SBS ×2","col20，👤：先不做"),
 gap("活动包装 7 期","开箱×2 / 大富翁×3(每期1张纪念卡) / 弹珠×1 / 三活动换皮包装"),
 gap("节日通用外显 4 件","万圣头像框 / 万圣假面头衔 / 聊天表情×3 / 三阶礼包主视觉+tab"),
 gap("万圣门头套装","在美术组手上，DDL 9-30"),
])

CSS = """:root{--bg:#0f1014;--card:#191b22;--line:#2a2d38;--txt:#e6e7ec;--dim:#9498a6;--warn:#ffb454;--bad:#ff6b6b}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--txt);font:15px/1.6 "Microsoft YaHei",system-ui,sans-serif;padding:32px 24px 80px}
header{max-width:1400px;margin:0 auto 34px}
h1{font-size:28px;margin:0 0 10px}
.meta{color:var(--dim);font-size:13.5px}
.legend{margin-top:14px;display:flex;gap:20px;flex-wrap:wrap;font-size:13px;color:var(--dim)}
section{max-width:1400px;margin:0 auto 42px}
h2{font-size:20px;margin:0 0 4px;padding-bottom:8px;border-bottom:1px solid var(--line)}
.sub{color:var(--dim);font-size:13px;margin:6px 0 16px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(215px,1fr));gap:16px;align-items:start}
.card{background:var(--card);border:1px solid var(--line);border-radius:10px;overflow:hidden;display:flex;flex-direction:column}
.card img{width:100%;display:block;background:#1c1e26}
.cap{padding:10px 12px;font-size:13px;display:flex;flex-direction:column;gap:3px}
.sz{color:var(--dim);font-size:11.5px;font-family:ui-monospace,Consolas,monospace}
.note{color:var(--warn);font-size:12px;line-height:1.45}
.card.miss{border-color:#4a2b2b;background:#20161a}
.card.miss .ph{height:140px;display:flex;align-items:center;justify-content:center;font-size:40px;color:var(--bad)}
@media(max-width:640px){body{padding:20px 16px 60px}.grid{grid-template-columns:repeat(auto-fill,minmax(150px,1fr))}}"""

HEAD = ('<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">'
 '<meta name="viewport" content="width=device-width,initial-scale=1">'
 '<title>\u4e07\u5723\u4e24\u6b3e\u81f3\u5c0a\u76ae\u00b7\u7f8e\u672f\u5b9a\u7a3f\u603b\u89c8</title><style>' + CSS + '</style></head><body>'
 '<header><h1>X3 \u4e07\u5723\u8282 \u00b7 \u4e24\u6b3e\u81f3\u5c0a\u76ae \u00b7 \u7f8e\u672f\u5b9a\u7a3f\u603b\u89c8</h1>'
 '<div class="meta">\u963f\u8fea\u5a1c 1022\uff08\u730e\u9b54\u4eba\u00b7\u9ed1\u91d1\u6a59\u00b7\u6696\uff09\uff0f\u591c\u73ab\u7470 1042\uff08\u5438\u8840\u9b3c\u00b7\u9ed1\u94f6\u8840\u7ea2\u00b7\u51b7\uff09\u2014\u2014 \u4e00\u91d1\u4e00\u94f6\u3001\u540c\u8c03\u4e0d\u540c\u8272<br>'
 'D0 = 2026-10-13\u3000\u00b7\u3000\u66f4\u65b0 2026-09-17\u3000\u00b7\u3000\u56fe\u4e3a\u7f29\u7565\u56fe\uff0c\u539f\u56fe\u5728 \u4e07\u5723\u81f3\u5c0a\u9996\u5e27\u5019\u9009_20260909 \u76ee\u5f55</div>'
 '<div class="legend"><span>\u7528\u9014\uff1a\u8fc7\u4e00\u904d\u6709\u6ca1\u6709\u6f0f\u7684</span>'
 '<span style="color:#ff6b6b">\u2717 \u7ea2\u5361 = \u7f3a\u53e3</span>'
 '<span style="color:#ffb454">\u6a59\u5b57 = \u6ce8\u610f\u4e8b\u9879</span></div></header>')

io.open(OUT, "w", encoding="utf-8").write(HEAD + "".join(SEC) + "</body></html>")
print("OK %s  %.2f MB" % (OUT, os.path.getsize(OUT)/1048576))
