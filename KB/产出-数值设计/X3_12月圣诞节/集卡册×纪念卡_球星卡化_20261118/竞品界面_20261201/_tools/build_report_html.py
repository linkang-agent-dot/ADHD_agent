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
SCREENS = [  # 12-02 最新拍板版（巴洛克雕花特卡陈列台 · 去冗余文案/概率 · 屏⑤去底框 · 屏⑧突出卡编号）：7 屏
    ("效果图_1_收藏总览.png", "① 收藏总览（极简聚焦 · 3 角色高概念超凡特卡殿堂）",
     "按 12-03 拍板精简首屏结构（暂不做收藏度勋章条，同时去掉与系列页重复的 3 个小进度条）：直接以更大更舒展的本期系列主视觉横幅开篇，紧接本期跨服积分榜与巴洛克宝石 3 超凡特卡陈列台（夜玫瑰-星穹王座 / 弗莱彻-壁炉秘语 / 柳柳-极光灵鹿），底部保留往期系列入口。",
     [("1", "雪夜童话原生大横幅 + 3 超凡特卡扇形叠卡", "SS_07 系列 Progress + X3 纪念卡金框"), ("2", "本期积分榜 + 巴洛克雕花宝石 3 超凡特卡陈列台（3 角色独立高概念原画）", "LOL_05 收藏榜 + 12-03 高概念特卡拍板"), ("3", "往期系列永久保留（极简精炼，去冗余入口与预告）", "LOL「往期回顾」")]),
    ("效果图_2_系列页.png", "② 系列页（3 超凡特卡置顶 · 英雄-xxxx 卡名 · 点击灰卡预览）",
     "顶部保留 3 档集齐里程写清完整 BUFF；3 位不同角色高概念超凡特卡置顶展示；下方 15 张非特卡去掉「重复已回收」角标、未拥有灰卡去概率仅留锁图标（原型中点击灰卡直接弹出未获取高清预览与补齐入口），下方统一使用正式卡片名（英雄-xxxx）；底部极简居中「去开包」。",
     [("1", "非特卡集齐里程置顶（写清全兵种攻击 +1.0% / +1.5% / +4.4%+称号）", "SS_06 套装加成三档"), ("2", "巴洛克雕花宝石 3 超凡特卡陈列台（3 位不同角色 + 清晰 BUFF）", "12-03 三角色独立高概念拍板"), ("3", "传说区（正式卡名「英雄-xxxx」，去掉重复角标，灰卡点击预览）", "LOLM 灰卡补齐预览 + 12-03 拍板"), ("4", "稀有 / 普通分区（按工艺框清晰区分）", "LOL_02 卡槽墙"), ("5", "底部极简居中「去开包（持有 ×4）」按钮（仅持包时出现）", "12-02 极简底栏拍板")]),
    ("效果图_3_单卡详情.png", "③ 单卡详情（超宽 1340px 沉浸场景 + GRFal 2.5D 真深度 · 去底部位置条）",
     "按 12-03 拍板移除底部 15 张位置横条，将上方全宽圣诞集市沉浸场景扩高至 1340px（占屏近 70%，对标超哥 UIMemoryMain 实机视频）；接入 GRFal Depth Anything V2 真深度图驱动 2.5D 立体景深，下方干净收口到编号、属性与「回忆 1 / 动态卡面 / 分享卡片」。",
     [("1", "1340px 超大场景化画幅 + GRFal 实产深度图驱动 2.5D 景深 + 纯净预览开关", "超哥现役 UIMemoryMain MP4 + GRFal Depth Anything V2"), ("2", "编号 + 收录时间 + 高亮固定属性", "UIMemoryMain 底部属性条 + LOL 典藏编号"), ("3", "工艺金属标签（含 GRFal 2.5D 深度）", "SS 配置里框 / 卡面特效分开配"), ("4", "重复回收记录与非特卡全套提示", "SS 分解"), ("5", "回忆 1 / 动态卡面 / 分享卡片（已去掉底部位置横条与展示到主页）", "12-03 极简拍板")]),
    ("效果图_4_开包结果弹窗.png", "④ 开包结果弹窗（横划撕包 + 重复卡转化光丝飞入右上角回收分）",
     "吸收 LOLM 传奇图集开包体验：屏⑤选盒后先经「横划撕开卡包封蜡」与概率金光升档暴击，再展开 5 张翻牌；抽到重复卡时当场生成翠金流光飞向右上角「回收分 92（+6 飞入）」胶囊，正向安抚零落差。",
     [("1", "5 张一期新卡翻开 + 重复卡当场转化翠金光丝飞向右上角回收分", "LOLM 传奇图集重复转万能碎片飞光"), ("2", "高稀有度居中放大 + 暖金光柱（GPT 圣诞集市夜玫瑰）", "SS_02 金框发光 / LOL_07 五档框"), ("3", "木纹羊皮卷汇总（收录 / 回收 / 进度）", "SS_06 进度回显 + 现役 UIMemoryNew"), ("4", "3 种超凡特卡与常规卡演出分级说明", "LOL 开包翻卡"), ("5", "当前积分与跨服排名进账（去分数线）", "LOL_05 收藏榜")]),
    ("效果图_5_开卡包_抽卡道具.png", "⑤ 开卡包（极简 4 套 3D 实物卡盒 · 右上 % 查概率）",
     "按 12-03 拍板彻底去噪：回收分条去掉「够换 xxx」提示；4 套卡盒去掉价格额度、保底文案、百分比数字与三色进度条，统一收口到顶部右上角独立「% 概率」按钮弹窗查阅；每个卡盒仅保留自然简明的产出描述（如「小概率获取传说卡」），右侧「开 1 个 / 开 10 个」居中舒展排布。",
     [("1", "极简回收分条（当前回收分 + 兑换按钮，去「够换 xxx」）+ 右上「% 概率」公示按钮", "SS Packs 页货币条 + 合规概率收口弹窗"), ("2", "补给卡包（3D 封蜡牛皮包 · 自然产出描述）", "现实球星卡 Retail"), ("3", "典藏礼盒（3D 银蓝雪花礼盒 · 自然产出描述）", "现实球星卡 Blaster"), ("4", "珍藏盒 / 至尊盒（去价格额度、保底与进度条，舒展排布）", "现实球星卡 Hobby / Flawless + 12-03 极简拍板")]),
    ("效果图_6_分享卡片界面.png", "⑥ 极简分享收藏卡界面（拥有者档案 + 英雄专属特殊签名展区）",
     "按 12-02 拍板升级为典藏黑金双框荣耀海报：上方超大 TOP3 至尊特卡自带卡面 24K 手写特殊签名与拥有者印记；下方左右双栏清晰呈现「左：拥有者档案（S330 · 暗夜舰长 + 唯一编号 No. 001 · 1 OF 1）」与「右：英雄专属特殊签名展区（24K 液态烫金手写 Night Rose + 火漆认证印）」；底部留 4 枚游戏内频道图标与唯一居中鎏金按钮「保存海报图片」。",
     [("1", "典藏黑金海报主体（超大签名特卡 + 拥有者认证档案 + 英雄专属特殊签名展区）", "12-02 拥有者与特殊签名拍板 + GRFal 24K 烫金真迹"), ("2", "4 枚清爽游戏内频道图标（发出后效果见屏⑧）", "现役 UISharePopup.cs"), ("3", "唯一居中大按钮「保存海报图片」（离屏 RenderTexture）", "端外晒卡保存 PNG")]),
    ("效果图_8_聊天频道卡片展示.png", "⑧ 实际聊天频道卡片展示（重点突出卡编号：图 + 编号 + 名称）",
     "按 12-02 拍板极简呈现：聊天室内采用 X3 真实航海聊天背景与气泡，分享卡片去掉排名角标、属性与杂项，仅保留「大卡图 + 重点放大的红金编号铭牌（No. 001 · 1 OF 1）+ 集卡名称（雪夜童话 · 夜玫瑰）」；点击卡片直接弹出高清大图放大查看。",
     [("1", "极简竖卡气泡（大卡图 + 重点红金编号铭牌 No. 001 · 1 OF 1 + 集卡名称，点击放大）", "现役 UIShareHeroSkinUnit 结构 + 12-02 编号视觉重点拍板"), ("2", "真实盟友互动气泡与 X3 原生表情包（零违和临场感）", "现役 Chat/ui_chat_bg_1 + img_cm_emoji_Worship")]),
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
    return (f"<div class='scr'><img src='{emb(os.path.join(OUT, fn), 900, 90)}' alt='{title}' style='cursor:zoom-in' onclick=\"openLB(this.src,'{H.escape(title)}')\">"
            f"<div><h3>{title}</h3><p>{H.escape(desc)}</p><table><tr><th>标注</th><th>借鉴自</th></tr>{tr}</table>"
            f"<p class='sub'>文件：{fn}（1080×1920，点击图片可全屏放大）</p></div></div>")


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

<h2>我方效果图（6 屏 · X3 原生 UI 重绘版 · 一期 15 张新英雄 + 分享页）</h2>
<div class="quote">12-02 拍板更新：① 屏①去「还差几张」与「下期预告」，跨服榜置顶于往期之上、去分数线仅留积分排名与特卡；② <b>特卡独立加成并单独列示</b>（不占 15 张全套里程）；③ 屏③对照现役 <code>UIMemoryMain</code> 实机视频新增右上「纯净预览」开关、移除「展示到主页」；④ 新增 <b>屏⑥分享收藏卡界面</b>（复用 <code>UISharePopup</code> + <code>UIShareHeroSkinUnit</code>）与 <b>屏⑦签名卡 Unity UGUI 8 层实现拆解</b>。</div>
<p class="sub">分辨率：1080×1920（全图支持点击缩放或在新标签页看原图）。红色数字 = 竞品借鉴与设计来源。</p>
{scr}

<h2>签名卡 Unity UGUI 实现细节 & 对照现役实机视频复用方案</h2>
<div class="quote">结合现役 <code>UIMemoryMain</code> / <code>UIMemoryNew</code> 实机录屏与 X3 客户端真源实查（<code>UIMemorialCardTemplate</code> / <code>UIMemoryFrameAnim</code> / <code>Coffee.UIEffects.UIShiny</code> / <code>UIShareHeroSkinUnit</code>），签名卡采用 <b>L0~L7 全解耦 8 层 Prefab</b>：原画/动态、棱镜+人脸保护 Mask、独立工艺框、<b>独立手写签名层（可配避让坐标 + 0.6s 笔画擦出 + 烫金扫光）</b>、动态编号铭牌、钢印角标互不烤死，支持列表/详情/分享三档 LOD 降级与换期零代码。</div>
<figure style="margin:14px 0"><img src="{emb(os.path.join(OUT, '效果图_7_签名卡UI分层实现图.png'), 1440, 90)}" alt="签名卡 Unity UGUI 8 层分层架构与实现细节" style="cursor:zoom-in" onclick="openLB(this.src,'⑦ 签名卡 Unity UGUI 8 层分层架构与实现细节')"><figcaption><b>效果图_7_签名卡UI分层实现图</b> · 左侧真实素材爆炸分层 + L5 签名层特写；右侧 Unity Prefab 节点栈与现役视频复用清单（点击放大查看原图）</figcaption></figure>
<table>
<tr><th>层级 / 模块</th><th>Unity 组件与 Shader 方案</th><th>X3 现役真源锚点 & 性能/合规边界</th></tr>
<tr><td><b>L0 3D 倾斜驱动</b></td><td><code>UICollectCardTilt</code> 读陀螺仪 / 手指拖拽（钳制 ±12°），写 <code>_TiltOffset</code></td><td>仅单卡详情开启；用 <code>MaterialPropertyBlock</code> 禁列表 <code>new Material</code></td></tr>
<tr><td><b>L2 人物底图 / 动态</b></td><td>静态 <code>DK_ImageBig</code> + 详情 <code>VideoRoot</code> 循环 MP4；列表按需走 20 帧图集</td><td>直接复用 <code>UIMemorialCardTemplate.PlayConfiguredDynamic</code> 与 <code>UIMemoryFrameAnim</code>（0.58MB 零硬解）；关窗必调 <code>HideEmbedVideo</code></td></tr>
<tr><td><b>L3 棱镜 + 人脸 Mask</b></td><td><code>UI/CollectCardPrizmHolo.shader</code>（彩虹 LUT + 径向人脸保护遮罩）</td><td>基于现役 <code>UIShiny.shader</code> 扩展；五官区折光自动压低至 20% 防糊脸</td></tr>
<tr><td><b>L4 独立工艺外框</b></td><td>5 档全分离 <code>DK_Frame</code> PNG，高档叠 <code>Coffee.UIEffects.UIShiny</code></td><td>普通/稀有/传说/TOP20/TOP3 五档外框与底图完全解耦</td></tr>
<tr><td><b>L5 ★ 手写签名层</b></td><td><code>512×256</code> 白字透明 PNG（<code>DK_Signature</code>）+ <code>SignatureAnchor(x,y,scale)</code> + <code>CollectCardSignatureFoil.shader</code></td><td>内建 1px 暗描边+1.5px 投影防亮暗底不可读；开卡/进详情 0.6s 按 UV/StrokeRamp 亲笔写出，写完切入烫金扫光；TOP3 可选配 <code>SIGNED FOR + 玩家名</code></td></tr>
<tr><td><b>L6~L7 铭牌与钢印</b></td><td>底部大铭牌 + <code>TFWText (Gradient2)</code> 动态编号；<code>1ST</code>/<code>VIDEO</code>/<code>TOP3</code> 独立子节点</td><td>全节点化不烤图，原生支持多语言和换期零改图</td></tr>
<tr><td><b>聊天分享与海报导出</b></td><td>聊天气泡复用结构化协议卡；保存海报走临时 <code>RenderTexture(1080×1920)</code></td><td>仿 <code>UIShareHeroSkinUnit.cs</code> + <code>UISharePopup.cs</code>，只传 ID/编号零带宽零 UGC 审核风险；点击气泡直达动态详情</td></tr>
</table>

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
</div>
<div id="lb" onclick="this.style.display='none'" style="display:none;position:fixed;inset:0;z-index:9999;background:rgba(8,6,4,.92);align-items:center;justify-content:center;flex-direction:column;padding:20px;cursor:zoom-out">
  <img id="lb-img" src="" alt="" style="max-width:95vw;max-height:88vh;border-radius:10px;box-shadow:0 0 36px rgba(0,0,0,.8)">
  <div id="lb-cap" style="margin-top:10px;color:#e9b75c;font-size:15px"></div>
</div>
<script>
function openLB(src, t){{var d=document.getElementById('lb');document.getElementById('lb-img').src=src;document.getElementById('lb-cap').textContent=t+'（点击任意处关闭）';d.style.display='flex';}}
document.addEventListener('keydown',function(e){{if(e.key==='Escape')document.getElementById('lb').style.display='none';}});
</script>
</body></html>"""
    open(DST, "w", encoding="utf-8").write(page)
    print(DST, round(os.path.getsize(DST) / 1e6, 2), "MB")


if __name__ == "__main__":
    main()
