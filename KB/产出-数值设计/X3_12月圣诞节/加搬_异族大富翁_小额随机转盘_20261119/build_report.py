"""Build this case's standalone review page and numeric appendices from frozen evidence."""
from pathlib import Path
from html import escape as E
import json,re

ROOT=Path(__file__).parent
V=json.loads((ROOT/'evidence/computed_values.json').read_text(encoding='utf-8'))
M=json.loads((ROOT/'evidence/source_manifest.json').read_text(encoding='utf-8'))

def md_table(head,rows):
    return '\n'.join(['| '+' | '.join(head)+' |','| '+' | '.join(['---']*len(head))+' |']+['| '+' | '.join(map(str,r))+' |' for r in rows])

def fill(name,key,body):
    p=ROOT/name
    text=p.read_text(encoding='utf-8')
    start='<!-- '+key+' -->'; end='<!-- /'+key+' -->'
    if end in text:
        text=re.sub(re.escape(start)+'.*?'+re.escape(end),lambda _:start+'\n\n'+body+'\n\n'+end,text,flags=re.S)
    else:text=text.replace(start,start+'\n\n'+body+'\n\n'+end)
    p.write_text(text,encoding='utf-8',newline='')

dicerows=[]
for d,normal in zip(V['dice'],[40,100,200]):
    dicerows.append([f"${d['price']}",d['template'],f"{min(d['amounts'])}–{max(d['amounts'])}",f"{d['ev']:.4f}",normal,f"activity_drop {d['drop']} / 行{d['drop_line']}"])
fill('01_异族大富翁_源现状摸底.md','DICE_TABLE',md_table(['售价','价格模板','随机骰子数量','期望骰子','同价普通包骰子','源掉落'],dicerows))
smallrows=[]
for r in V['small']:
    smallrows.append([r['label'],f"${r['price']}",f"{r['template']} / {r['template_line']}",f"{r['drop']} / {r['drop_line']}",r['fixed'],' / '.join(map(str,r['random_values'])),f"{r['fixed']+r['random_ev']:.4f}"])
fill('02_小额随机转盘_源现状摸底.md','SMALL_TABLE',md_table(['类别','售价','2013模板 / 物理行','drop / 物理行','固定主材料','随机主材料五档','主材料总期望'],smallrows))

def table(head,rows):
    th=''.join('<th>'+E(str(x))+'</th>' for x in head)
    trs=''.join('<tr>'+''.join('<td>'+E(str(x))+'</td>' for x in r)+'</tr>' for r in rows)
    return '<div class="table-wrap"><table><thead><tr>'+th+'</tr></thead><tbody>'+trs+'</tbody></table></div>'

probtable=table(['来源类别','随机量 / 基数 B','概率','含固定 B 的主材料期望'],[
 ['英雄 / 收藏品 / 机甲 / 军备','1 / 5 / 10 / 50 / 100','95% / 2.99% / 1.5% / 0.5% / 0.01%','2.5095 B'],
 ['战装','1 / 2 / 3 / 4 / 5','20% / 40% / 30% / 7% / 3%','3.33 B'],
])
scope=table(['比较','A · 只搬配置层','B · 连原版玩法层搬'],[
 ['玩家玩法','X3 24 格跑圈；摘随机包、圈数成就、兑换结构','P2 28 格、掷骰打 BOSS、反击技能、死亡复活、阶段奖'],
 ['能复用','现役 Voyage、Reward、成就及礼包','公共活动框架、支付、榜、兑换和部分表现组件'],
 ['需新增','独立配置行、道具映射与投放接线','战斗状态、协议、28 格与事件表现、伤害 / 击杀计数'],
 ['研发配置及联验','2–4 人天','17–25 人天'],
 ['本轮建议','可调备选；验收为现役大富翁增强','推荐 · 可调；保留“新玩法”的核心差异'],
])
estimate=table(['工作层','异族 A','异族 B（推荐，可调）','小额随机转盘'],[
 ['算法','0','3–4','0.5–1'],['状态管理','0','4–6','1.5–2'],
 ['接线（含配置）','1.5–2.5','7–10','3–4'],['关键流程联验','0.5–1.5','3–5','1–2'],
 ['合计 / 人天','2–4','17–25','6–9'],
])
chainrows=[]
for tab in range(5):
    rr=[r for r in V['small'] if r['tab']==tab]
    chainrows.append([rr[0]['label'],rr[0]['template']+'–'+rr[-1]['template'],rr[0]['drop']+'–'+rr[-1]['drop'],' / '.join(str(r['fixed']) for r in rr)])
detail=table(['类别','价格模板 ID','drop ID','固定主材料量（六档）'],chainrows)
rawtable=table(['类别','售价','模板 ID / 行','drop ID / 行','固定量','随机五档','主材料总期望'],smallrows)
dicehtml=table(['售价','价格模板','随机骰子','期望骰子','同价普通包','掉落坐标'],dicerows)

page=r'''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>圣诞加搬两项 · 源现状摸底 · 2026-11-19</title>
<style>
:root{--paper:#f6f3eb;--ink:#172e29;--muted:#586760;--line:#cbd2c7;--green:#245c49;--gold:#a45d18;--white:#fffefa;--alert:#7d3b2b}
*{box-sizing:border-box}html{scroll-behavior:smooth;scroll-padding-top:24px}body{margin:0;background:var(--paper);color:var(--ink);font-family:"Microsoft YaHei","Noto Sans CJK SC",sans-serif;font-size:16px;line-height:1.75}
a{color:var(--green);text-underline-offset:4px}p{margin:12px 0}h1,h2,h3{line-height:1.3}h1,h2{font-family:"Noto Serif CJK SC","SimSun",serif}h1{font-size:46px;font-weight:700;letter-spacing:.02em;margin:20px 0}h2{font-size:30px;margin:8px 0 18px}h3{font-size:19px;margin:26px 0 12px}small,.meta{font-size:14px;color:var(--muted)}
.shell{max-width:1320px;margin:auto;padding:42px 38px 80px;display:grid;grid-template-columns:185px minmax(0,1fr);gap:44px}.side{position:sticky;top:32px;align-self:start;border-top:5px solid var(--green);padding-top:18px}.brand{font:24px Georgia,serif;font-weight:bold;letter-spacing:.08em}.side p{font-size:14px}.side nav{display:grid;gap:12px;margin-top:34px}.side nav a{text-decoration:none;font-size:15px}.side .status{border-top:1px solid var(--line);margin-top:32px;padding-top:18px}
main{min-width:0}.eyebrow{text-transform:uppercase;letter-spacing:.14em;font:14px Georgia,serif;color:var(--green)}.hero{border-bottom:1px solid var(--ink);padding-bottom:30px}.lead{font-size:19px;max-width:800px}.tags{display:flex;gap:10px;flex-wrap:wrap;margin:20px 0}.tag{font-size:14px;border:1px solid var(--line);border-radius:3px;padding:3px 10px}.tag.em{color:#fff;background:var(--green);border-color:var(--green)}
.index-row{display:grid;grid-template-columns:1fr 1fr;margin-top:26px;border-top:1px solid var(--line)}.index-item{padding:22px 20px 0 0}.index-item+div{border-left:1px solid var(--line);padding-left:26px}.big{font:40px Georgia,serif;color:var(--green);line-height:1.2}.big span{font-size:16px;font-family:"Microsoft YaHei",sans-serif}.code{font-family:Consolas,monospace;overflow-wrap:anywhere;font-size:14px}.section{padding-top:45px;margin-top:14px;border-bottom:1px solid var(--line);padding-bottom:34px}.section-num{font:14px Georgia,serif;color:var(--gold);letter-spacing:.1em}.recommend{padding:17px 20px;border-left:4px solid var(--green);background:#e9eee2;margin:22px 0}.version{padding:16px 20px;border-left:4px solid var(--gold);background:#f0e6d7;margin:22px 0}.version strong{color:var(--alert)}
.table-wrap{max-width:100%;overflow:auto;margin:18px 0;border-top:2px solid var(--green)}table{width:100%;border-collapse:collapse;min-width:640px;font-size:15px;line-height:1.65}th,td{padding:12px 13px;text-align:left;vertical-align:top;border-bottom:1px solid var(--line)}th{font-weight:600;background:#e9ede3;color:var(--green)}tbody tr:last-child td{border-bottom:0}tbody tr:nth-child(even){background:#eeeee5}.ruleline{font-size:19px;font-weight:600;margin:24px 0 8px}.steps{padding:16px 18px;border:1px solid var(--line);background:var(--white);font-family:Consolas,"Microsoft YaHei",monospace;overflow-wrap:anywhere}.two-col{display:grid;grid-template-columns:1fr 1fr;gap:30px}.two-col>div{min-width:0}.source-list{padding-left:20px}.source-list li{margin:8px 0;overflow-wrap:anywhere}.price-ladder{display:flex;flex-wrap:wrap;gap:0;border:1px solid var(--line);margin:22px 0;background:var(--white)}.price-ladder div{padding:13px 16px;flex:1;min-width:100px;border-right:1px solid var(--line)}.price-ladder b{display:block;font:23px Georgia,serif}.price-ladder .missing{background:#f3e4cc;color:var(--alert)}.price-ladder small{font-size:14px}
details{margin:20px 0;border-top:1px solid var(--line);padding-top:14px}summary{cursor:pointer;font-weight:600;color:var(--green);padding:8px 0}.decisions{counter-reset:decision}.decision{display:grid;grid-template-columns:34px 1fr;gap:14px;padding:20px 0;border-bottom:1px solid var(--line)}.decision:before{counter-increment:decision;content:counter(decision,decimal-leading-zero);font:22px Georgia,serif;color:var(--gold)}.decision p{margin:0}.foot{font-size:14px;color:var(--muted);padding-top:22px;overflow-wrap:anywhere}
@media(max-width:900px){.shell{grid-template-columns:1fr;padding:24px 20px 55px;gap:28px}.side{position:static;border-top-width:3px;padding-top:12px}.side nav{display:flex;flex-wrap:wrap;gap:10px 20px;margin-top:16px}.side .status{display:none}.brand{font-size:20px}.side p{margin:5px 0}.hero h1{font-size:35px}.two-col{grid-template-columns:1fr;gap:0}.index-row{grid-template-columns:1fr}.index-item+div{border-left:0;padding-left:0;border-top:1px solid var(--line);margin-top:20px}.lead{font-size:17px}.section h2{font-size:27px}.big{font-size:34px}}
@media print{.shell{display:block;padding:0}.side{display:none}body{background:white}details{display:block}.section{break-inside:avoid}.table-wrap{overflow:visible}table{min-width:0}a{color:inherit}.hero h1{font-size:32px}}
</style></head><body><div class="shell">
<aside class="side"><div class="brand">X3 / DEC.</div><p>圣诞加搬 · 林康负责</p><p>源现状摸底<br>2026.11.19</p><nav><a href="#alien">01 异族大富翁</a><a href="#small">02 小额随机转盘</a><a href="#effort">03 人天拆解</a><a href="#decisions">04 可调与待拍</a><a href="#sources">05 源证据</a></nav><div class="status"><strong>本轮范围</strong><p>只读源表与代码<br>未改配置 / 未推仓库<br>未进 Unity / 未取实机图</p></div></aside>
<main><header class="hero"><div class="eyebrow">Source review / Christmas 2026</div><h1>圣诞加搬两项<br>先定搬运范围。</h1><p class="lead">异族大富翁要先区分配置增强和完整玩法；小额随机礼包要保留现金支付后的结果记录。两项都有可复用底座，也都有需要新增的状态与接线。</p><div class="tags"><span class="tag em">源代码与配置已核</span><span class="tag">推荐可调</span><span class="tag">游戏实机未验</span><span class="tag">不是配置定稿</span></div><div class="index-row"><div class="index-item"><div class="meta">X3NEW-4053 · 异族大富翁</div><p>推荐 B：原版玩法本体，排除农场新版</p><div class="big">17–25 <span>人天</span></div></div><div class="index-item"><div class="meta">X3NEW-4054 · P2 21127377</div><p>六档现金链 + 固定与随机奖励 + 五格表现</p><div class="big">6–9 <span>人天</span></div></div></div><p class="meta">估算含研发、配置与关键流程联验；不含整套新美术及商城 / 发版外部等待。按并行条线排期，人天不等于日历天。</p></header>
<section id="alien" class="section"><div class="section-num">01 / ALIEN MONOPOLY</div><h2>玩法差异在“战斗”，不只在棋盘。</h2><p>P2 原版是 28 格回合制：掷骰点数打 BOSS，踩格触发冰火 / 武器 / 回复 / 升级；BOSS 会反击，棋子会死亡复活。X3 现役是 24 格跑圈，已有发奖、后退和加经验三类事件。</p><div class="recommend"><strong>推荐 B · 可调</strong><br>作为新增玩法搬回原版异族循环，复用 X3 公共组件。若选 A，交付口径相应收敛为现役大富翁付费层增强。</div>@@SCOPE@@<div class="version"><strong>同一活动 ID 已换到农场版，不能直接整行复制。</strong><br>更新前归档：20 行 BOSS、HP 40–85、UI 21191420。当前仓：80 行 BOSS（正权重 40 行）、主 UI 21191704，已挂农场开关及三罐存钱罐。推荐 B 以旧版异族为范围锚；归档和当前仓均不冒称线上运行快照。</div><h3>原版循环</h3><div class="steps">消耗普通 / 指定骰 → 按落点权重选点数 → 点数攻击 + 格子效果 → BOSS 反击 / 技能 → 每损失 25% HP 发阶段奖 → 击杀返骰、换 BOSS 新盘</div><p>普通骰不是固定六分之一概率。原版棋盘 28 格每轮重排非起点格；阶段领奖标记、棋子 / BOSS 血量、格子等级与封锁都需要保存和重连恢复。</p><h3>随机骰子包：数值骨架</h3>@@DICE@@<p class="meta">三档权重均为 200 / 100 / 50 / 20 / 10 / 10 / 5 / 1，总和 396；每档每日限 1。最低随机量高于同价普通骰子包，但没有“累计必出最高档”。外显兑换的确定路径也不等于某个美元成本必得。</p><details><summary>配置链与客户端界面坐标</summary><div class="steps">21127704 → map 21510014 → dice 21534001 / 21535001<br>map 21510014 → 2152 格子表 28 行<br>monopoly_monster → 2180 减伤 / 2181 技能 / 击杀掉落</div><ul class="source-list"><li>原版主 prefab：Activity/Module/21201567.prefab；UIActivityMonsterMonopoly 及 Board / Event / RollDice / Quests。</li><li>指定骰、超能骰、复活、存钱罐、兑换、奖励说明弹窗均已定位。</li><li>X3 参考：ActvVoyage 2815–2818，AO 102815–102818；圈数成就 CheckAchievementPackUnlockByVoyageLap；Reward 权重发奖。</li><li>界面已核到 prefab 和代码绑定；本轮没有源游戏实机截图。</li></ul><p><a href="01_异族大富翁_源现状摸底.md">完整摸底：机制、源坐标、复用边界与估算</a></p></details></section>
<section id="small" class="section"><div class="section-num">02 / RANDOM CASH PACKAGE</div><h2>先买现金礼包，再播放五格跑灯。</h2><p>精确源 21127377：英雄、收藏品、机甲、军备、战装五类，每类 6 档。每包包含固定份额，以及服务端随机的一份；购买后拉取实际掉落历史，客户端据此播放动画。</p><div class="price-ladder"><div><b>$1.99</b><small>X3 价格 102</small></div><div><b>$4.99</b><small>105</small></div><div><b>$9.99</b><small>107</small></div><div><b>$14.99</b><small>109</small></div><div><b>$19.99</b><small>111</small></div><div class="missing"><b>$24.99</b><small>现役价格表缺此档</small></div></div><p><strong>每类买满 $76.94；五类全买 $384.70。</strong>每档活动限 1。这个合计是售价相加，不能当作玩家平均花费或最高奖保底成本。</p><h3>同一个界面，源里有两套概率</h3>@@PROB@@<p>例：英雄 $1.99 固定 1，随机再给 1 / 5 / 10 / 50 / 100，最终为 2 / 6 / 11 / 51 / 101。战装 $1.99 固定 8，随机 8 / 16 / 24 / 32 / 40，总期望 26.64。上述期望仅算主材料，不把 VIP 与附赠物混入。</p><div class="version"><strong>原源没有皮肤大奖，也没有 N 次最高档保底。</strong><br>需求里的“外显”若指 X3 外观奖励，需要另定投放与道具映射。本轮沿用名称，不脑补外观奖池。drop 的 [1,500] 是适用购买次数，不是第 500 次必中。</div><h3>什么能复用，什么要新接</h3><div class="two-col"><div><strong>已有底座</strong><p>通用现金礼包与 Reward 能发固定物品和权重随机物品。现役 LuckyWheel 可借转盘表现，公共礼包已有离线发货弹奖补发。</p></div><div><strong>新增重点</strong><p>活动实例 × 类别 × 档位的实际结果记录、重复通知幂等、离线重登回显，以及现金支付成功后的五格动画。临时离线弹奖缓存不能替代永久历史。</p></div></div><p>PayGacha 69 当前是不放回、道具消耗 / 免费抽的另一机制；不能因为名字里有 Gacha 就直接当作本案实现。</p><details><summary>展开 5 类配置与完整 30 档源数值</summary>@@DETAIL@@<div class="steps">21127377 → package 21353250–279 → iap_config 2011400015–44<br>→ iap_template 2013500203–232；status.drop → 21241893–21241922</div><p class="meta">旧汇总的 2013500310–339 属同族第三套等后续版本，不是这 30 行。源 IAP 配置号与价格模板号需分开。</p>@@RAW@@</details><details><summary>客户端界面与支付结果回显</summary><ul class="source-list"><li>主 prefab：Activity/Module/21201437.prefab；UIActivitySmallRandomPackageRecordModule。</li><li>Tabs 五类；List/ScrollView/ViewPort/Content/Item 六档；AutoSizeBG/Cont1–Cont5 五格；BtnBuy 与 GetNum。</li><li>IAPPayNtf → 拉模块历史 → 找已发放数量对应格 → 跑灯；记录来自服务端。</li><li>界面按档推进已核；后档服务端购买前置仍要在实现时明确校验，不能只依赖 UI 锁。</li><li>已核 prefab 与代码绑定；未取游戏实机截图。</li></ul><p><a href="02_小额随机转盘_源现状摸底.md">完整摸底：两层引用、概率、支付与价位缺口</a></p></details></section>
<section id="effort" class="section"><div class="section-num">03 / WORK ESTIMATE</div><h2>算法可以借，状态与接线仍要做。</h2>@@ESTIMATE@@<p>异族 B：服务端及配置 7–10、客户端 7–10、共同联验 3–5；小额：服务端及配置 2–3、客户端 3–4、共同联验 1–2。它们是同一工作量的职责拆法，不另加一遍。两个案子和两端可并行安排。</p><p class="meta">估算前提：异族复用 P2 原版表现结构；不包含农场新版、全套新主题美术或重新制作 3D 动作。小额保留现金购买与源六档结构。实际源窗、素材依赖及商城商品核定后可调整。</p></section>
<section id="decisions" class="section"><div class="section-num">04 / DECISIONS</div><h2>推荐已写明，以下仍可调整。</h2><div class="decisions"><div class="decision"><p><strong>异族范围</strong><br>推荐 B：原版玩法本体；农场规则不自动跟搬。A 为 2–4 人天配置增强备选。<b>可调。</b></p></div><div class="decision"><p><strong>“外显”奖励含义</strong><br>源 21127377 实际投五类养成。目标是否改外观奖励、X3 映射哪些道具，后续明确；本轮不定奖池数量。<b>可调。</b></p></div><div class="decision"><p><strong>$24.99 与包次</strong><br>推荐保留源六档，并把 24.99 列为新价位 / 商城 SKU 接入需求；也可映射现役价位并重算数量。两项进圣诞哪包仍待定。<b>可调。</b></p></div></div><p>下一步先锁源窗、出子系统四栏卡和资源映射。涉及改配置、推仓库、删除时，再向 leader 确认。当前未执行这些动作。</p></section>
<section id="sources" class="section"><div class="section-num">05 / SOURCE EVIDENCE</div><h2>可从入口继续接手。</h2><ul class="source-list"><li><a href="README.md">本轮入口与产物状态</a> · <a href="_决策记录_按模块.md">决策记录</a> · <a href="_换皮清单.md">后续搬运清单</a></li><li><a href="evidence/source_manifest.json">冻结代码 / 表的版本与 SHA</a> · <a href="evidence/p2_rows.json">P2 当前源行</a> · <a href="evidence/p2_legacy_rows.json">异族旧版归档行</a></li><li><a href="evidence/p2_deep_rows.json">价格模板、drop、任务、兑换</a> · <a href="evidence/computed_values.json">30 档计算与随机骰子期望</a></li><li><a href="evidence/p2_prefab_binding.txt">prefab ↔ 代码反查原始输出</a> · <a href="evidence/x3_rows.json">X3 底座配置</a></li></ul><p class="meta">本轮没有定位到可确认权威的源策划活文档；未声称完成源线上实服数值、X3 编译、运行验收或发版。报告基于冻结仓库与注明来源的旧配置归档。</p><div class="foot">P2 client / bundled gs @ @@P2@@<br>X3 dev_festival @ @@X3@@<br>报告不加载外链资源，核心内容可单文件查看；证据链接在完整归档目录中使用。</div></section>
</main></div></body></html>'''
for k,v in {'SCOPE':scope,'DICE':dicehtml,'PROB':probtable,'DETAIL':detail,'RAW':rawtable,'ESTIMATE':estimate,'P2':M['pins']['p2'],'X3':M['pins']['x3_df']}.items():page=page.replace('@@'+k+'@@',v)
(ROOT/'圣诞加搬两项_源现状摸底_20261119.html').write_text(page,encoding='utf-8',newline='')
print('Built HTML and numeric appendices.')
