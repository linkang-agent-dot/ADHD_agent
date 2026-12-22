# -*- coding: utf-8 -*-
"""生成单文件自包含 HTML：收藏卡界面_竞品调研与效果图_20261201.html（所有图 base64 内嵌）。
真源 = ../竞品界面调研.md（文字），本脚本只排版。先跑 build_mockups.py 出效果图。
"""
import base64, io, os, html as H
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
IMG = os.path.join(OUT, "img")
DST = os.path.join(OUT, "收藏卡界面_竞品调研与效果图_20261201.html")


def emb(path, maxw=1100, q=80):
    im = Image.open(path).convert("RGB")
    if im.width > maxw:
        im = im.resize((maxw, int(im.height * maxw / im.width)), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, "JPEG", quality=q, optimize=True)
    return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()


def fig(name, cap, maxw=1100):
    p = os.path.join(IMG, name)
    return f'<figure><img src="{emb(p, maxw)}" alt="{H.escape(cap)}"><figcaption><b>{H.escape(name.rsplit(".",1)[0])}</b> · {H.escape(cap)}</figcaption></figure>'


LOL = [
    ("LOL_02_纪念册_卡槽总览_未拥有淡化.jpg", "纪念册卡槽墙：每卡面一个槽，未拥有=原图淡化+空星；顶部里程条"),
    ("LOL_03_单卡槽详情_四档边框_卡牌库存.jpg", "单卡槽详情：左大卡，右「卡牌库存」——同一张卡面，银/金/铂/钻四档只换边框+星数"),
    ("LOL_07_开包结果_五档边框含典藏编号_页面模板假数据.jpg", "开包结果（页面自带模板填假数据）：五档框色 + 典藏卡编号 1982 压在卡面下方"),
    ("LOL_01_天龙纪念册_首页_里程奖励.jpg", "首页：里程奖励=开5包→全卡槽≥黄金→≥铂金→≥钻石（按最低档集齐）"),
    ("LOL_10_星光纪念册_同卡面五档边框对比.jpg", "星光纪念册：同卡面五档并排（直播吧配图）"),
    ("LOL_09_星光纪念册_满册典藏编号展示.jpg", "满册：每张都是典藏编号卡，编号直接显示在格子上（直播吧配图）"),
    ("LOL_05_收藏榜_排名奖励.jpg", "收藏榜：按收集积分排名，第 1 名给臻彩皮肤"),
    ("LOL_06_开卡包页_保底文案.jpg", "开卡包页：两种卡包，保底文案写在按钮下"),
    ("LOL_04_隐藏卡页.jpg", "隐藏卡页：隐藏款只在典藏档出现"),
    ("LOL_12_典藏特殊编号加分表.jpg", "典藏特殊号段加收藏分（豹子号/含6、8/前10号）"),
    ("LOL_13_卡包档位概率表.jpg", "普通/高级卡包各档概率"),
]
SS = [
    ("SS_01_套牌页_已拥有按罕贵度框_中央套图_套装加成.png", "套牌页：中央主视觉 + 两侧各 4 张；金框/钻框=罕贵度，卡名左小圆标=品质；Set Bonuses 三档色块"),
    ("SS_03_套牌页_未拥有暗化_碎片进度0of20_品质角标.png", "未拥有：暗化 + 碎片进度 0/20"),
    ("SS_06_套牌集齐奖励_普金钻三档进度.png", "集齐奖励：Regular 6/8 +2% · Golden 2/8 +4% · Diamond 0/8 +8%"),
    ("SS_07_系列总览_左系列进度右8套牌.png", "系列总览：左侧系列 + Progress，右侧 8 个套牌（wiki 截图）"),
    ("SS_02_开包结果_5张_金框突出.png", "开包 You've Received：一次 5 张，金框发光最显眼"),
    ("SS_04_背包_普金钻页签_NEW角标_数量.png", "背包：Regular/Golden/Diamond 分页，NEW 角标 + ×数量"),
    ("SS_05_融合页_10张同名_90金OR10钻.png", "融合：10 张同名 → 金卡 OR 钻卡并排，写明 90%/10%"),
    ("SS_08_普金钻三档卡框_加钻卡成品.png", "三档卡框（普/金/钻）+ 钻卡成品（wiki 原图）"),
]
SCREENS = [
    ("效果图_1_收藏总览.png", "① 收藏总览",
     "酒馆回忆加第 3 页签「球星卡」；顶部已收藏/最高档/系列加成 + 展示柜；本期系列横幅（叠卡 + 进度 + 差几张）；木桶里程条；下期预告；开卡盒/回收分只占位",
     [("1", "系列进度条", "SS_07 系列 Progress"), ("2", "木桶里程条 集齐/≥T2/≥T3/≥T4", "LOL_01「全卡槽≥黄金/铂金/钻石」"), ("3", "往期不下架、下期预告", "LOL「往期回顾」"), ("4", "展示柜", "LOL 展示 / 分享战报"), ("5", "加成总览", "X3 现役按钮原样")]),
    ("效果图_2_系列页.png", "② 系列页",
     "3×2 六张；每格只显示最高档，卡下名字 + 档位色标签 + 5 颗菱形点；未获得压暗 + 获取途径；底部系列加成 4 档各写「差 N 张」",
     [("1", "每格只显示最高档", "LOL_02「卡位自动展示最高等级」"), ("2", "编号直接上格子", "LOL_09 满册编号"), ("3", "未获得暗化 + 来源", "SS_03 + X3 现役纪念卡册"), ("4", "档位菱形点", "LOL 星数"), ("5", "每档「差 N 张」", "SS_06「6/8」")]),
    ("效果图_3_单卡详情.png", "③ 单卡详情",
     "大卡（虚线 = 预留深度视差区，另案）；全球编号 + 签名日期；属性与下一档；档位阶梯 5 张同卡面；回忆/第二卡面/动态卡面 + 展示分享",
     [("1", "大卡 + 视差预留", "v7 深度视差一节"), ("2", "全球编号行", "LOL 典藏编号"), ("3", "同卡面逐档阶梯", "LOL_03 卡牌库存 / LOL_10"), ("4", "回忆/卡面/动态入口", "X3 现役 UnlockContents"), ("5", "展示 / 分享", "LOL「展示 / 分享卡牌」")]),
    ("效果图_4_获得_升档弹窗.png", "④ 获得 / 升档弹窗",
     "一次开 1 张；「升档！T2 ➜ T3」；卡面 NEW 档位；新增项 + 属性前后 + 解锁 + 系列进度；重复卡自动转回收分",
     [("1", "档位标签 + 框色", "LOL_07 / SS_02"), ("2", "升档前后对比", "SS_05「金 OR 钻」并排"), ("3", "系列进度回显", "SS_06"), ("4", "重复 → 回收分", "SS 分解 / LOL 分解碎片")]),
]

CSS = """
:root{--bg:#1b120b;--panel:#2a1c11;--ink:#f3e4c4;--dim:#bba684;--gold:#e9b75c;--line:#5a3f25;--red:#e0503a}
@media (prefers-color-scheme: light){:root:not([data-theme="dark"]){--bg:#f6eedc;--panel:#fffaf0;--ink:#3b2614;--dim:#7a6040;--gold:#9a6418;--line:#dcc79f}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.65 "Microsoft YaHei","PingFang SC",sans-serif}
.wrap{max-width:1180px;margin:0 auto;padding:24px 16px 60px}
h1{font-size:26px;margin:4px 0}h2{font-size:21px;margin:38px 0 12px;padding-left:10px;border-left:5px solid var(--gold)}h3{font-size:17px;margin:20px 0 8px;color:var(--gold)}
.sub{color:var(--dim);font-size:13px}.quote{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:10px 14px;margin:12px 0}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(340px,1fr));gap:14px}
figure{margin:0;background:var(--panel);border:1px solid var(--line);border-radius:10px;overflow:hidden}
figure img{width:100%;display:block}figcaption{padding:8px 10px;font-size:13px;color:var(--dim)}figcaption b{color:var(--ink)}
table{width:100%;border-collapse:collapse;background:var(--panel);border-radius:10px;overflow:hidden;font-size:14px}
th,td{border-bottom:1px solid var(--line);padding:8px 10px;text-align:left;vertical-align:top}th{color:var(--gold);white-space:nowrap}
.three{display:grid;grid-template-columns:1fr 1fr;gap:14px}.card{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:12px 16px}
.card ol{margin:6px 0 0;padding-left:20px}.card li{margin:6px 0}
.scr{display:grid;grid-template-columns:330px 1fr;gap:18px;background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:14px;margin:14px 0}
.scr img{width:100%;border-radius:8px;display:block}.scr h3{margin-top:0}
.n{display:inline-block;width:22px;height:22px;border-radius:50%;background:var(--red);color:#fff;text-align:center;font:800 13px/22px sans-serif;margin-right:6px}
.todo li{margin:8px 0}.tag{display:inline-block;font-size:12px;padding:0 7px;border-radius:9px;background:var(--gold);color:#1b120b;margin-left:6px}
@media (max-width:760px){.three,.scr{grid-template-columns:1fr}.grid{grid-template-columns:1fr}}
"""


def screen_block(fn, title, desc, rows):
    tr = "".join(f"<tr><td><span class='n'>{n}</span>{H.escape(a)}</td><td>{H.escape(b)}</td></tr>" for n, a, b in rows)
    return (f"<div class='scr'><img src='{emb(os.path.join(OUT, fn), 720, 86)}' alt='{title}'>"
            f"<div><h3>{title}</h3><p>{H.escape(desc)}</p><table><tr><th>标注</th><th>借鉴自</th></tr>{tr}</table>"
            f"<p class='sub'>文件：{fn}（1080×1920）</p></div></div>")


def main():
    lol = "".join(fig(n, c) for n, c in LOL)
    ss = "".join(fig(n, c) for n, c in SS)
    scr = "".join(screen_block(*s) for s in SCREENS)
    page = f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>收藏卡界面调研</title><style>{CSS}</style></head><body><div class="wrap">
<div class="sub">X3 圣诞 · 球星卡 v7 · 2026-12-01</div>
<h1>收藏卡界面：LOL 纪念册 × SS 纪念卡牌 → 我方 4 屏效果图</h1>
<div class="quote">用户原话：「收藏卡系统的界面还没出，得竞品调研一下，根据我的了解LOL M\\SS都出过类似的系统界面，去看一手先然后做效果图」</div>
<p class="sub">「LOL M」= 英雄联盟手游，但它本身只有收藏室 / 收藏指南，<b>没有卡牌界面</b>；下面用的是英雄联盟官方集卡活动「天龙纪念册 / 星光纪念册」（LPL 典藏卡册要登录，只截到封面）。<b>待你确认是不是指这套。</b></p>

<h2>一句话结论</h2>
<div class="three">
<div class="card"><h3>LOL 纪念册：最值得借的 3 点</h3><ol>
<li><b>同一张卡面只换框 + 星数分档</b>：美术只出一张图（LOL_03 / LOL_10），和我们「只用现役 face1、逐档多一样东西」同路。</li>
<li><b>卡槽只显示最高档 + 里程条按「全卡槽≥某档」给奖</b>（LOL_02 / LOL_01）：就是 v7 的「只算最高档 + 系列木桶」。</li>
<li><b>编号是独立的视觉元素，还有收藏分、排行让编号能炫耀</b>（LOL_07 / LOL_09 / LOL_05）：对应 T3/T4 全球编号。</li></ol></div>
<div class="card"><h3>SS 纪念卡牌：最值得借的 3 点</h3><ol>
<li><b>套牌页 = 中央主视觉 + 两侧卡格 + 底部三档套装加成</b>（SS_01）：系列页骨架直接用。</li>
<li><b>未拥有暗化 + 写进度，集齐奖励每档一行「6/8」</b>（SS_03 / SS_06）：还差几张一眼可见。</li>
<li><b>罕贵度靠框、品质靠角标，两套信号分开</b>（SS_04 / SS_08）：小格子里也认得出档位。</li></ol></div>
</div>

<h2>我方效果图（4 屏）</h2>
<p class="sub">顶栏 / 页签 / 底栏 = 现役「酒馆回忆 › 纪念卡册」实机截图切片；卡面 = 现役纪念卡 face1 原图；档位效果 = v7 同一套（T2 折光 / T3 烫金编号 / T4 钢印 + 签名 / T5 1/1 彩虹框）。系列名、角色、称号都是示意。红色数字 = 借鉴来源。</p>
{scr}

<h2>待你定</h2>
<ol class="todo">
<li><b>「LOL M」是不是指端游的天龙 / 星光纪念册、LPL 典藏卡册？</b></li>
<li><b>入口</b>：A 酒馆回忆加第 3 页签（效果图做法）<span class="tag">推荐</span> / B 独立 HUD 入口 / C 并进纪念卡册当筛选页签</li>
<li><b>一期几张</b>：效果图按 v7 的 6 张；11-24 套卡草案是 12 张（普通 6 / 稀有 4 / 传说 2），12 张要改 3×4、系列页滚动</li>
<li><b>未获得卡</b>：A 原图压暗 + 获取途径（不用新图，同现役纪念卡册）<span class="tag">推荐</span> / B 真剪影（每张多一张图）</li>
<li><b>小格子里的档位信号</b>：卡面效果 + 档位标签 + 菱形点都上 <span class="tag">推荐</span> / 只靠卡面效果</li>
<li><b>获得弹窗要不要飞入演出</b>：现役 UIMemorialCardNew 没有动画，可复用 UIHeartDiary 的飞入</li>
<li><b>展示柜 / 分享</b>这期做不做</li>
</ol>

<h2>需要 AI 生图的部分（等你确认画什么，未生成）</h2>
<table><tr><th>部件</th><th>候选画法</th></tr>
<tr><td>系列主视觉横幅</td><td>6 位角色圣诞夜合影 / 只画雪夜酒馆场景 + 系列名</td></tr>
<tr><td>卡盒 / 卡包外观</td><td>圣诞礼盒式卡盒（盖上烫金系列徽记）/ 酒馆封蜡信封式卡包</td></tr>
<tr><td>T1~T5 档位徽记</td><td>标签和菱形点的正式切图</td></tr>
<tr><td>T5 1/1 彩虹边框</td><td>CSS 能做；要贴图就出一张框</td></tr>
<tr><td>获得弹窗背景光效</td><td>放射光 / 雪花粒子</td></tr>
<tr><td>（第 4 题选 B 时）剪影</td><td>每张卡一张剪影</td></tr></table>

<h2>LOL 纪念册 一手截图</h2>
<table><tr><th>维度</th><th>做法</th></tr>
<tr><td>页面层级</td><td>左侧书签：首页（任务 + 里程奖励）/ 纪念册（卡槽墙，分纪念卡 · 隐藏卡）/ 收藏榜 / 往期回顾；点卡槽 → 详情（大卡 + 按档库存）；开卡包独立页 → 结果弹窗</td></tr>
<tr><td>稀有度</td><td>白银 / 黄金 / 铂金 / 钻石 / 典藏：同卡面只换框色，1~4 星，典藏压编号（每卡面全服 1~2 万张、号唯一，特殊号段加分）</td></tr>
<tr><td>集齐进度</td><td>卡槽自动显示最高档；里程条按「全卡槽≥某档」领奖；未拥有原图淡化</td></tr>
<tr><td>动效</td><td>网页静态，只有开包翻卡；没有倾斜 / 视差</td></tr></table>
<div class="grid" style="margin-top:14px">{lol}</div>

<h2>SS 纪念卡牌 一手截图</h2>
<table><tr><th>维度</th><th>做法</th></tr>
<tr><td>页面层级</td><td>系列总览（左系列 + Progress，右 8 套牌）→ 套牌页（中央主视觉 + 两侧卡格 + Set Bonuses）；常驻 Trade / Packs / Inventory；背包分 Cards / Fragments / Fuse / Dismantle</td></tr>
<tr><td>稀有度</td><td>罕贵度 = 卡框（普银灰 / 金 / 钻银白尖角 + 紫底），品质 = 名字左侧圆标颜色；配置里框、框特效、卡面特效、背景特效分开配</td></tr>
<tr><td>集齐进度</td><td>已拥有显示最高罕贵度框；未拥有暗化 + 碎片 0/20；集齐奖励每档一行 6/8</td></tr>
<tr><td>动效</td><td>开包 5 张金框发光；融合「金 OR 钻」并排；视频里没看到倾斜 / 视差</td></tr></table>
<div class="grid" style="margin-top:14px">{ss}</div>

<h2>来源</h2>
<ul class="sub">
<li>LOL：lol.qq.com/act/a20240202collects/（本机 Chrome 实截，LOL_07 为页面模板填假数据）· lol.qq.com/act/a20220120collect/ · news.zhibo8.com/game/2023-11-10/654e1492b4380native.htm · TapTap 英雄联盟手游 4.2 收藏家系统帖</li>
<li>SS：官方 YouTube「Ultimate Tutorial for Card Collection」(QPsRVHmKOEI) 截帧 · state-of-survival.fandom.com/wiki/Card_Collection · 本地拆包缓存 souvenir_card_rarity.csv（11-19）</li>
<li>gamelab 不可用（11-26），未走拆包取图；Marvel Snap 沿用 11-24 竞品 md 文字结论。</li>
<li>文字真源：同目录 竞品界面调研.md；重出：_tools\\build_mockups.py → _tools\\build_report_html.py</li>
</ul>
</div></body></html>"""
    open(DST, "w", encoding="utf-8").write(page)
    print(DST, round(os.path.getsize(DST) / 1e6, 2), "MB")


if __name__ == "__main__":
    main()
