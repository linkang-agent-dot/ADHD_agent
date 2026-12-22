from pathlib import Path
import json
root=Path.cwd().parent
def src(p):return next(root.glob(p))
def read(p):return src(p).read_text(encoding="utf-8-sig")
g=json.loads(read('X3_黑五_整体*/gt.json'))['arpc_final']['第一批']
weeks=[[ [w[k] for k in ('arpc','fest','nonfest','fpayrate')] for w in g[f]['weeks'][:3]] for f in ['周年','万圣','黑五']]
data=[]
for p in ['X3_一月*1214/持续*.md','P2_*1214/*综合*.md']:
 for row in read(p).splitlines():
  r=row.strip('|').split('|')
  if len(r)==5 and r[1].replace('.','').isdigit():data.append(['X3',r[0],'7天',r[1],r[2],r[3],r[4]])
  if len(r)==14 and r[1][:2].isdigit():data.append(['P2',r[0],r[1]+' '+r[2],r[4],r[5],r[6],r[3]])
assert len(data)==29
page="""<!doctype html><html lang=zh-CN><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>X3 周年至黑五 · 优化复盘</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f3f5f4;color:#172d38;font:15px/1.7 "Microsoft YaHei",sans-serif;font-variant-numeric:tabular-nums}main,nav,header{max-width:1190px;margin:auto;padding:0 25px}header{padding-block:34px 22px}header small{color:#80e3c2;letter-spacing:2px}h1,h2,h3,p{margin:0}h1{font-size:clamp(26px,4vw,42px);letter-spacing:-1px;margin:6px 0}h2{font-size:23px;margin:32px 0 14px}h3{font-size:17px;margin-bottom:8px}p{margin:7px 0;color:#455c66}header p{color:#cedee0}.head{background:linear-gradient(115deg,#112936,#15484a);color:white}.rail{background:white;position:sticky;top:0;z-index:3;border-bottom:1px solid #dae2df}nav{display:flex;gap:24px;overflow:auto;white-space:nowrap}a{color:#087568;text-decoration:none}nav a{padding:13px 0;font-weight:bold}nav a:hover{box-shadow:inset 0 -3px #099e83}section{scroll-margin-top:65px}.grid,.two{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px}.two{grid-template-columns:1.35fr 1fr}article,details{background:white;border:1px solid #dfe6e3;border-radius:14px;padding:20px;min-width:0}small,.note{font-size:13px;color:#586f79}strong{display:block;font-size:30px;line-height:1.4}em,b{color:#007964;font-style:normal}em{display:inline-block;background:#e1f6ed;border-radius:6px;padding:2px 8px;font-size:13px;font-weight:bold;margin-bottom:9px}.warn{background:#fff1dd;color:#954608}.flex{display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap}button,select{border:1px solid #cbdad6;background:white;color:#214550;border-radius:7px;padding:7px 11px;font:inherit;font-size:14px;cursor:pointer}button.on{background:#136c60;color:white}.bar{height:29px;display:flex;color:white;font-weight:bold;line-height:29px;text-align:center}.bar i{background:#0a8975;font-style:normal;border-radius:5px 0 0 5px}.bar span{background:#46687d;border-radius:0 5px 5px 0}.row{margin:11px 0}.scroll{overflow:auto}table{border-collapse:collapse;width:100%;white-space:nowrap;font-size:14px}th,td{text-align:right;padding:9px;border-bottom:1px solid #ebefed}th{background:#f4f7f6;color:#49616b}td:first-child,th:first-child{text-align:left}tr:last-child td{border:0}.foot{border-top:1px solid #e1ebe6;margin-top:13px;padding-top:11px}.band{background:#def0eb;padding:14px 18px;margin-top:14px;border-radius:10px}summary{cursor:pointer;font-weight:bold}details{margin:10px 0}main{padding-bottom:55px}#scores{max-height:410px}#scores th{position:sticky;top:0}#scores td:last-child{font-weight:bold;color:#007762}.sources a{display:block;margin:7px 0} @media(max-width:850px){.grid,.two{grid-template-columns:1fr}main,nav,header{padding-inline:14px}article{padding:15px}nav{gap:18px}h2{font-size:20px}.bar{font-size:13px}}@media print{.rail,button,select{display:none}article,details{break-inside:avoid}#scores{max-height:none}*{print-color-adjust:exact}}
</style>
<div class=head><header><small>X3　/　2026.09 — 12　　运营复盘　　12.15</small><h1>周年 → 万圣 → 黑五</h1><p>黑五扩大了节日购买面。下一步，先看玩家能否顺利开始、持续参与，再看第二笔钱花在哪里。</p></header></div>
<div class=rail><nav><a href=#overview>三节走势</a><a href=#festival>节日打法</a><a href=#other>X3 其他板块</a><a href=#p2>P2 对照</a><a href=#plan>下一轮验证</a><a href=#refs>口径与来源</a></nav></div>
<main><section id=overview><h2>01　增长来自哪里</h2><div class=grid>
<article>黑五 · 日均节日流水<strong>$12,494</strong><b>较万圣 +24.0%</b><p class=note>周年 $9,490　→　万圣 $10,076</p></article>
<article>黑五 · 节日占全游戏流水<strong>32.1%</strong><b>较万圣 +1.0 个百分点</b><p class=note>周年 29.7%　→　万圣 31.1%</p></article>
<article>黑五 · 周节日买家率<strong>57.3%</strong><b>较万圣 +11.3 个百分点</b><p class=note>全游戏付费者中，当周买过节日包的比例</p></article></div>
<p class=note>各节首批服。周年 96 服 / 31 天，万圣 102 服 / 22 天，黑五 93 服 / 24 天。日均和占比取全期，周指标取前三个完整周的均值。</p>
<div class=two><article><div class=flex><h3>每名付费玩家的周消费</h3><div id=buttons></div></div><small><b>■ 节日</b>　■ 非节日　·　美元 / 人</small><div id=bars></div></article>
<article><h3>节日消费拆解</h3><div class=scroll id=split></div><p id=story></p><small>买家周消费按每周节日收入 ÷ 当周节日买家数，再取均值。各列独立平均。</small></article></div>
<div class=band><b>最值得追问的是第二周。</b> 黑五首周节日买家率低于万圣，到第二周升至 65.4%，第三周仍有 61.0%。新增特惠直购、双倍券、集卡册全期合收 $51,816，但特惠直购 237 位买家中只有 7 位首次购买节日包。建议先拆各模块买家重叠，再决定保留哪些入口。</div></section>
"""
def cards(title,id,rows):
 global page
 page+=f'<section id="{id}"><h2>{title}</h2><div class=grid>'
 for tag,h,p,q in rows:
  style="warn" if tag.startswith('△') else ""
  page+=f'<article><em class="{style}">{tag}</em><h3>{h}</h3><p>{p}</p><div class=foot>{q}</div></article>'
 page+='</div></section>'

cards('02　节日里值得保留的做法与代价','festival',[
('复用 · 持续付费','老虎机要看完整七天','前 33 小时只贡献核心收入的 14%。七天连锁与锚点包 ARPC 达 $13.32，接近福箱 $13.78。含通行证后，持续付费系数 49.05%，在 X3 八窗中最高。','触达仅 51.7%，前 20 名占核心收入 66.4%。二期同时看普通玩家首次转动率和榜外收入。'),
('复用 · 大奖承接','弹珠换大奖后，客单翻倍','周年到万圣，弹珠七天收入 $16.3k → $26.3k，买家人均 $43 → $90。万圣同为第二大奖位置的弹珠，买家率 15.7%，高于周年第二轮福箱的 9.1%。','角色和玩法同时变化，无法单独归因。保留下次大奖选型参考，一月按定稿暂不排弹珠。'),
('复用 · 老客加购','折扣券适合推动已有买家再买','一期 3 天让利 $1,483。按万圣同期走势估算，每让 $1 对应多卖 $1.59–2.00，保守估计 $1.15。216 名用券人均为老付费玩家。','一月替换限时抢购。用券后再看七日全游戏消费，排除提前购买。该估算未扣成本。'),
('△ 反例 · 首档','挖孔拉高客单，丢了更多买家','周年到黑五，买家人均 $20.11 → $28.44，买家率 38.3% → 24.2%，七天 ARPC 反降 10.8%。$0.99 首档买家 557 → 434，通行证购买率 10.9% → 6.0%。','两期都玩的 5,332 人中，首日实挖 82.1% → 74.8%。先查到达和首购，再考虑调关卡难度。'),
('△ 反例 · 重复投放','大富翁四期都弱于万圣','万圣到黑五，四期平均买家率 29.5% → 24.9%，付费玩家人均 $11.22 → $8.95。黑五第一期晚开 3 天，后续各期也偏低。','拆新老买家、重复获奖和同期礼包重叠。先核实实际开放时点，单凭四期均值无法定性为疲劳。'),
('分开评价 · 资源消耗','集卡册先看钻石回收','黑五卡册开场 72 小时，3,196 人在钻石货架消耗 1,810 万钻。同期卡册礼包 $4,970.51，未含皮肤礼包。','钻石和现金分列。下期看消耗后的余额、次周活跃和现金购买，避免把钻石折现后计入收入。')])
cards('03　X3 其他板块能借鉴什么','other',[
('公会远航赛 · 流程','先盯从报名到接任务的一步','首期到二期，进界面 65.2% → 67.7%，点参加后接任务 66.5% → 86.2%，接后完成 67.3% → 71.7%。改善最大的是中间一步。','首期有故障且时长不同。二期联盟名次奖当时领取为零，个人榜正常。复开前核对最新结算、升段及领奖。'),
('通行证 · 目标可达','基础次数够满级，付费仍需单验','远航赛二期基础 15 次可满级，任务完成人群满级率 0.16% → 33.3%，达到 30% 目标。通行证买家却仅 41 → 43。','保留免费进度目标，付费轨单看预览、购买和领奖。节日也可把完成率与购买率分开验。'),
('新服 · 付费节奏','保护首购期，先观察 D16–18','最新完整 16 服中，前七天贡献 D1–32 商品首购的 89.3%。主样本 D14–15 到 D16–18，商品付费率 9.15% → 8.94%，客单 $46.11 → $31.80。','D16–19 已有航海或钓鱼。若试轻活动，匹配同服龄对照，观察整服收入及英雄、海妖、尼罗的变化。')])
cards('04　P2 的经验，哪些值得在 X3 试','p2',[
('探宝 · 两个首周','参与天数相近，购买差距很大','9/22 → 10/21，人均操作 4.53 → 4.50 天，买家率 34.0% → 48.8%，买家人均 $33.72 → $61.56，日均 ARPC $1.639 → $4.290。','一月探宝优先记录首次遇到奖励目标、首购和二购。两期结果提示购买差异，尚不能锁定哪项配置有效。'),
('挖孔 · 两个完整七天','拆开首购和买后进度','3/27 → 8/12，买家率仅差 0.6 个百分点，但买家人均 $76.02 → $97.57，操作 3.46 → 4.26 天。持续付费系数 21.2% → 20.8%。','两期扣减日志类型不同。值得查首购后多过几关、是否同日加购，暂不能认定新机制促进跨日复购。'),
('老虎机 · 跨项目','X3 保留自己的持续付费优势','P2 单期日均 ARPC $4.431，X3 黑五 $2.035。持续付费系数分别为 19.9% 和 49.05%，持续参与为 35.2% 和 55.21%。','先看 P2 首次购买时玩家能拿到什么，再对照 X3。服龄和礼包归类有差异，不直接采用 P2 收入目标。')])
page+="""
<article style="margin-top:14px"><div class=flex><h3>七日玩法对照　<span id=count></span></h3><div><select aria-label=项目 id=project><option>全部项目</option><option>X3</option><option>P2</option></select> <select aria-label=排序 id=metric><option value=6>综合分 ↓</option><option value=3>日均 ARPC ↓</option><option value=4>持续付费 ↓</option><option value=5>持续参与 ↓</option></select></div></div>
<p class=note>按列排序，可点玩法名称筛选同类。X3 取三节 8 窗，P2 补充 2026 年 21 窗，含周年前样本。金额为美元。</p><button id=reset hidden>查看全部玩法</button><div id=scores class=scroll></div></article>
<section id=plan><h2>05　下一轮先验证什么</h2>
<p>已定排期包含新年首周开箱、1 月 18–24 日探宝与小额全垒打同期、老虎机二期典藏排行 TOP20 拿齐全套。下列实验供讨论，不改变现有排期。</p>
<details open><summary>优先 1　探宝首日能否让更多玩家回来继续玩？</summary><p>借用远航赛的分步漏斗和挖孔的同人群观察。先核实探宝是否有可恢复进度。有进度时，实验组在原入口显示当前阶段和剩余次数，对照组保留原样。奖励、价格、直达路径保持一致。</p><p>开放前锁定已解锁且近七天登录玩家，按服和上期参与分层随机。主指标为七天实际操作人天 ÷（名单人数 × 7）× 100。建议提升至少 1 分且 95% 置信区间下界高于零才推广。只提前首日、不提高全期则不推。并查全垒打及全游戏收入。</p></details>
<details open><summary>优先 2　典藏套装能否带动榜外玩家继续收集？</summary><p>保留排行和奖池。比较原预览与突出“下一款还差多少”的版本。若共享榜会相互影响，按独立榜组随机。主看开场前按历史消费分层的中大额玩家七日二购率，分母固定为该层首购买家，同时看首购覆盖、全层人均收入和持续付费。</p><p>榜外收入只用于解释，避免用实验后的排名分组判断因果。若增长仅来自头部或挤掉同期礼包，暂缓扩展。榜组不足时仅做描述性复盘。</p></details>
<details open><summary>优先 3　折扣券能否增加整周消费？</summary><p>同档期、同礼包，在可分组条件下随机留出无券组。按发券资格统计全部玩家，比较三天活动线与后四天全游戏消费，汇总七日人均实付。同步看让利和非节日消费。若前三天上涨、七天回落至持平，按消费前移处理。</p></details>
<div class=band><b>建议先拍板第一项。</b> 探宝已有排期，可先做低改动的入口验证。若只能补数据，优先打通“曝光 → 首次操作 → 次日继续 → 首购 → 二购”，并单列未购买但持续参与的人群。</div></section>
<section id=refs><h2>06　口径与来源</h2><details><summary>指标如何算，哪些数字不能相加</summary><p>周 ARPC 为当周收入除以当周全游戏去重付费人数。周年从 9/4、万圣从 10/16、黑五从 11/13 起切周。全期日均为节日收入除以实际天数。节日买家率分母为同期全游戏付费人数。跨节对照未控制服龄、主题、并行活动，不能证明因果。</p><p>七日日均 ARPC 为玩法线收入 ÷ 同窗全游戏付费人数 ÷ 7。持续付费 P 为各买家（七日金额平方 ÷ 每日金额平方和 − 1）÷ 6 后按收入加权。持续参与 D 为（参与者平均操作天数 − 1）÷ 6。综合分 = 日均 ARPC × [1 + 0.6(P − 0.20618) + 0.3(D − 0.56962)]。沿用 12 月 14 日试算，未做预测校准。</p><p>黑五老虎机核心包 $27,388，七日对照含通行证后为 $29,287。P2 按礼包名称与主道具扣减识别，部分取首七天。不同礼包集合与不同窗口不相加。</p></details><details class=sources><summary>打开本地原报告与决策记录</summary><p>数据快照截至 2026-12-15。看板离线可用，以下链接需本机知识库。</p>"""
for pattern in ['X3_黑五_整体*/*FINAL.html','X3_万圣_整体*/*FINAL.html','X3_周年庆_整体*/*FINAL.html','X3_老虎机*/*整期FINAL.html','X3_黑五_折扣*/*FINAL.html','X3_黑五_挖孔*/*FINAL.html','X3_黑五_集卡册*/*FINAL.html','X3_公会远航赛_二*/*FINAL.html','X3_D33*/X3*.html','X3_一月*1214/持续*.md','X3_一月*1214/一月*.md','P2_*1214/*综合*.md']:
 f=src(pattern)
 page+=f'<a href="{f.as_uri()}">↗　{f.stem}</a>'
page+='</details></section></main><script>const W='+json.dumps(weeks)+',D='+json.dumps(data,ensure_ascii=False)

page+="""
const $=id=>document.getElementById(id),names=['周年','万圣','黑五'],fmt=n=>n.toFixed(1),pct=n=>fmt(n*100)+'%',table=(h,r)=>'<table><thead><tr>'+h.map(x=>'<th>'+x+'</th>').join('')+'</tr></thead><tbody>'+r.map(a=>'<tr>'+a.map(x=>'<td>'+x+'</td>').join('')+'</tr>').join('')+'</tbody></table>'
function show(k){
$('buttons').innerHTML=['三周均值','W1','W2','W3'].map((t,i)=>'<button class="'+(i==k?'on':'')+'" onclick="show('+i+')">'+t+'</button>').join('')
let a=W.map(v=>{let w=k?[v[k-1]]:v;return [0,1,2,3,4].map(j=>w.reduce((s,r)=>s+(j==4?r[1]/r[3]:r[j]),0)/w.length)})
$('bars').innerHTML=a.map(([t,f,n],i)=>'<div class=row><div class=flex>'+names[i]+'<b>$'+fmt(t)+'</b></div><div class=bar><i style="width:'+f/1.4+'%">'+fmt(f)+'</i><span style="width:'+n/1.4+'%">'+fmt(n)+'</span></div></div>').join('')
$('split').innerHTML=table(['节日','买家率','买家周消费'],a.map((r,i)=>[names[i],pct(r[3]),'$'+fmt(r[4])]))
$('story').innerHTML=['黑五比万圣，更多付费玩家买了节日包，买家周消费却有所下降。','黑五首周总消费走高，主要来自非节日部分。','黑五第二周买家率跃升，买家周消费下降最明显。','黑五第三周仍有六成付费者买了节日包。'][k]}
show(0)
let filter=''
function render(){let p=$('project').value,k=+$('metric').value,rows=D.filter(r=>(p=='全部项目'||r[0]==p)&&(!filter||r[1].includes(filter))).sort((a,b)=>parseFloat(b[k])-parseFloat(a[k]))
$('count').textContent=rows.length+' 窗';$('reset').hidden=!filter
$('scores').innerHTML=table(['项目','玩法','窗口','日均 ARPC','持续付费','持续参与','综合分'],rows.map(r=>[r[0],'<button>'+r[1]+'</button>',...r.slice(2)]))
$('scores').scrollTop=0}
$('scores').onclick=e=>{if(e.target.tagName=='BUTTON'){filter=e.target.textContent.replace(/^(周年|黑五|万圣)|GACHA/g,'');render()}}
$('reset').onclick=()=>{filter='';render()};$('project').onchange=()=>{filter='';render()};$('metric').onchange=render;render()
</script></html>"""
Path('周年至黑五优化看板.html').write_text(page,encoding='utf8')

