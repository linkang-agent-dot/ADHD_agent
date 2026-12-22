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
SCREENS = [  # 12-01 纯广度版（不升档）：5 屏
    ("效果图_1_收藏总览.png", "① 收藏总览",
     "信息重点 = 本期收了几张 / 各稀有度几张 / 还差哪几张；集齐里程 3 项；回收分余额 → 够换哪档卡包；开卡包入口；往期系列（集齐加成永久保留）+ 下期预告；本期集卡积分榜（特卡来源）",
     [("1", "收录数 + 各稀有度分计", "SS_06「Regular 6/8 · Golden 2/8」分档计数"), ("2", "本期系列横幅 + 进度", "SS_07 系列 Progress"), ("3", "还差哪几张（压暗 + 名字 + 稀有度）", "SS_03 未拥有暗化"), ("4", "集齐里程 3 项", "LOL_01 里程奖励 / SS_06 套装加成"), ("5", "回收分 → 够换哪档", "SS Dismantle 分解 / LOL 分解碎片"), ("6", "往期系列不下架", "LOL「往期回顾」"), ("7", "集卡积分榜", "LOL_05 收藏榜 + 排名奖励")]),
    ("效果图_2_系列页.png", "② 系列页",
     "按稀有度分区：传说 + 特卡同一行、稀有 4、普通 6；集齐里程放最上；没拿到的卡写获取途径和概率；已收录的卡角上记「重复 ×N 已回收」；底部按缺的稀有度推荐盒子 + 去开包",
     [("1", "集齐里程置顶", "SS_06 套装加成三档"), ("2", "重复 ×N 已回收", "SS_04 背包 ×数量角标"), ("3", "特卡独立一格（TOP3 / TOP20 / 抽奖）", "LOL_04 隐藏卡页"), ("4", "按稀有度分区", "SS_01 罕贵度靠框 + LOL_02 卡槽墙"), ("5", "缺卡 → 推荐盒子", "LOL_06 开卡包页保底文案"), ("6", "兑换走弹窗", "SS 背包内 Dismantle 页签")]),
    ("效果图_3_单卡详情.png", "③ 单卡详情",
     "去掉下一档属性和档位阶梯；大卡（虚线 = 深度视差 + Prizm 光效区）；编号 + 收录时间；固定属性；工艺标签；重复回收记录；回忆 / 动态卡面 / 展示 / 分享；底部 12 张位置条可左右切卡",
     [("1", "大卡 + 视差 / 光效", "v7 深度视差一节"), ("2", "编号 + 收录时间 + 固定属性", "LOL 典藏编号 / LOL_03 详情"), ("3", "工艺标签", "SS 配置里框 / 卡面特效分开配"), ("4", "重复回收记录", "SS 分解"), ("5", "回忆 / 动态 / 展示 / 分享", "X3 现役 UnlockContents + LOL 展示分享"), ("6", "本套位置条", "LOL_02 卡槽墙")]),
    ("效果图_4_开包结果弹窗.png", "④ 开包结果弹窗",
     "连开多个时依次翻开，稀有度越高演出越强（普通直接翻 / 稀有银光 / 传说金光柱 + 视差轻晃 / 特卡专属卡背全屏）；新卡写「NEW 收录」，重复写「+N 回收分」；最后汇总：新收录、回收分、系列进度和里程达成、积分榜名次",
     [("1", "多张并排翻开", "SS_02 开包 5 张"), ("2", "高稀有度居中放大 + 光", "SS_02 金框发光 / LOL_07 五档框"), ("3", "汇总（收录 / 回收 / 进度）", "SS_06 进度回显"), ("4", "演出分级", "LOL 开包翻卡"), ("5", "积分榜名次", "LOL_05 收藏榜")]),
    ("效果图_5_开卡包_抽卡道具.png", "⑤ 开卡包（新增）",
     "4 层盒子放一起：补给卡包 / 典藏礼盒 / 珍藏盒 / 至尊盒，每层写概率条、保底、特卡判定、价格或回收分；顶部直接显示回收分够换哪档；底部说明抽奖特卡只在珍藏 / 至尊盒判定",
     [("1", "回收分够换哪档", "SS Packs 页货币显示"), ("2", "零售包 / 礼盒（回收分可换）", "现实球星卡 Retail / Blaster"), ("3", "概率条 + 保底文案", "LOL_06 保底文案 / LOL_13 概率表"), ("4", "Hobby / 高端盒（只能买）", "现实球星卡 Hobby / Flawless"), ("5", "抽奖特卡说明", "合规：概率公示")]),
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
<h1>收藏卡界面：LOL 纪念册 × SS 纪念卡牌 → 我方 5 屏效果图（纯广度版）</h1>
<div class="quote">用户原话：「收藏卡系统的界面还没出，得竞品调研一下，根据我的了解LOL M\\SS都出过类似的系统界面，去看一手先然后做效果图」</div>
<p class="sub">「LOL M」= 英雄联盟手游，但它本身只有收藏室 / 收藏指南，<b>没有卡牌界面</b>；下面用的是英雄联盟官方集卡活动「天龙纪念册 / 星光纪念册」（LPL 典藏卡册要登录，只截到封面）。<b>待你确认是不是指这套。</b></p>

<h2>一句话结论</h2>
<div class="three">
<div class="card"><h3>LOL 纪念册：最值得借的 3 点</h3><ol>
<li><b>同一张卡面只换框 + 星数分档</b>：美术只出一张图（LOL_03 / LOL_10），和我们「只用现役 face1、稀有度靠工艺和框区分」同路。</li>
<li><b>卡槽只显示最高档 + 里程条按「全卡槽≥某档」给奖</b>（LOL_02 / LOL_01）：12-01 起我方不升档，只借里程条的形式（集齐普通 / 稀有 / 全套）。</li>
<li><b>编号是独立的视觉元素，还有收藏分、排行让编号能炫耀</b>（LOL_07 / LOL_09 / LOL_05）：对应传说卡全球编号 + 特卡编号。</li></ol></div>
<div class="card"><h3>SS 纪念卡牌：最值得借的 3 点</h3><ol>
<li><b>套牌页 = 中央主视觉 + 两侧卡格 + 底部三档套装加成</b>（SS_01）：系列页骨架直接用。</li>
<li><b>未拥有暗化 + 写进度，集齐奖励每档一行「6/8」</b>（SS_03 / SS_06）：还差几张一眼可见。</li>
<li><b>罕贵度靠框、品质靠角标，两套信号分开</b>（SS_04 / SS_08）：小格子里也认得出档位。</li></ol></div>
</div>

<h2>我方效果图（5 屏 · 12-01 改为纯广度）</h2>
<div class="quote">12-01 用户：「收藏卡建议是不做升档，就是纯广度，多出来的就回收，回收可以换抽卡的道具」「酒馆那块可以再根据没有升级再优化一下界面」⇒ 删掉升档弹窗和 T1~T5 档位阶梯，按「收集广度」重排每屏信息重点；新增开卡包页。旧 4 屏备份在 <code>_bak3_20261201_png</code> 目录。</div>
<p class="sub">顶栏 / 页签 / 底栏 = 现役「酒馆回忆 › 纪念卡册」实机截图切片；卡面 = 现役纪念卡 face1 原图；稀有度工艺 = v7 同一套（普通原样 / 稀有 Refractor 银边 / 传说 Prizm + 编号 + 首发钢印 / 特卡 Superfractor + 签名）。系列名、角色、称号都是示意。红色数字 = 借鉴来源。</p>
{scr}

<h2>待你定</h2>
<ol class="todo">
<li><b>「LOL M」是不是指端游的天龙 / 星光纪念册、LPL 典藏卡册？</b></li>
<li><b>入口</b>：A 酒馆回忆加第 3 页签（效果图做法）<span class="tag">推荐</span> / B 独立 HUD 入口 / C 并进纪念卡册当筛选页签</li>
<li><b>回收放哪</b>：A 重复卡开到就自动转分，兑换做成总览 / 系列页里的弹窗，不单开一屏 <span class="tag">推荐</span> / B 重复卡先进背包，系列页「一键回收」</li>
<li><b>未获得卡</b>：A 原图压暗 + 获取途径和概率（不用新图）<span class="tag">推荐</span> / B 真剪影（每张多一张图）</li>
<li><b>开包演出分级</b>：普通直接翻 / 稀有银光 / 传说金光柱 + 视差 / 特卡专属卡背全屏 <span class="tag">推荐</span>；首次传说 / 特卡不可跳过</li>
<li><b>展示到主页 / 分享</b>这期做不做</li>
</ol>
<p class="sub">数值（盒子概率、价格、回收分、属性）的拍板题在 v7 页面 ⑧ 里，这里只放界面题。</p>

<h2>需要 AI 生图的部分（只列要画什么，未生成）</h2>
<table><tr><th>部件</th><th>要画什么（候选）</th></tr>
<tr><td>补给卡包</td><td>酒馆封蜡纸包 / 牛皮纸信封，系列徽记封蜡；朴素、暖棕</td></tr>
<tr><td>典藏礼盒</td><td>浅蓝银色圣诞礼盒，丝带 + 雪花压纹；比补给包精致一档</td></tr>
<tr><td>珍藏盒</td><td>金色硬盒，盖上烫金系列徽记，侧面露出卡边；质感接近实体 Hobby 盒</td></tr>
<tr><td>至尊盒</td><td>黑金皮质珠宝箱式，内衬丝绒、中间金色徽章锁扣；最贵气（注意：不做黑金蚀刻纹样）</td></tr>
<tr><td>特卡专属卡背</td><td>金色漩涡底 + 彩虹外圈 + 中央「1/1」徽记（CSS 示意已在 v7 页面）</td></tr>
<tr><td>系列主视觉横幅</td><td>雪夜酒馆场景 + 系列名「雪夜童话」，人物待定</td></tr>
<tr><td>开包背景光效</td><td>放射光 / 雪花粒子，按稀有度分银 / 金 / 彩三套</td></tr></table>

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
