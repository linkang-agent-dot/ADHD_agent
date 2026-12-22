# -*- coding: utf-8 -*-
"""生成「X3 周年庆 块A 进度与待办」自包含 HTML（图片全部 base64 内嵌，可单文件转发）

依据 CLAUDE.md「HTML 图片交付铁律」：所有 <img> 必须是内嵌 data URI，无本机路径，
复制到隔离目录后仍能完整渲染。
"""
import base64, io, os, sys
from PIL import Image

sys.stdout.reconfigure(encoding="utf-8")
KB = r"C:\ADHD_agent\KB\产出-数值设计\X3_周年庆"
OUT = os.path.join(KB, "_块A_进度与待办_20260824.html")


def embed(rel, maxw=1000, quality=82):
    """读图 → 等比缩到 maxw → 转 JPEG(无 alpha) 或 PNG(有 alpha) → base64 data URI"""
    p = os.path.join(KB, rel)
    im = Image.open(p)
    has_alpha = im.mode in ("RGBA", "LA") and im.getchannel("A").getextrema()[0] < 255
    if im.width > maxw:
        h = round(im.height * maxw / im.width)
        im = im.resize((maxw, h), Image.LANCZOS)
    buf = io.BytesIO()
    if has_alpha:
        im.convert("RGBA").save(buf, "PNG", optimize=True)
        mime = "image/png"
    else:
        im.convert("RGB").save(buf, "JPEG", quality=quality, optimize=True)
        mime = "image/jpeg"
    b = buf.getvalue()
    print("  内嵌 %-40s %s  %.0fKB" % (os.path.basename(rel), im.size, len(b) / 1024))
    return "data:%s;base64,%s" % (mime, base64.b64encode(b).decode())


IMG = {
    "islands": embed(r"美术_W4海盗巡航\_岛屿件拼图预览.png", 1000),
    "board": embed(r"美术_W4海盗巡航\_背景叠岛屿预览.png", 420),
    "items": embed(r"美术_周年道具图标\_道具图标拼图预览.png", 1000),
    "cards": embed(r"美术_周年纪念卡道具图标\_纪念卡道具图标_对比预览.png", 1000),
    "title": embed(r"美术_周年头衔框\_对比预览.png", 700),
    "frost": embed(r"美术_周年头衔框\_两端方向对比.png", 560),
    "v3d": embed(os.path.join('美术_周年头衔框', '凌霜_v3细化', '_v3d终选对比.png'), 620),
    "liuliu": embed(os.path.join('美术_周年头衔框', '柳柳_两端方向', '_小尺寸可读性检查.png'), 760),
    "crown_liuliu": embed(os.path.join('美术_周年头衔框', '皇冠三档', '_liuliu_三档对比.png'), 700),
    "crown_frost": embed(os.path.join('美术_周年头衔框', '皇冠三档', '_frost_三档对比.png'), 700),
    "crown_small": embed(os.path.join('美术_周年头衔框', '皇冠三档', '_liuliu_小尺寸可读性检查.png'), 1000),
    "box_pair": embed(os.path.join('C:/ADHD_agent/KB/产出-本地化与美术/X3/周年+万圣皮肤首帧图/开箱活动_凌霜柳柳双套宝箱', '00_双套背景与宝箱搭配验收总览.png'), 1000),
    "table3": embed(os.path.join('C:/ADHD_agent/KB/产出-本地化与美术/X3/周年+万圣皮肤首帧图/开箱活动_凌霜柳柳双套宝箱', '05_底部承托面', '_三张对照.png'), 560),
    "live_before": embed('_实机_福箱池1.png', 430),
    "live_after": embed('_实机_福箱池1_凌霜.png', 430),
}

HTML = """<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>X3 周年庆 · 块A 进度与待办</title>
<style>
:root{--bg:#12141a;--card:#1a1d26;--card2:#212533;--bd:#2c3140;--tx:#dfe3ec;--dim:#8b93a7;
--gold:#e0b64f;--ok:#3fbf7f;--warn:#e8a33d;--bad:#e05a5a;--blue:#5b9cf0;}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--tx);
font:15px/1.7 -apple-system,"Segoe UI","Microsoft YaHei",sans-serif;}
.wrap{max-width:1180px;margin:0 auto;padding:28px 20px 80px}
h1{font-size:26px;margin:0 0 6px;letter-spacing:.5px}
h1 span{color:var(--gold)}
.sub{color:var(--dim);font-size:13px;margin-bottom:22px}
h2{font-size:19px;margin:38px 0 14px;padding-left:11px;border-left:4px solid var(--gold)}
h3{font-size:15px;margin:22px 0 9px;color:var(--gold);font-weight:600}
.bar{display:flex;flex-wrap:wrap;gap:10px;margin:18px 0 6px}
.chip{background:var(--card);border:1px solid var(--bd);border-radius:7px;padding:9px 13px;font-size:13px}
.chip b{color:var(--tx)}
.chip .k{color:var(--dim);margin-right:6px}
.card{background:var(--card);border:1px solid var(--bd);border-radius:10px;padding:16px 18px;margin:14px 0}
.tblwrap{overflow-x:auto;-webkit-overflow-scrolling:touch}
table{border-collapse:collapse;width:100%;font-size:13.5px;min-width:560px}
th,td{border:1px solid var(--bd);padding:7px 10px;text-align:left;vertical-align:top}
th{background:var(--card2);color:var(--gold);font-weight:600;white-space:nowrap}
td code,p code,li code{background:#0d0f14;color:#9fd0ff;padding:1px 5px;border-radius:4px;font-size:12.5px}
.ok{color:var(--ok);font-weight:600}.warn{color:var(--warn);font-weight:600}
.bad{color:var(--bad);font-weight:600}.dim{color:var(--dim)}
ul{margin:8px 0 8px 4px;padding-left:20px}li{margin:5px 0}
.imgbox{background:#0d0f14;border:1px solid var(--bd);border-radius:9px;padding:12px;margin:12px 0}
.imgbox img{display:block;max-width:100%;height:auto;margin:0 auto;border-radius:5px}
.cap{color:var(--dim);font-size:12.5px;margin-top:9px;text-align:center}
.two{display:flex;gap:14px;flex-wrap:wrap}
.two>div{flex:1 1 320px;min-width:0}
.note{border-left:3px solid var(--blue);background:#161b26;padding:11px 14px;border-radius:0 7px 7px 0;margin:12px 0;font-size:13.5px}
.danger{border-left-color:var(--bad);background:#231519}
.q{border-left-color:var(--gold);background:#221d12}
.pill{display:inline-block;font-size:11.5px;padding:1px 8px;border-radius:20px;border:1px solid var(--bd);color:var(--dim);margin-left:6px}
.pill.g{border-color:#2c5f43;color:var(--ok)}.pill.y{border-color:#6b5323;color:var(--warn)}
.pill.r{border-color:#6b2f2f;color:var(--bad)}
footer{margin-top:46px;padding-top:16px;border-top:1px solid var(--bd);color:var(--dim);font-size:12.5px}
</style></head><body><div class="wrap">

<h1>X3 <span>周年庆</span> · 块A 进度与待办</h1>
<div class="sub">块A = 核心模块（福箱开箱 / 大富翁族 / 扭蛋 / 签到 / 外圈内圈 / BP）　·
块B（累充·周卡·每日礼包·酒馆·装饰·许愿池·拜访·抢购）由另一会话并行推进　·
D0 = 2026-08-28，4 周　·　快照时间 2026-08-24</div>

<div class="bar">
<div class="chip"><span class="k">分支</span><b>feature/anniversary-festival-20260824</b></div>
<div class="chip"><span class="k">已推</span><b class="ok">origin/dev_festival @ b928c47b</b></div>
<div class="chip"><span class="k">本地导表</span><b class="ok">exit 0</b></div>
<div class="chip"><span class="k">跨分支查号</span><b class="ok">0 撞号</b> <span class="dim">(dev + dev_festival 双查)</span></div>
<div class="chip"><span class="k">收口扫描</span><b class="ok">八项全绿</b></div>
<div class="chip"><span class="k">i18n</span><b class="ok">43 key 已补齐</b> <span class="dim">(16 语)</span></div>
<div class="chip"><span class="k">美术</span><b class="ok">福箱双套+桶面+头衔框×6 已注册</b></div>
<div class="chip"><span class="k">实机</span><b class="ok">3080 本地服已验</b> <span class="dim">(福箱凌霜期)</span></div>
<div class="chip"><span class="k">本地化</span><b class="ok">+32 key × 16 语</b></div>
<div class="chip"><span class="k">卡点</span><b class="bad">等 Unity Save And Generate Code</b></div>
<div class="chip"><span class="k">Jolt 导表</span><b class="bad">未触发</b> <span class="dim">(172.20.110.33:8901 超时)</span></div>
</div>

<h2>一、配置：已完成</h2>

<h3>① 福箱开箱 ×2 池 <span class="pill g">闭环</span></h3>
<div class="tblwrap"><table>
<tr><th>池</th><th>AO</th><th>ContentID</th><th>奖池 / 阶段奖 / 榜</th><th>大奖</th><th>回收</th></tr>
<tr><td>W1-W2 凌霜</td><td><code>101031</code></td><td>ActvCrafting <code>1518</code></td>
<td>CraftingReward <code>117</code>｜OtherReward <code>1017</code>｜RankCfg <code>2010/2011</code></td>
<td class="ok">5304302 鎏金纪年·凌霜（真皮）</td><td class="dim">不配</td></tr>
<tr><td>W3-W4 柳柳</td><td><code>101032</code></td><td>ActvCrafting <code>1519</code></td>
<td>CraftingReward <code>118</code>｜OtherReward <code>1018</code>｜RankCfg <code>2012/2013</code></td>
<td class="warn">占位（柳柳二周年皮未建）</td><td class="ok">配在这期</td></tr>
</table></div>
<div class="note">配套：<code>RuleTips 16061</code>（正文逐条改语义，未照抄马戏）·
<code>PlayerTitle 108「星辉之冠」</code> + <code>Item 82012</code> ·
四榜 32 条档位奖 · Reward 段 <code>62001-62318</code></div>

<h3>② 大富翁族 ×12 个活动 <span class="pill g">闭环</span></h3>
<div class="tblwrap"><table>
<tr><th>期</th><th>大富翁 AO</th><th>岛屿组</th><th>事件组</th><th>阶段奖组</th><th>纪念卡</th><th>集市</th></tr>
<tr><td>W1 凌霜</td><td><code>102806</code></td><td>5</td><td>223-230</td><td>105</td><td class="ok">180084 月下定心</td><td><code>101348</code> 12 SKU</td></tr>
<tr><td>W2 赛米拉</td><td><code>102805</code></td><td>7</td><td>239-246</td><td>106</td><td class="ok">180085 星海私宴<span class="pill g">本次补建</span></td><td><code>101349</code> 11 SKU</td></tr>
<tr><td>W3 柳柳</td><td><code>102807</code></td><td>8</td><td>247-254</td><td>107</td><td class="ok">180087 周年私誓</td><td><code>101350</code> 11 SKU</td></tr>
<tr><td>W4 海盗</td><td><code>102809</code></td><td>9</td><td>255-262</td><td>108 <span class="warn">仅5档</span></td><td class="bad">未建</td><td><code>101351</code> 10 SKU</td></tr>
</table></div>
<div class="tblwrap"><table>
<tr><th>模块</th><th>数量</th><th>AO</th><th>关键配置</th><th>iGame 提单</th></tr>
<tr><td>大富翁</td><td>4</td><td>102806 / 102805 / 102807 / 102809</td><td>全挂子 hub <code>147</code>；回收只在 W4</td><td class="warn">各 1 单（4）</td></tr>
<tr><td>巡游集市</td><td>4（一周一套）</td><td>101348-101351</td><td>绑各期 voyage，<code>DurationType=2</code></td><td class="ok">0 单</td></tr>
<tr><td>拼图</td><td>2（各 14 天）</td><td>101833 / 101834</td><td>ActvPuzzle 1833/1834｜<b>TC 1833/1834 即开关</b></td><td class="ok">0 单</td></tr>
<tr><td>巡游BP</td><td>2（14+14）</td><td>102257 / 102258</td><td>满级 <b>20级×1500=30000</b>｜专属三轨｜付费包 130057-060</td><td class="warn">各 1 单（2）</td></tr>
</table></div>
<div class="note"><b>提单合计 6 单</b>（不是 12）。判据是<b>谁控制开关</b>：有绑定行 → 宿主控制；填了真 TC → TC 即开关；
TC=0 且无绑定 → 才要 iGame 部署。</div>

<h3>④ 珍宝集市 ×2（勋章出口） <span class="pill g">闭环</span></h3>
<div class="tblwrap"><table>
<tr><th>期</th><th>AO</th><th>ContentID</th><th>窗口</th><th>纪念卡 SKU</th><th>回收</th></tr>
<tr><td>期1</td><td><code>101346</code></td><td>ActvExchange <code>1346</code></td><td>W1-W2 跟凌霜池</td><td class="ok">180084 月下定心</td><td class="dim">不配</td></tr>
<tr><td>期2</td><td><code>101347</code></td><td>ActvExchange <code>1347</code></td><td>W3-W4 跟柳柳池</td><td class="ok">180087 周年私誓</td><td class="ok">1227,2022</td></tr>
</table></div>
<div class="note"><b>勋章闭环通了</b>：福箱 1518/1519 产出 <code>1227 周年纪念勋章</code> → 珍宝集市 1346/1347 消耗 → 期2 结束回收。<br>
各 14 SKU，Sort 全部显式填且无重复（马戏那边有 998 撞两次、还有顶级大奖 Sort=0 排到最末的已知错误）。
<b>丢掉了马戏的第二张卡 SKU</b>（134315 鎏金魅影）—— 周年每期只一张卡，且 180084 在两分支上是两张不同的卡。</div>

<h3>⑤ W4 海盗期核心线：外圈内圈 + 门票阶梯 <span class="pill g">闭环</span></h3>
<div class="tblwrap"><table>
<tr><th>模块</th><th>AO</th><th>ContentID</th><th>关键配置</th><th>提单</th></tr>
<tr><td>周年寻宝（拓荒者之城）</td><td><code>103103</code></td><td>ActvPioneerCity <code>81002</code></td>
<td>外圈消耗 <b>1228</b>／内圈 1208 彩虹星｜外圈组 101／内圈组 201｜榜 <code>2014</code>｜RuleTips <code>40011</code></td><td class="warn">1 单</td></tr>
<tr><td>门票阶梯</td><td><code>103104</code></td><td><code>709</code>（= ChainPack 709）</td>
<td>Pack <code>81323-81325</code> + Reward 组 <code>81323-81325</code></td><td class="ok">0 单（绑定）</td></tr>
</table></div>
<div class="note">清掉两处马戏残留：<code>c51 ActivityBoundPacks</code>（绑的是马戏豪礼包）、ChainPack 的 <code>DK_video_circus_ticket</code>。<br>
<b>踩坑</b>：3 个礼包的 <code>content</code> 指向同名 Reward 组，我只建 Pack 没建组 → 导表
<code>depend_keys: {81323,81324,81325} not existed</code>。补组时又发现源组里有马戏专属外显
<code>80116 欢庆之环头像框</code>(档2) / <code>15476 喝彩表情</code>(档3)，按「未建不顶位」丢掉 ——
<b>那两个位子正是「后面头像框、表情要塞进来」的地方</b>。</div>

<h3>⑥ 头衔 ×2 · 成就礼包 44 包 · 扭蛋/庆功/签到 · 三条付费链 <span class="pill g">本轮新增</span></h3>
<div class="tblwrap"><table>
<tr><th>模块</th><th>AO</th><th>ContentID</th><th>关键</th><th>提单</th></tr>
<tr><td>头衔 ×2</td><td>—</td><td>—</td><td><code>PlayerTitle 108</code>星辉之冠(凌霜·池1) / <code>109</code>盛宴之冠(柳柳·池2) + Item 82012/82013</td><td>—</td></tr>
<tr><td>成就礼包</td><td>—</td><td>AchievePack 107/108/109/111</td><td><b>44 个 Pack 2801030-2801073</b>，四期各带本期卡；主数据名已去马戏词</td><td>—</td></tr>
<tr><td>扭蛋机 ×2</td><td><code>101033 / 101035</code></td><td>ActvCircusGacha 8203/8204</td><td>奖池 82013-82016；付费池 1207→<b>1228</b></td><td class="warn">2 单</td></tr>
<tr><td>庆功宴 ×2</td><td><code>101034 / 101036</code></td><td>ActvScoreMulti 723/724</td><td>积分组 7231/7241；阶段榜 2015/2016</td><td class="ok">0 单（绑扭蛋机）</td></tr>
<tr><td>签到 ×2</td><td><code>101408 / 101409</code></td><td>ActvLogin 1408/1409</td><td>Reward 62901-62904；日常发 1226 钥匙、第7天加本期卡</td><td class="warn">2 单</td></tr>
<tr><td><b>付费连锁链 ×3</b></td><td>—</td><td>ChainPack <b>711 / 712 / 713</b></td><td>福箱连锁 11 档(211109-119) / 寻宝豪礼 10 档(81340-349) / 扭蛋券 3 档(13042-044)；已接到 AO c31</td><td>—</td></tr>
</table></div>
<div class="note">付费包档位与内容照马戏 <b>1:1</b>（用户 08-24「用之前的就行」），只做道具映射：
福箱连锁 <code>1209→1226</code>、寻宝豪礼 <code>1207→1228</code>，共换 17 处。
块A 付费包全表 <b>85 个</b>，已同步给块B 填累充白名单（等两边分支合并后跑）。</div>

<h3>⑦ 特殊BP ×2：星光集结 <span class="pill g">2026-08-25 新增</span></h3>
<div class="note"><b>先认对象</b>：任务书写的「对位马戏福箱BP 102250」是错的。星光BP =
<code>ActvType 82 / BpFund</code>，独立玩法 —— 40 级 × 200 分、满级 <b>8000</b>、三轨
免费 / $9.99 / $19.99，<b>两档不叠加</b>（服务端位掩码 <code>ActivityMeta.BpFund.cs:159</code>），
外挂全服集结 10 档。预留的 <code>102259/102261</code> <b class="bad">作废</b>（那是 ActvType 22 号段）。</div>
<div class="tblwrap"><table>
<tr><th>期</th><th>AO</th><th>BpFund</th><th>通行证包 / 全服解锁</th><th>等级轨 / 全服轨</th><th>强消耗积分渠道</th></tr>
<tr><td>W2 弹珠期</td><td><code>108202</code></td><td><code>820002</code></td>
<td><code>820021</code> $9.99／<code>820022</code> $19.99／<code>820029</code> $49.99</td>
<td><code>8203</code>／<code>8205</code></td>
<td class="ok"><code>2210</code> 每消耗1个庆典弹珠 = <b>2 分</b></td></tr>
<tr><td>W4 寻宝期</td><td><code>108203</code></td><td><code>820003</code></td>
<td><code>820031</code>／<code>820032</code>／<code>820039</code></td>
<td><code>8204</code>／<code>8206</code></td>
<td class="ok"><code>2211</code> 周年寻宝用一张门票 = <b>40 分</b></td></tr>
</table></div>
<div class="note"><b>2 分/颗是怎么来的</b>（锚 = 同样的钱推同样的进度）：马戏寻宝券 <code>1207</code>
在寻宝礼包全档恒定 <b>0.2 张/$</b> → 40 分/张 = <b>8 分/$</b>；庆典弹珠 <code>1214</code>
在弹弹乐礼包全档恒定 <b>4.0 颗/$</b> ⇒ <b>2 分/颗</b>。
两个包族都是「买钻送活动」结构（包内钻石按面值返满），同结构才能直接横比。<br>
<b>奖励轨全克隆成专属组</b>（28 个源组逐组 dump，节日专属件只有 1207）：
W2 → <code>1214</code> ×20，W4 → <code>1228</code> ×1。<b class="ok">两期轨道价值等值</b>：
免费 2,867 / $9.99 <b>19,800（3.96x）</b> / $19.99 <b>68,500（6.85x）</b> 钻。</div>
<div class="note bad"><b>🔴 一个没收的口（已报，本轮按马戏原值保留）</b>：买级价 <b>100 钻/级</b>，
而至尊轨每级价值 68,500 ÷ 40 = <b>1,712 钻</b> ⇒ <b>17 倍套利</b>；
且至尊轨光<b>原始钻石</b>就返 <b>4,700 钻</b> &gt; 买满 40 级的 4,000 钻。
对照巡游BP：买 1,500 钻/级、至尊轨 750 钻/级 = 0.5x（买级亏一半才是正常的）。
要收就改 <code>ActvBpFundReward.UpgradePrice</code>，建议 <b>≈850 钻/级</b>。</div>

<h3>③ 顺带修掉的 4 个真 BUG</h3>
<div class="tblwrap"><table>
<tr><th>#</th><th>问题</th><th>为什么危险</th></tr>
<tr><td>1</td><td>三期共用<b>马戏</b>阶段奖组 101 → 1000-3000 圈发的是马戏「幻紫魅影」纪念卡</td>
<td>导表全绿、FK 有效，<b>只有肉眼看奖励内容才能发现</b></td></tr>
<tr><td>2</td><td><code>MemorialCard 85</code>（赛米拉卡）有完整美术但<b>没有道具行</b>、全仓零引用</td>
<td>W2 那期的卡根本发不出去</td></tr>
<tr><td>3</td><td>三期 <code>GroupId</code> 挤在主 hub</td><td>子 hub 会空掉、界面里进不去拼图/通行证（马戏 07-28 实撞过）</td></tr>
<tr><td>4</td><td>三期都配了罗盘回收</td><td>每期结束就回收 → 任务书要的「1-3 期跨期携带」失效</td></tr>
</table></div>

<h2>二、美术：已交付 15 张</h2>

<h3>W4 海盗巡航 6 张 <span class="pill g">FINAL</span></h3>
<div class="two">
<div><div class="imgbox"><img src="__ISLANDS__" alt="W4 海盗岛屿件 5 张">
<div class="cap">5 张岛屿件 · 184×224 RGBA · 格式基准取<b>尼罗</b>那套（更亮、剪影更利）</div></div></div>
<div><div class="imgbox"><img src="__BOARD__" alt="W4 海盗棋盘背景叠岛屿">
<div class="cap">棋盘背景 540×960 + 岛屿件叠放，对比度验证</div></div></div>
</div>
<div class="note">跑图挖出的规格：<b>尼罗那套主体并不铺满 184×224 画布</b> —— bbox 136–157 宽 × 125–168 高、
<b>底边基线固定 y=203</b>。铺满会比旁边格子大一号且底边不齐。已固化成工具 <code>post_island.py</code>。</div>

<h3>周年道具图标 5 张 <span class="pill g">FINAL</span></h3>
<div class="imgbox"><img src="__ITEMS__" alt="周年道具图标 5 张">
<div class="cap">庆典券 / 纪念勋章 / 寻宝券 / 邀请函 / 星辉之冠　·　256×256 RGBA 透明底　·　深蓝+鎏金+蓝宝石</div></div>

<h3>纪念卡道具小图标 3 张 <span class="pill g">FINAL</span></h3>
<div class="imgbox"><img src="__CARDS__" alt="纪念卡道具小图标对比">
<div class="cap">左二为对照（83 基准 / 84 旧图=马戏残留），右三为派生新件：84 凌霜 / 85 赛米拉 / 87 柳柳</div></div>
<div class="note danger"><b>这里抓到一个漏改</b>：<code>DK_icon_card_image_84</code> 注册在、86KB、路径干净，
但图里画的还是<b>马戏「鎏金魅影」紫发魔术师</b> —— 大卡面早换成周年「月下定心」，小图标没跟着换。
<b>脚本查不出这类错</b>（规格/路径全正常），是平铺目视发现的。</div>

<h3>头衔框 1 张 <span class="pill g">FINAL</span></h3>
<div class="imgbox"><img src="__TITLE__" alt="头衔框四版对比">
<div class="cap">马戏 / 深海 / 永恒之岛 / 新版周年·星辉　·　752×192 RGBA</div></div>
<div class="note danger"><b>我这里先交错了一版</b>：头衔框画布是 752×192，但<b>现役件的画面 bbox 只占中间约 544×192（2.83:1）</b>。
我第一版只量了「画布尺寸 + 四角透明」就判达标，收了一张铺满画布的 <b>4.25:1 扁长条</b>。
现成品 bbox 526×186 = 2.83:1，跟现役件同档。<br>
⚠️ 另外<b>头衔是两张图两个规格</b>：框本体 752×192 + 道具图标 256×256，只换一张 = 界面里框还是源节日的。</div>
<div class="note q"><b>两点要你知情</b>：① 最终比例是<b>后处理「内容感知横向加宽」</b>修到位的（锁冠冕/宝石/卷叶簇 1:1，只拉平坦内板），
不是原生出图比例 —— 若美术侧要求原生，需再跑一轮。② 新版内板是圆弧（胶囊）收口，深海/永恒之岛是折角收口，同族不同形。</div>

<h3>头衔框 · 凌霜配色四个两端方向 <span class="pill y">待你选</span></h3>
<div class="imgbox"><img src="__FROST__" alt="凌霜配色头衔框四个两端方向">
<div class="cap">deepsea 基准 / 上一轮平刀卷叶 / v1 星盘半环 / v2 黑曜棱晶簇 / v3 流苏星链 / v4 月相序列</div></div>
<div class="tblwrap"><table>
<tr><th>版本</th><th>两端做法</th><th>实测</th><th>评价</th></tr>
<tr><td><b>v1</b> 星盘半环</td><td>卷叶收窄 + 刻度环</td><td>bbox 526×186 / 2.83:1 / 内板饱和 4</td><td>层次比上一轮好，但两端体量偏小，不如 deepsea 撑得住画面</td></tr>
<tr><td><b>v2</b> 黑曜棱晶簇</td><td>黑曜棱柱向外炸开</td><td>527×186 / 2.83:1 / 饱和 4</td><td class="ok">结构最强、缩小最抗压，黑曜呼应「黑曜鎏金星盘」；偏「战斗」不够「庆典」</td></tr>
<tr><td><b>v3</b> 流苏星链</td><td>细饰带 + 垂坠链</td><td>526×186 / 2.83:1 / 饱和 4</td><td class="bad">缩到 752 后细链糊成 1px，两端太轻 → 建议弃</td></tr>
<tr><td><b>v4</b> 月相序列</td><td>月相圆盘嵌卷叶</td><td>526×186 / 2.83:1 / 饱和 5</td><td class="warn">「月相」元素最贴凌霜，但圆盘读成铆钉，且两端上方仍是平刀</td></tr>
</table></div>
<div class="note q"><b>agent 推 v1，我倾向 v2</b> —— 头衔框实际是缩小挂在玩家名字旁，v2 硬棱角在小尺寸剪影仍可读、v1 细卷叶会先糊；
且「黑曜」是凌霜关键词，v2 是唯一把黑曜做成实体结构而非只做内板底色的一版。
agent 扣 v2 的分是可压字区窄 11%（187px vs 203px），但头衔通常 4 个字，够用。<br>
<b>折中</b>：v2 的棱晶簇 + v4 的月相元素（棱柱根部两枚装饰换成月相圆盘），要的话再跑一版。</div>
<div class="note danger"><b>两个坦白项</b>：① 四版原生比例都是 2.2-2.4:1，<b>全部靠后处理加宽</b>到 2.83（跟柳柳那张同一处理方式）——
美术侧若不接受拉伸，四版都得重跑。② v1 的 main 出图整张全黑（渲染失败），交付用的是同批 alt1。<br>
内板实测 RGB ~(19,20,22)、饱和度 4-5，比柳柳那张（饱和 88 的宝蓝）明确区分开，但也比它暗 2-3 档，要并排展示可拉一档曲线。</div>

<h3>头衔框·凌霜终选 v3d <span class="pill g">两条判据全中</span></h3>
<div class="imgbox"><img src="__V3D__" alt="v3d 终选对比">
<div class="cap">deepsea 基准 / v3b 绸带 / v3c 厚框 / <b>v3d 合成</b> / 柳柳版（末行看两条主题线区分度）</div></div>
<div class="tblwrap"><table>
<tr><th>指标</th><th>v3b 绸带</th><th>v3c 厚框</th><th>v3d 合成</th><th>deepsea</th></tr>
<tr><td>端部填充率</td><td>52.0%</td><td>65.2%<span class="dim">(无垂坠)</span></td><td class="ok"><b>61.1%</b></td><td>60.6%</td></tr>
<tr><td>端部最大列高</td><td>72.6%</td><td>80.6%</td><td class="ok"><b>83.9%</b></td><td>83.3%</td></tr>
<tr><td>33% 下垂坠可辨</td><td class="ok">✓</td><td class="bad">✗</td><td class="ok"><b>✓</b></td><td>—</td></tr>
</table></div>
<div class="note">v3c 的 65.2% 是把细链空间换成实心金块换来的（垂坠没了），v3d 是真解了。
<b>两条主题线区分度</b>：凌霜内板饱和度 10.7 vs 柳柳 81.6，<b>差 7.6 倍</b>；徽饰形体（月牙星盘 vs 王冠）完全不同族。</div>
<div class="note danger">坐白：① 33% 下撑住“有东西垂下来”的主要是<b>黑曜泪滴</b>，宽绸带被厚托座的金色块吃掉一部分
—— <b>同色同材质相邻，小尺寸必然并块</b>，解法是给垂坠换材质（暗金/古铜或加深色内衬边）。
② 内板中央 RGB (14,14,15)，比要求的 18-40 低 3-4 档（不是蓝污染、是整体偏暗），<b>未擅自改亮度</b>。</div>

<h3>头衔框·柳柳四个两端方向 <span class="pill y">推 v1</span></h3>
<div class="imgbox"><img src="__LIULIU__" alt="柳柳四版小尺寸可读性">
<div class="cap"><b>50% 与 33% 两档并排</b>——头衔框实际是缩小挂在玩家名字旁，这才是决定性的一列</div></div>
<div class="tblwrap"><table>
<tr><th>版本</th><th>33% 下</th><th>结论</th></tr>
<tr><td><b>v1 白蓝玫瑰簇</b></td><td class="ok">唯一还认得出来的（白+亮蓝色团不靠形状靠颜色）</td><td class="ok">✅ 推这个，且玫瑰是柳柳期背景的花艺母题</td></tr>
<tr><td>v4 绸带蝴蝶结</td><td>形体仍清楚（靠形状活）</td><td>备选，气质偏“礼盒包装”</td></tr>
<tr><td>v3 分层卷叶</td><td class="warn">层次全糊，跟基准件几乎无区别</td><td class="bad">弃 —— 改了等于没改</td></tr>
<tr><td>v2 水晶吊灯</td><td class="bad">水晶串退化成框外一排蓝点</td><td class="bad">弃为落地件</td></tr>
</table></div>

<h3>头衔框·中央皇冠三档 <span class="pill g">2026-08-25 新出 6 张</span></h3>
<div class="note"><b>用户拍板</b>：柳柳用 <b>V1</b> 定稿；中央件出 <b>璀璨/黄金/白银</b> 三档对应排行榜名次；
<b>凌霜也要加</b>，中央样式与配色都改，<b>配色是最主要的变化点</b>；<b>整张直出，不拼不改</b>。
⇒ 2 条线 × 3 档 = <b>6 张整框直出</b>。</div>
<div class="note"><b>★ 为什么只能靠配色分档 —— 实测占位</b>：中央件在 752×192 成品里
柳柳皇冠只有 <b>62×42 px</b>、凌霜月徽 <b>96×53 px</b>，33% 缩放后剩 <b>20×14</b> / <b>32×18</b>。
这个尺寸下冠齿数量、雕花层次全糊成一团，<b>能读出的只有色相与明度</b>。
所以三档走互不相邻的三个色相：<span class="ok">璀璨=高彩度虹彩</span> /
<span class="warn">黄金=暖金</span> / <span class="dim">白银=低彩度冷白</span>。
⚠️ 璀璨与白银<b>不能都做成浅色</b>，否则两头在小尺寸下撞车。</div>
<div class="imgbox"><img src="__CROWN_LIULIU__" alt="柳柳三档皇冠">
<div class="cap"><b>柳柳线</b>（上→下：璀璨 / 黄金 / 白银）</div></div>
<div class="imgbox"><img src="__CROWN_FROST__" alt="凌霜三档月冠">
<div class="cap"><b>凌霜线</b>——中央从月牙星盘换成<b>月冠</b>：皇冠形体 + 冠檐是月牙 + 顶部八角星 + 黑曜珐琅填冠齿间隙，
既满足“样式也要改”，又保住一眼认得出是凌霜期</div></div>
<div class="imgbox"><img src="__CROWN_SMALL__" alt="三档小尺寸可读性">
<div class="cap"><b>★验收关口：100% / 50% / 33% 三列并排</b>——最右列是决定性的，
33% 下三档两两分不出来这批就作废重来。<span class="ok">结论：三档色相清晰可分，过</span></div></div>
<div class="tblwrap"><table>
<tr><th>档</th><th>名次</th><th>用到的现有 slot 行</th><th>金属 / 宝石</th></tr>
<tr><td class="ok"><b>璀璨皇冠</b></td><td><b>1</b></td><td><code>1</code></td><td>虹彩棱镜白金 + 多色彩钻</td></tr>
<tr><td class="warn"><b>黄金皇冠</b></td><td><b>2-3</b></td><td><code>2</code> / <code>3</code></td><td>暖抛光黄金 + 琥珀黄玉</td></tr>
<tr><td class="dim"><b>白银皇冠</b></td><td><b>4-10</b></td><td><code>4-5</code> / <code>6-10</code></td><td>冷抛光银铂 + 苍白冷调</td></tr>
</table></div>
<div class="note">三档正好落在现有档位行边界上，<b>不用改档位结构</b>。但有两件顺带的事容易漏：<br>
🔴 <b>这次是「收窄」不是「新增」</b>：榜 <code>2010</code>/<code>2012</code> 现在<b>第 1–20 名都发头衔</b>，
覆盖到 10 ⇒ <code>11-20</code> 那行要<b>把头衔道具摘掉</b>（其余奖励不动）。<br>
🟢 榜 <code>2014</code>（外圈内圈）反过来只发到第 5 名 ⇒ <code>6-10</code> 行要<b>补上白银</b>。</div>
<div class="note bad"><b>🟡 待你拍</b>：因为是<b>整张直出</b>，三档的<b>框体本身也有差异</b>
（玫瑰簇位置、卷叶形状、垂坠位置都不完全一样；凌霜那组黄金版明显比另两版“瘦”）。
作为同一头衔的三个档位，理想是框体一致只换冠 —— 但要收敛<b>只能回到抠件替换</b>，
而那正是你说不要的做法。这个差异能不能接受，需要你定。</div>
<div class="note">落地还要 <b>6 个 PlayerTitle + 6 个头衔道具</b>（两条线各三档）替换现有 108/109 + 82012/82013 的平发结构。
⚠️ 头衔是<b>两张图两个规格</b>：框 752×192 + 道具图标 256×256，只换框的话界面里道具图标还是旧的。</div>

<h3>纪念卡道具图标 · DK 已注册 <span class="pill g">2026-08-25 闭环</span></h3>
<div class="tblwrap"><table>
<tr><th>卡</th><th>Item</th><th>修前</th><th>修后</th></tr>
<tr><td>月下定心（凌霜）</td><td><code>180090</code></td><td class="bad">DK 写着 <code>_84</code>，与马戏鎏金魅影共用一张图</td><td class="ok">新建 <code>DK_icon_card_image_90</code></td></tr>
<tr><td>星海私宴（赛米拉）</td><td><code>180085</code></td><td class="bad">Display/Path 两处均<b>未注册</b>，图标全空</td><td class="ok">补注册 <code>_85</code></td></tr>
<tr><td>周年私誓（柳柳）</td><td><code>180087</code></td><td class="warn">objPath 指着 1.16MB <b>大卡面</b>，不是 256 图标</td><td class="ok">改指 256×256 图标</td></tr>
<tr><td>鎏金魅影（马戏）</td><td><code>180084</code></td><td colspan="2" class="dim">保持指马戏原图，不动</td></tr>
</table></div>
<div class="note">Display（真源）+ Path（运行时）<b>两处都写</b>——只写 Path 会被下次 Unity 全量重导出静默清掉。
Path <b>按排序位插入</b>而非末尾追加：<code>paths</code> 是 <code>SerializableSortedDictionary</code>，
乱序会让编辑器从乱序处起丢弃后续条目。插后校验 682 条目逐下标平行、objPath 指向文件均存在。
已推 <code>x3-project@dbe20a90aec</code> + <code>gdconfig@4e68fabe</code>。</div>

<h3>⑧ 福箱换皮 · 实机验证 <span class="pill g">2026-08-25 闭环</span></h3>
<div class="note bad"><b>🔴 实机一看就暴露：原配置是三个节日的拼盘</b>——箱体=<b>去年周年</b>的奶油蛋糕礼盒、
底部承托面=<b>新年</b>的木地板、面板背景=<b>去年周年</b>的 1080×112 气球彩旗横幅被当全屏背景用。
<br>我错了三处，一处比一处深：①DK 清单把箱体标成「复用去年真件，不用出」（判断错）；
②<b>漏了知识库里早已产出的成品</b>（凌霜柳柳双套齐全、Unity 尺寸都归好了，从未接入）——没查 KB；
③<code>AO c22</code> 填了条状横幅当全屏背景，<b>资源类别就错了</b>（马戏对位件 <code>circus_crafting_bg</code> 是 540×960）。</div>
<div class="imgbox"><img src="__LIVE_BEFORE__" alt="换皮前实机">
<div class="cap"><b>换皮前</b>：去年的蛋糕盒 + 新年木地板 + 去年的气球彩旗</div></div>
<div class="imgbox"><img src="__LIVE_AFTER__" alt="换皮后实机">
<div class="cap"><b>换皮后</b>：凌霜黑金八芒星礼盒 + 星轨天体仪夜景（实机截图，非合成预览）</div></div>
<div class="imgbox"><img src="__BOX_PAIR__" alt="双套宝箱与背景">
<div class="cap">知识库里早就产出的双套：凌霜(黑/象牙白/香槟金·八芒星) / 柳柳(深蓝宝石/香槟金·蓝晶花)</div></div>
<div class="imgbox"><img src="__TABLE3__" alt="底部承托面三张对照">
<div class="cap"><b>底部承托面</b>（上=现役新年木桌，中=凌霜，下=柳柳）。
<b>我一度把这一格清掉 → 实机箱子悬空</b>（用户「少个桌子」）：<code>c9</code> 是<b>箱子落座的承托面，是功能件不是装饰</b>。
新件手法=<b>只生成配色、alpha 逐像素移植原件</b>，承托位置与顶部渐隐梯度一比一</div></div>
<div class="note"><b>★★ 新 DK 不显示的真闸门：<code>Save And Generate Code</code>，不是 AB 包</b><br>
接完配置实机仍不对——箱体变成了<b>异国美酒的木酒桶</b>+中式夜景。用桥问运行中的客户端才定性：
<code>ToDisplayKeyAssetPath("DK_img_Activity_anniv_box_frost_close")</code> → <b><code>""</code></b>，
而老件 <code>anniversary_box_1</code> 正常。<br>
根因：<code>DisplayKeyExtension.cs:239</code> 有编辑器专用白名单闸门，没「导出到代码」的 DK 一律返回空串。
<b>查不到 → 组件沿用上一次加载的 sprite</b> ⇒ 症状不是白图而是「显示成别的活动的图」，极易误判成 DK 映射错位。<br>
<b>决定性判别</b>：测<b>块B 同批新增</b>的 DK（<code>anniv_hud_icon</code> 等）——它们插入位置与我不同却<b>一起返回 ""</b>
⇒ 排除排序/下标一切嫌疑。<code>CloseDisplayKeyValidation()</code> 关闸后立刻正常解析，诊断闭环
（但那只是诊断手段，退出 Play 即失效）。</div>

<h3>⑨ 头衔三档接入排行榜 · 嵌套发放 <span class="pill g">2026-08-25 新增</span></h3>
<div class="note"><b>用户拍板</b>：「覆盖到前20」「<b>第一档有全部的头衔，第二档有除了第一的头衔，第三档就只有第三档头衔了</b>」
⇒ 嵌套式，最高名次拿全套，才有「收集齐三个框」的稀缺感。</div>
<div class="tblwrap"><table>
<tr><th>名次</th><th>用到的 slot 行</th><th>发的头衔</th></tr>
<tr><td class="ok"><b>1</b></td><td><code>1</code></td><td>璀璨 + 黄金 + 白银（3 个）</td></tr>
<tr><td class="warn"><b>2-3</b></td><td><code>2</code> / <code>3</code></td><td>黄金 + 白银（2 个）</td></tr>
<tr><td class="dim"><b>4-20</b></td><td><code>4-5</code> / <code>6-10</code> / <code>11-20</code></td><td>白银（1 个）</td></tr>
</table></div>
<div class="note">三条榜同构：<code>2010</code> 凌霜池 / <code>2012</code> 柳柳池 / <code>2014</code> 外圈内圈（W4 走柳柳线）。<br>
<b>PlayerTitle</b>：复用 <code>108/109</code> 当璀璨档 + 新建 <code>110/111</code>(凌霜黄金/白银) <code>112/113</code>(柳柳黄金/白银)<br>
<b>Item</b>：新建 <code>82014-82017</code>；<b>六张框 DK 已注册</b>（皇冠三档产物）</div>
<div class="note"><b>⚠️ 一个绕不开的约束</b>：<code>Reward</code> 的<b>行 id 组内必须连续</b>且 <code>c14 = 行id</code>，
而各组在文件里<b>连号紧邻</b>（组 62211 = 16102229-16102233，62212 紧接 16102234）⇒
往名次 1 那组插 2 行会<b>撞掉下一组的号</b>。
所以需要加行的 11 组走<b>整组重建追加到文件末尾</b>（62 行，新号 16104300 起），只换道具的 7 行就地改。</div>
<div class="note bad"><b>顺带修掉三处马戏残留</b>，都会直接进玩家界面：
<code>PlayerTitle 108.c2</code> 框 DK 是 <code>DK_circus_icon_title</code>（<b>凌霜线的头衔框从没换过</b>）·
<code>Item 82012/82013</code> 备注「玩家头衔-<b>马戏节</b>」、描述「<b>马戏</b>福箱排行榜顶端荣耀」·
<code>Item 82012.c20</code> 图标 DK 是 <code>DK_icon_global_circustitle</code></div>

<h3>⑩ 本地化 32 个 key × 16 语 <span class="pill g">2026-08-25</span></h3>
<div class="note">key 格式实查（我先猜错一处）：是 <code>TXT_PlayerTitle_ObtainDesc_&lt;id&gt;</code> <b>不是</b> <code>_Desc_</code>。<br>
<b><code>108/109/82012/82013</code> 原本没有独立 key</b>——此前复用马戏的同中文打包行，所以 32 个<b>全是新建</b>。</div>
<div class="tblwrap"><table>
<tr><th>语族</th><th>词序</th><th>例</th></tr>
<tr><td>CJK 连写</td><td>线+档+冠</td><td><code>星辉·璀璨冠</code> / <code>星輝・煌耀冠</code> / <code>성휘 찬란한 왕관</code></td></tr>
<tr><td>罗曼语族</td><td>冠+线+档</td><td><code>Corona Estelar Radiante</code>（档位词后置修饰 de Oro / d'Or）</td></tr>
<tr><td>其余</td><td>档+线+冠</td><td><code>Radiant Starlight Crown</code></td></tr>
</table></div>
<div class="note">第一版有四处语法错已修：德语形容词没变格且缺连字符（<code>Strahlend Sternenlicht Krone</code> →
<code>Strahlende Sternenlicht-Krone</code>）· 泰语不该有空格 · 日语「星輝<b>輝</b>耀冠」重字（改 <code>煌耀</code>）·
韩语该有空格 · 道具名的「（头衔）」标记原本只有中英有，现 16 语齐。</div>

<h2>三、待办清单</h2>

<h3>A · 我能立刻做的 <span class="pill">不等任何人</span></h3>
<div class="tblwrap"><table>
<tr><th>#</th><th>事项</th><th>说明</th></tr>
<tr><td>A1</td><td><s>珍宝集市 ×2</s></td><td class="ok">✅ 已完成，勋章闭环</td></tr>
<tr><td>A2</td><td>扭蛋机 ×2 + 庆功宴 ×2</td><td>AO 101033-101036，ContentID 8203/8204 + 723/724</td></tr>
<tr><td>A3</td><td>签到 ×2</td><td>AO 101408/101409，ActvLogin 1408/1409</td></tr>
<tr><td>A4</td><td><s>外圈内圈 + 门票阶梯</s></td><td class="ok">✅ 已完成（103103 / 103104）</td></tr>
<tr><td>A5</td><td>福箱BP（特殊BP ×2）</td><td>AO 102259/102261 <span class="dim">（挂载对象仍待确认）</span></td></tr>
<tr><td>A6</td><td>commit / push + 触发 jolt 导表</td><td>工作区累了多批改动还没提交</td></tr>
</table></div>

<h3>B · 等 client 仓解冲突 <span class="pill r">阻塞</span></h3>
<div class="note danger"><code>C:\\x3-project</code> 在分支 <code>codex/dev-festival-sync-20260824</code>，
<b>未解决的合并冲突</b>：48 个文件未提交，其中 8 个 <code>UU</code>（<code>ProtoGen/</code> 下 ActvOnline / AllTableDataMd5 /
Dialogue / ItemObtain / Pack / Reward / RuleTips / TimeCycle 的 <code>.bytes</code>）。有 codex 会话在做 dev_festival 同步。<br>
<b>不往里写</b> —— 注册 DK 要改 <code>Path_*.asset</code> + <code>Display_*.asset</code> + 加 png，混进别人没收尾的 merge 很难拆。</div>
<div class="tblwrap"><table>
<tr><th>#</th><th>改什么</th><th>怎么改</th></tr>
<tr><td>B1</td><td><code>ItemIcons/icon_card_image_84.png</code></td><td>替换文件内容（DK 已注册，不动 asset）→ 去掉马戏紫发魔术师</td></tr>
<tr><td>B2</td><td><code>ItemIcons/icon_card_image_87.png</code></td><td>新增文件 + 把 DK 的 objPath 从 1.16MB 大卡面改指过来</td></tr>
<tr><td>B3</td><td><code>ItemIcons/icon_card_image_85.png</code></td><td>新增文件 + 注册 <code>DK_icon_card_image_85</code></td></tr>
<tr><td>B4</td><td>周年 4 个货币图标</td><td>注册 <code>DK_anniv_ticket_icon</code> / <code>_medal_</code> / <code>_hunt_ticket_</code> / <code>_invitation_</code>
<span class="dim">（DK 名归块B，注册谁做要约）</span></td></tr>
<tr><td>B5</td><td>星辉之冠两张</td><td>注册 <code>DK_icon_global_anniversarytitle</code>(256) + <code>DK_anniversary_icon_title</code>(752×192)，
再改 Item 82012 / PlayerTitle 108 指过去</td></tr>
<tr><td>B6</td><td>W4 海盗棋盘 6 张</td><td>注册进 <code>Path_Activity</code></td></tr>
</table></div>
<div class="note">⚠️ 注册铁律：<b>Display 和 Path 两处都要写</b>。知识库里有过 278 个 DK 因为只写 Path、被一次「生成dk」全量重导出静默清掉的事故。</div>

<h3>C · 等你拍板 <span class="pill y">挡路</span></h3>
<div class="tblwrap"><table>
<tr><th>#</th><th>待拍</th><th>现状 / 影响</th></tr>
<tr><td>C1</td><td>三线 <b>Top20 榜独占物</b>（同皮至尊态 104303 / 编号 / 独占称号）</td>
<td>现状照马戏基线：Top20 发本体皮 + 星辉之冠头衔，没做差异化。任务书说不留 ≈ 放掉 $7k/线冲榜溢价</td></tr>
<tr><td>C2</td><td>福箱 <b>$500 自选档</b> + 皮肤返场是否随 W3 柳柳池</td><td>未配</td></tr>
<tr><td>C3</td><td><b>特殊 BP ×2 的挂载对象</b></td><td>A5 卡在这</td></tr>
<tr><td>C4</td><td>两个巡游BP 的<b>奖励梯度要不要差异化</b></td><td>现在两半完全相同（专属组已分家，改起来不波及马戏）</td></tr>
<tr><td>C5</td><td>W4 幸运岛那张<b>红白条纹雨篷偏马戏</b>，要不要换候选</td><td>候选原图全留，换一条命令，零重生成成本</td></tr>
<tr><td>C6</td><td>头衔框比例是后处理修的，<b>美术侧接受吗</b></td><td>不接受就再跑一轮原生 2.8:1</td></tr>
</table></div>

<h3>D · 卡外显本体（没建 ID，走美术线）<span class="pill r">非配置问题</span></h3>
<div class="tblwrap"><table>
<tr><th>缺件</th><th>连带后果</th></tr>
<tr><td>W2 赛米拉 $19.99 皮 <span class="dim">（任务书写的 101703 不存在）</span></td><td rowspan="4">三期集市的<b>皮肤 SKU 未上架</b>；W4 集市<b>无卡 SKU</b>；
W4 阶段奖 <b>1000-3000 圈 5 档留空</b>。<br><br>
<span class="dim">都是故意不顶位 —— 拿别期的皮/卡凑能一路带上线发错外显。</span></td></tr>
<tr><td>W3 二周年主城皮 <span class="dim">（Skin 表只有 1012 = 去年那张）</span></td></tr>
<tr><td>W4 海盗主题皮</td></tr>
<tr><td>W4 海盗纪念卡 <span class="dim">（卡号要按 origin/dev 现查，dev 上 84-90 已占）</span></td></tr>
<tr><td>凌霜卡第二卡面动态 <code>frost_t2_face2_dynamic.mp4</code></td><td>赛米拉/柳柳都有 face1+face2 两条，凌霜只有 face1；连带 <code>MemorialCardLevel 1016006</code> 的 UnlockContents 空</td></tr>
<tr><td>5 个活动/hub 入口图标</td><td>配置已写目标名（147 子hub / 148 主hub / 集市 / 拼图 / 巡游BP），图还没跑</td></tr>
<tr><td>棋盘棋子模型</td><td>四期 <code>DK_RoleMedel</code> 都是 <code>DK_Role_Bunny</code> 通用兔子</td></tr>
</table></div>

<h3>E · 需要过审的数值 <span class="pill y">任务书 §五</span></h3>
<ul>
<li><b class="ok">已过审</b>：巡游BP 满级分 <b>20 级 × 1500 = 30000</b>（马戏 20×3000=60000 / 28 天 → 周年 14 天砍半）</li>
<li><b class="warn">待过审</b>：其余全部<b>沿用马戏 1:1 基线</b> —— 福箱阶段奖（勋章 50→3000 七档 / 纪念卡 4·6·8·10）、
开箱门槛（50→4000 十一档）、榜奖（Top20 拿皮+头衔）、大富翁阶段奖圈数（20→3000 十档）、集市 SKU 价格</li>
<li class="dim">⚠️ 算福箱 ROI 时<b>别用 Item 表 col35「策划参考价格」</b> —— 1226 那格是从马戏 1209 继承的 500，实测价 125 钻，差 4 倍</li>
</ul>

<h2>四、🔴 收口扫描抓出的三类残留（含我自己引进的两个）</h2>
<div class="note">自建 <code>anniv_scan_blockA.py</code>（8+1 项：c33/c44 / 源节日词裸扫 / Reward 三铁律 /
行id 段位守约 / AO 必填项含 TC 豁免判定 / FK 完整性 / <b>大富翁成就礼包链</b> / i18n 覆盖 / 占位物清单）。
首跑 <b>48 个问题</b>，修完 → 31（剩余全是 i18n 缺 key，属独立翻译批次）。</div>
<div class="tblwrap"><table>
<tr><th>#</th><th>问题</th><th>状态</th></tr>
<tr><td>1</td><td><b>榜奖 8 组是马戏专属件</b> —— <code>Reward 81901-81908</code> 实查 =
<code>82006 欢庆之星（马戏头衔）</code> + <code>81152/81154/81156 梦幻旋转木马（马戏岛屿皮）</code>。
照原样上线 = 周年寻宝 Top100 发马戏的头衔和岛屿皮。<br>
<span class="dim">这是我 batch8 报告里说「均为通用件」的那组 —— 没实查的假设，错的。对照：BP 三轨和拼图奖我是 dump 过内容才敢复用的。</span></td>
<td class="ok">✅ 已克隆成周年专属组 <code>62801-62808</code>，头衔换 82012，8 行马戏岛屿皮整行丢掉</td></tr>
<tr><td>2</td><td><b>中文名/描述源节日残留 14 个 AO</b> —— 克隆只改了 ID 和引用列，<code>c2 名</code>/<code>c3 描述</code> 一个没动：
福箱还叫「马戏福箱」、拼图叫「美人鱼的梦境」（深海的名字连马戏也没改）、外圈内圈描述写着「赢梦幻旋转木马、前5名获欢庆之星头衔」。<br>
<span class="dim">i18n 按 AO id 自动生成 key，<b>这两列就是翻译源文本</b> —— 不改等于翻译出来全是马戏。</span></td>
<td class="ok">✅ 已改，复验 0 条</td></tr>
<tr><td>3</td><td><b>MailID 空 9 个 AO</b> —— 克隆源 101343/101344/101829/103102 本身就是空的。
服务端 4 处 <code>MailID&lt;=0</code> 直接 continue → 未领奖静默吞</td><td class="ok">✅ 全补 101109</td></tr>
<tr><td>4</td><td class="bad"><b>🔴 大富翁四期成就礼包卖的是马戏礼包</b> ——
<code>AchievePack 107/108/109/111</code> 接线（Target / TriggerParameter）都对，但 <code>PackList</code> 全指向马戏那套
<code>2801012-2801022</code>：主数据名 c35 是「<b>马戏</b>寻宝礼包」「<b>马戏</b>珍藏礼包」（<b>这列进 dim.iap</b>，付费归因会算成马戏），
礼包内容装 <code>180083 幻紫魅影</code>（马戏卡）。<br>
<span class="dim">107/108/109 是 8-14/8-18 那次做的，<b>111 是我照 109 克隆的，把错抄过来了</b>。</span></td>
<td class="bad">⛔ <b>不能自己改</b>：那批礼包马戏 group 106 也在用，改名/改内容会破坏马戏；正确解=给周年克隆独立礼包组，
但那是 11 档真金白银礼包的内容与 ROI，按任务书 §五 必须先出表过审</td></tr>
</table></div>
<div class="note q"><b>要你拍的设计题</b>：四期成就礼包<b>各带本期纪念卡</b>（4×11=44 个包），
还是<b>共用一套只发通用件</b>（11 个包，卡只从集市/阶段奖出）？</div>

<h2>五、风险 / 雷</h2>
<div class="note danger"><b>① 纪念卡 84 在两个分支上是两张不同的卡</b><br>
<code>origin/dev</code>：84 = 鎏金魅影（马戏）、90 = 月下定心（周年凌霜）<br>
<code>origin/dev_festival</code>：84 被改成月下定心、没有 90<br>
马戏珍宝集市 <code>ActvExchange 134315</code>（300 勋章档）指的就是 180084 →
<b>dev_festival 这版合回 dev 会让马戏那档发出周年卡</b>。块A / 块B 都不碰 84，合并时要专门处理。</div>
<div class="note"><b>② 块B 并行</b> —— 分工协议已双向确认：Item 1226-1229 / ActvGroup 148 归块B（<code>ObtainID</code> 列块A 永久留空）；
Reward 行 id 分段 块B <code>16101002-16101999</code> / 块A <code>16102000-16102999</code>；ChainPack 块A 709·711 / 块B 710。</div>
<div class="note"><b>③ 判 ID 空闲必须 dev 与 dev_festival 双查</b> —— 只扫 dev_festival 会在合并日炸。
今天就有 3 个号（RuleTips 16053 / Item 82008 / AO 101832）在旧基线是空的、新基线全占。</div>

<footer>
唯一入口 = <code>KB\\产出-数值设计\\X3_周年庆\\_块A_ID台账与决策记录.md</code>（ID 台账 / 决策记录 D1-D8 / 缺口清单 / 产物目录）<br>
克隆脚本 = 同目录 <code>配置克隆脚本\\anniv_batch1~6*.py</code>（改映射可复跑，全部带写前断言）<br>
本页由 <code>build_progress_html.py</code> 生成，图片全部 base64 内嵌，可单文件转发。
</footer>
</div></body></html>
"""

for k, v in IMG.items():
    HTML = HTML.replace("__%s__" % k.upper(), v)

tmp = OUT + ".tmp"
with io.open(tmp, "w", encoding="utf-8", newline="") as f:
    f.write(HTML)
os.replace(tmp, OUT)          # 原子写入
print("\n产出: %s  (%.1f MB)" % (OUT, os.path.getsize(OUT) / 1e6))
assert "__" not in HTML.replace("__主__", ""), "有占位符没替换"
import re
left = re.findall(r'src="(?!data:)', HTML)
print("非内嵌 <img> 数量:", len(left), "（必须为 0）")
