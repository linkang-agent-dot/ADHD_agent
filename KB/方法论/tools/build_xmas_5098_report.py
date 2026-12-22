#!/usr/bin/env python3
"""26 圣诞 dev_festival 0.10.5098 真机验收报告（对照 0.10.5093 / 12-14 基线）。单文件 base64 HTML + 登录闸门。"""
import base64, io, re
from pathlib import Path
from PIL import Image

OUT_DIR = Path(r"C:\ADHD_agent\KB\产出-验证报告\X3_圣诞dev_festival_0.10.5098_真机验收_20261216")
OUT_DIR.mkdir(parents=True, exist_ok=True)
OUT_HTML = OUT_DIR / "index.html"
N = Path(r"E:\KB_录屏过程稿_fromD\xmas_df_5098_20261215\sweep_hw\out")   # 5098 巡检
S = Path(r"E:\KB_录屏过程稿_fromD\xmas_df_5098_20261215\s1_hw\out")      # 5098 S1 复测
B = Path(r"E:\KB_录屏过程稿_fromD\xmas_s1_retest_5093\batch2\out")        # 5093 基线


def img(p: Path, max_w=560, crop=None):
    with Image.open(p) as im:
        im = im.convert("RGB")
        if crop:
            im = im.crop(crop)
        if im.width > max_w:
            im = im.resize((max_w, round(im.height * max_w / im.width)), Image.Resampling.LANCZOS)
        buf = io.BytesIO(); im.save(buf, "JPEG", quality=80, optimize=True)
        return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def card(tag, title, shots, bullets):
    figs = "".join(f'<figure><figcaption>{lb}</figcaption><img src="{img(p, crop=c)}"></figure>' for lb, p, c in shots)
    li = "".join(f"<li>{b}</li>" for b in bullets)
    return f'<div class="card"><div class="h">{tag} <b>{title}</b></div><div class="shots">{figs}</div><ul>{li}</ul></div>'


OK = '<span class="t ok">✅ 通过</span>'
FIX = '<span class="t ok">✅ 已修复</span>'
BAD = '<span class="t bad">❌ 仍在</span>'
NA = '<span class="t na">⏸ 本轮未验</span>'

ROWS = [
    ("安装 / 登录", "0.10.5098 (5098) 装机、登录 310 / pid 17297、<code>loading_raw_dll=0</code>", OK, "—"),
    ("S1-FIX1 主城入口", "酒馆主城左栏「圣夜纪念册」(Activity_10072431) 直进活动主面板", OK, "通过（不变）"),
    ("S1-FIX2 跨服榜", "跨服收集榜无「正在加载」卡死，领奖台 + 我的排名（574 分 / 11/15）+ 排行奖励页正常", OK, "通过（不变）"),
    ("S1-FIX3B 全面屏", "纪念册主面板顶/底贴齐，8 个 Dock 页签无缝", OK, "通过（不变）"),
    ("S1-FIX6 皮肤预览", "圣夜换装 → 极光灵鹿·柳柳 皮肤预览正常出图，无黑屏", OK, "通过（不变）"),
    ("S1-FIX4/5 触发礼包", "本号本轮未触发，Dock 无「限时特惠」页签，未能进入", NA, "通过（12-14 单独触发验过）"),
    ("DF-05 酒窖 侍酒师特权", "左列按钮已带「侍酒师特权」文字标签；点开为「酒窖补给」三档（免费 / $0.99 / 免费）", FIX, "❌ 缺标签（BUG-07）"),
    ("DF-06 合服屏蔽", "客户端活动列表中无 101404", OK, "通过（不变）"),
    ("BUG-02 松翠换装礼包", "独立弹窗完整贴框，2700% / US$49.99 清晰", OK, "已修复（保持）"),
    ("BUG-01 圣诞巡航页签重复", "底栏仍为 航海之路 / 星海拼图×2 / 巡航珍宝集市×2", BAD, "❌ 仍在"),
    ("BUG-09 圣诞折扣内部名", "第 3 行仍直出「航海罗盘礼包2」", BAD, "❌ 仍在"),
    ("BUG-10 礼物工坊「下一个」", "「下一个」仍压在糖果槽金框下缘", BAD, "❌ 仍在"),
    ("W2-01 圣诞礼物工坊", "主面板 / 工坊战令正常", OK, "通过"),
    ("W2-03 极地寻宝 / 极光星海拼图", "寻宝关卡 1、拼图 5×5 正常", OK, "通过"),
    ("W2-04 圣诞折扣", "累计登录券 + 4 档 20% OFF 礼包正常（除 BUG-09）", OK, "通过"),
    ("DF-01 圣诞巡航 / DF-03 圣诞狂欢", "两个入口主页正常（圣诞福箱、航海之路）", OK, "通过"),
    ("BUG-05 酒馆活动", "海妖转盘主页正常", OK, "通过"),
    ("纪念卡 1090", "酒馆回忆 → 纪念卡册列表正常（18/174）", OK, "通过"),
    ("DF-04 怪物大富翁 P4（含 BUG-03/04a）", "310 主城已无大富翁入口（本期已结束或未开），无法复测", NA, "❌ BUG-03 / 04a 仍在"),
    ("W2-02 星辉礼堡 开门动画", "圣诞狂欢底栏有「星辉礼堡」页签，但脚本切页签点歪，没拍到", NA, "通过（开门动画是 5098 新提交，待补拍）"),
]


def build():
    table = "".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td><td>{d}</td></tr>" for a, b, c, d in ROWS)
    cards = "".join([
        card(FIX, "DF-05 船长的酒窖：侍酒师特权补上文字标签",
             [("BEFORE · 5093", B / "df05_02_cellar_t5s.png", (0, 600, 540, 1500)),
              ("AFTER · 5098", N / "df05_02_cellar_t5s.png", (0, 600, 540, 1500)),
              ("AFTER · 5098 点开特权", N / "df05_03_cellar_sommelier_priv.png", None)],
             ["左列「侍酒师特权 / 成就礼包 / 每日补给」三个按钮都带文字了，12-14 的 BUG-07 已修好。"]),
        card(OK, "S1 纪念册：主城入口 → 主面板 → 跨服榜",
             [("酒馆主城左栏入口", S / "r2_01b_tavern_hud.png", None),
              ("纪念册主面板", S / "r2_04_festival_album.png", None),
              ("跨服收集榜", S / "r2_11a_rank_board.png", None),
              ("排行奖励", S / "r2_11b_rank_reward.png", None)],
             ["FIX1 / 2 / 3B 在 5098 上保持通过；跨服榜没有出现加载卡死。"]),
        card(OK, "S1 纪念册：圣夜换装 + 皮肤预览 + 特惠 / 回收商店",
             [("圣夜换装", S / "r2_07a_festival_skin.png", None),
              ("皮肤预览（FIX6）", S / "r2_07b_skin_preview.png", None),
              ("特惠礼包", S / "r2_09_festival_offers.png", None),
              ("回收商店", S / "r2_10_festival_exchange.png", None)],
             ["皮肤预览正常出图；FIX4/5 的「限时特惠」页签需先触发，本轮这个号没触发，所以没进到。"]),
        card(BAD, "BUG-01 圣诞巡航底栏页签重复",
             [("5098", N / "df01_cruise_00_entry.png", (0, 2140, 1080, 2340)),
              ("5093", B / "df01_cruise_00_entry.png", (0, 2140, 1080, 2340))],
             ["和 12-14 一样：星海拼图、巡航珍宝集市各出现两次（310 服 P1 / P2 同时开着）。需确认正式服两期不同开。"]),
        card(BAD, "BUG-09 圣诞折扣外露「航海罗盘礼包2」 / BUG-10 礼物工坊「下一个」压框",
             [("BUG-09 · 5098", N / "w204_discount_00_entry.png", (0, 1150, 1080, 1800)),
              ("BUG-10 · 5098", N / "w201_workshop_00_entry.png", (150, 1750, 950, 2150))],
             ["两处都还和 12-14 一样，5098 没有相关修复提交。"]),
        card(OK, "其他圣诞入口主页（5098）",
             [("圣诞狂欢", N / "df03_carnival_00_entry.png", None),
              ("圣诞巡航", N / "df01_cruise_00_entry.png", None),
              ("礼物工坊战令", N / "w201_workshop_03_tab3.png", None),
              ("极光星海拼图", N / "w203_polar_02_tab2.png", None),
              ("松翠换装礼包", N / "bug02_01_pine_pack_pop.png", None),
              ("酒馆活动·海妖转盘", N / "bug05_tavern_actv_00_entry.png", None)],
             ["入口都能正常打开，没有黑屏、白块或报错弹窗。"]),
    ])
    gate = """<script>(function(){var V="https://demo.tap4fun.com/demo-auth/verify",L="https://demo.tap4fun.com/demo-auth/login";
fetch(V,{credentials:"include"}).then(function(r){return r.json()}).then(function(i){if(!i.loggedIn)location.href=L+"?returnUrl="+encodeURIComponent(location.href)}).catch(function(){location.href=L+"?returnUrl="+encodeURIComponent(location.href)})})();</script>"""
    return f"""<!DOCTYPE html><html lang="zh-CN"><head>{gate}<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>26 圣诞 dev_festival 0.10.5098 真机验收（2026-12-16）</title><style>
:root{{--bg:#12100e;--p:#1d1914;--p2:#29221a;--l:#46392a;--g:#e8c36a;--g2:#f6dc94;--t:#ece4d6;--m:#a99c86}}
body{{margin:0;background:var(--bg);color:var(--t);font:15px/1.65 "Microsoft YaHei","PingFang SC",sans-serif}}
header{{padding:26px 40px 18px;border-bottom:1px solid var(--l);background:linear-gradient(180deg,#2a1712,var(--bg))}}
h1{{margin:0 0 6px;color:var(--g2);font-size:25px}} h2{{color:var(--g);font-size:20px;margin:30px 0 10px}}
main{{padding:6px 40px 60px;max-width:1500px}} .meta{{color:var(--m);font-size:13px}}
table{{border-collapse:collapse;width:100%;font-size:14px}} th,td{{border:1px solid var(--l);padding:7px 10px;text-align:left;vertical-align:top}}
th{{background:var(--p2);color:var(--g2);font-weight:normal}} td{{background:var(--p)}}
code{{background:#0d0b09;padding:1px 5px;border-radius:3px;font-size:12.5px;color:#e9d9b4}}
.t{{display:inline-block;padding:0 8px;border-radius:10px;font-size:12px;line-height:20px;white-space:nowrap}}
.ok{{background:#1f3a1d;color:#9be196}} .bad{{background:#4a1d18;color:#ff9a8c}} .na{{background:#3a3220;color:#f0c879}}
.kpi{{display:flex;gap:14px;flex-wrap:wrap;margin:14px 0}} .kpi div{{background:var(--p);border:1px solid var(--l);border-radius:8px;padding:10px 18px}} .kpi b{{font-size:22px;color:var(--g2);display:block}}
.card{{background:var(--p);border:1px solid var(--l);border-radius:10px;padding:14px 16px;margin:16px 0}} .card .h{{margin-bottom:10px}}
.shots{{display:flex;gap:12px;flex-wrap:wrap;align-items:flex-start}} figure{{margin:0;max-width:300px}} figure img{{width:100%;border-radius:6px;cursor:zoom-in}}
.shots figure:only-child,.shots figure:first-child:nth-last-child(2),.shots figure:first-child:nth-last-child(2)~figure{{max-width:560px}}
figcaption{{color:var(--m);font-size:12.5px;margin-bottom:4px}}
#lb{{display:none;position:fixed;inset:0;background:rgba(0,0,0,.88);align-items:center;justify-content:center;z-index:9}} #lb img{{max-height:95vh;max-width:95vw}}
</style></head><body>
<header><h1>26 圣诞 dev_festival 0.10.5098 真机验收</h1>
<div class="meta">包 <code>0.10.5098</code>（dev_festival <code>888435a91a0</code>，含 !7445）· Beta 310 / pid 17297 · HUAWEI VOG-L29（Android 10，1080×2340）· 2026-12-16 · 对照基线：12-14 的 0.10.5093 验收</div></header>
<main>
<div class="kpi"><div><b>13</b>通过</div><div><b>1</b>本轮已修（BUG-07）</div><div><b>3</b>仍在（BUG-01 / 09 / 10）</div><div><b>3</b>本轮未验</div><div><b>0</b>新问题</div></div>
<h2>一、逐项对照（5098 vs 5093）</h2>
<table><tr><th>项目</th><th>5098 实机结果</th><th>结论</th><th>12-14 · 5093</th></tr>{table}</table>
<h2>二、截图证据</h2>{cards}
<h2>三、本轮没覆盖到的</h2><table><tr><th>项</th><th>原因</th><th>补法</th></tr>
<tr><td>DF-04 大富翁 P4 + BUG-03 / 04a</td><td>310 主城已没有大富翁入口</td><td>需要的话在 310 重开 179 组后补拍</td></tr>
<tr><td>W2-02 星辉礼堡开门动画</td><td>脚本切页签时点到了主城底栏</td><td>修脚本页签坐标后单独补拍一次</td></tr>
<tr><td>S1-FIX4/5 限时特惠</td><td>这个号本轮没触发</td><td>沿用 12-14 的触发脚本补一次</td></tr></table>
<h2>四、底层审计与凭证</h2><table><tr><th>项</th><th>值</th></tr>
<tr><td>客户端日志</td><td>两轮共 13,323 行；<code>loading_raw_dll=0</code>；报错 19 行，全是 Firebase 包装栈和邮件轮询 SSL 超时，与玩法无关；0 条 JWT</td></tr>
<tr><td>服务器时间</td><td>310 当前 UTC 2026-12-16 01:49，和真实时间一致（之前怀疑的 12-28 偏移不存在）</td></tr>
<tr><td>AWM Job</td><td><code>20261216-014749-329808</code>（巡检，9m37s）· <code>20261216-015832-4849e8</code>（S1 复测，2m38s）· 均 exit 0</td></tr>
<tr><td>构建</td><td>X3 CI 网关 Job 169314 · OTA 79161</td></tr></table>
</main><div id="lb" onclick="this.style.display='none'"><img></div>
<script>document.querySelectorAll('figure img').forEach(function(i){{i.onclick=function(){{var b=document.getElementById('lb');b.querySelector('img').src=i.src;b.style.display='flex'}}}})</script>
</body></html>"""


html = build()
assert not re.search(r"eyJ[A-Za-z0-9_-]{20,}\.[A-Za-z0-9_-]{20,}", html)
OUT_HTML.write_text(html, encoding="utf-8")
print(OUT_HTML, round(OUT_HTML.stat().st_size / 1024), "KiB", html.count("data:image/jpeg"), "imgs")
