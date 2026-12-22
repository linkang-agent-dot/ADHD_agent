# -*- coding: utf-8 -*-
"""v5 宝箱出图清单（先确认再生成）：黑五特惠_v5出图清单_待确认.html。改清单只改下面 P / NOTE。"""
import base64, io, os, html
from PIL import Image
import build_mockup_v4 as v4
from build_mockup import L, SP

ROOT = os.path.dirname(os.path.abspath(__file__))
v4.v2.SRC.update({
    "skill_book": SP + r"\ItemIconsHigh\icon_Skill_Book_1_3.png",                       # 19003 传奇技能书
    "ship_rally": SP + r"\ShipModification\ShipSkillIcon\img_cm_ship_skill_13_1.png",    # 55014 集结号碎片
    "ship_coop": SP + r"\ShipModification\ShipSkillIcon\img_cm_ship_skill_14_1.png",     # 55015 同舟共济碎片
})
NAMES = dict(v4.NAMES, skill_book="传奇技能书", ship_rally="集结号碎片", ship_coop="同舟共济碎片")


def b64img(im, w=None):
    im = im.convert("RGBA")
    if w:
        im = im.resize((w, int(im.size[1] * w / im.size[0])))
    bio = io.BytesIO(); im.save(bio, "PNG"); return f"data:image/png;base64,{base64.b64encode(bio.getvalue()).decode()}"


def strip(keys):
    return "".join(f'<div class="ic"><img src="{b64img(L(k), 110)}"><span>{html.escape(NAMES.get(k, k))}</span></div>' for k in keys)


P = [
    ("海妖期", "✅ 已确认（用户：海妖那个没问题）· 先生成", ["siren_exp", "siren_coin", "gem", "vip"],
     "驯养经验（皮鞭＋卷轴）放中间偏上最显眼；渊海秘币一摞（3～5 枚叠放，一两枚滚出箱口）；钻石从箱口前沿溢出；VIP 金贝壳 1 个斜插在侧边。",
     "渊海秘币 5 / 12 / 25（已定）"),
    ("英雄期", "⏳ 待确认（按用户新意见改）", ["hero_token", "skill_book", "gem", "vip"],
     "万能传奇信物（金框剪影吊坠）立在正中最大；传奇技能书（19003）1～2 本斜靠在旁边；钻石溢出前沿；VIP 金贝壳 1 个。冒险阅历不再放进箱子（奖励格里留不留，等重算数值后定）。",
     "传奇技能书建议 2 / 5 / 10 本（参考价 1000 钻/本，与信物同价；重算时总价值不超原口径，必要时下调信物或去掉冒险阅历抵掉）"),
    ("船只期", "⏳ 待确认 · 请挑节日专属技能", ["ship_rally", "ship_coop", "wood_hi", "gem", "vip"],
     "节日专属船只技能碎片 2～3 块立在正中最大；高级木板（雕花木箱）1 个在后侧；钻石溢出前沿；VIP 金贝壳 1 个。",
     "候选①【推荐】集结号碎片 55014：技能表标了「禁止通用碎片兑换」，只在酒杯节日活动关卡发（17 组，每关 6 个），不在任何礼包里卖。"
     "候选②同舟共济碎片 55015：同样禁止兑换，但目前配置里没有任何发放来源。建议数量 10 / 25 / 50（参照船只技能商店同价通用礼包 20 / 50 / 100 的一半），重算后再定。"),
]


def build():
    rows = "".join(
        f'<section><h2>{t}：开盖黑金宝箱 ＋ 本期道具 <span class="st">{html.escape(st)}</span></h2><p>{html.escape(desc)}</p>'
        f'<div class="strip">{strip(keys)}</div><p class="num"><b>数量</b>：{html.escape(num)}</p></section>' for t, st, keys, desc, num in P)
    ref = b64img(L("chest"), 260)
    nm = b64img(Image.open(os.path.join(ROOT, "出图清单_v5", "档位命名_A.png")), 540)
    page = f'''<!doctype html><html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>宝箱出图清单</title><style>
:root{{--bg:#151210;--fg:#f2e6cc;--mut:#b9ab8c;--gold:#e8c26a;--card:#211b15}}
body{{margin:0;background:var(--bg);color:var(--fg);font:15px/1.6 "Microsoft YaHei",sans-serif}} main{{max-width:1100px;margin:0 auto;padding:24px 16px}}
h1{{color:var(--gold);font-size:24px;margin:0 0 6px}} h2{{color:var(--gold);font-size:18px;margin:0 0 6px}} .st{{font-size:14px;color:#9fe39f;margin-left:8px}} .sub{{color:var(--mut)}} b{{color:var(--gold)}}
section{{background:var(--card);border:1px solid #4a3b22;border-radius:10px;padding:14px 18px;margin:16px 0}} .num{{color:var(--fg)}}
.strip{{display:flex;gap:12px;flex-wrap:wrap}} .ic{{display:flex;flex-direction:column;align-items:center;width:120px;font-size:13px;color:var(--mut)}} .ic img{{width:110px}}
figure{{margin:0}} figure img{{width:100%;max-width:640px;border-radius:8px}} figcaption{{color:var(--mut);font-size:14px}} li{{margin:5px 0}}
</style></head><body><main><h1>黑五特惠 v5 · 宝箱出图清单（第 2 版）</h1>
<p class="sub">海妖期已确认，先开始生成；英雄期、船只期按你的新意见改了，请确认（船只期请挑技能），确认后再生成。</p>
<section><h2>共同要求（三张都一样）</h2><ul>
<li><b>主体</b>：开盖宝箱，照现役图鉴宝箱的造型（下图），改成<b>黑金配色</b>：黑漆木/黑金属箱体＋金色包边和雕花，不要蓝紫色和触手。</li>
<li><b>风格</b>：跟 X3 现有道具图标一样的手绘游戏质感（不写实），箱内往上透暖金光。</li>
<li><b>构图</b>：3/4 俯视，箱子占画面下 2/3，道具从箱口堆起、往前溢出；透明背景，1024×1024。</li>
<li><b>不画</b>：文字、数字、价格、角色、别家游戏元素。每期出 2 张候选挑 1 张，三张只换箱内道具。</li>
</ul><div class="strip"><div class="ic" style="width:280px"><img src="{ref}" style="width:260px"><span>造型参考：现役图鉴宝箱（换黑金色）</span></div></div></section>
{rows}
<section><h2>档位图标与名称</h2><p>名称已定：<b>精选礼箱 / 豪华礼箱 / 至尊礼箱</b>（中文先行，16 语言在界面实现时补）。图标默认另生成 1 张同款<b>合盖</b>黑金宝箱，三档靠大小和光效区分。</p>
<figure><img src="{nm}"><figcaption>命名预览（正式 v5 会把箱子下移给名字留位置）</figcaption></figure></section>
</main></body></html>'''
    out = os.path.join(ROOT, "黑五特惠_v5出图清单_待确认.html"); open(out, "w", encoding="utf-8").write(page); return out


if __name__ == "__main__":
    print(build())
