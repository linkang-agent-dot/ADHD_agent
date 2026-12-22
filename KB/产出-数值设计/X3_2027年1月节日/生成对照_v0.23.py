from pathlib import Path
import json,threading,base64,datetime as dt
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
src=Path(r'C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\皮肤投放盘点_20261209')
css=(src/'template.html').read_text(encoding='utf-8').split('<style>')[1].split('</style>')[0]
d=json.JSONDecoder().raw_decode((src/'demo/index.html').read_text(encoding='utf8').split('const D=')[1])[0]
imgs=json.loads(Path('投放图素材.json').read_text())
names={c['id']:c['name'] for c in d['cards']}
names.update({'103901':'星马赐福·卡蜜拉','103005':'圣夜猎红·弗莱彻','103407':'圣夜兔影·霍普金斯','101404':'极光灵鹿·柳柳'})
for c in d['cards']:
 for suf,key in [('5','ch'),('9','f')]:
  path=c.get(key) or c.get('f') or c.get('ch')
  if path and (src/'demo'/path).is_file() and c['id']+suf not in imgs: imgs[c['id']+suf]='data:image/webp;base64,'+base64.b64encode((src/'demo'/path).read_bytes()).decode()
page="""<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>X3 一月与十二月投放对照 v0.23</title><style>"""+css+"""
header{padding:16px 3%}header h1{font-size:24px}main{padding:0 3% 28px}button{border-radius:7px;background:#24334c;padding:6px 16px;border:0;cursor:pointer}button.active{background:#edca7e;color:#162035}h2{margin:16px 0 8px}.g-row{grid-template-columns:265px 1fr;min-height:41px}.g-ov{left:265px}.g-in{min-width:990px}.gantt{padding-bottom:8px}.g-track{height:41px}.grp .g-track{height:25px}.g-name{padding-left:6px}.g-ticks i{white-space:nowrap}.g-bar{justify-content:center;top:5px;cursor:pointer}.g-bar:hover{filter:brightness(1.35)}.g-bar.st-pending{border-style:dashed}.g-bar span{font-size:12px}.compare{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}.compare div{background:var(--panel);padding:12px 16px;border-radius:10px;border-top:2px solid #5978b4}.compare b{color:var(--gold)}.compare p{margin:5px 0}.compare small,footer{color:#abbad1}.compare strong{color:#ffca84}footer{margin-top:12px}dialog{background:var(--panel);color:white;border:1px solid var(--line);border-radius:14px;text-align:center;max-width:90vw}dialog::backdrop{background:#030711bb}figure{display:inline-grid;max-width:170px;margin:6px;font-size:12px}figure img{width:100%;height:210px;object-fit:contain}article[hidden]{display:none} @media(max-width:820px){.compare{grid-template-columns:1fr}}@media print{header button{display:none}body{print-color-adjust:exact}}
.sheet{overflow:auto;border:1px solid var(--line);border-radius:10px}.sheet table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums}.sheet :is(th,td){padding:6px 14px;text-align:right;white-space:nowrap;border-bottom:1px solid var(--line)}.sheet :is(th,td):first-child{text-align:left}.sheet th,.sheet tr:nth-child(even){background:var(--panel)}.sheet b{color:var(--gold)}#basis p{color:#c9d7ee}.why{color:#a1d8ff;font-size:13px;margin:6px 0 10px}.why button{color:#ffe19d;padding:3px 10px}.g-bar.st-new{--c:#ce94ff;background:#563483;border-color:#d799ff;font-weight:700}.g-bar.st-new span{color:#fff}.g-row:has(.st-new) .g-name{color:#ddbaff;font-weight:700}.g-row:has(.st-new) small{font-weight:400}.g-bar.st-new:before{content:attr(data-kind);background:#e6caff;color:#42176c;font-size:11px;border-radius:4px;padding:1px 5px;margin-right:4px}.gap :is(th,td){text-align:left;white-space:normal;vertical-align:top;line-height:1.5;padding:9px 12px}.gap table{min-width:920px;table-layout:fixed}.gap th:first-child{width:15%}.gap th:last-child{width:29%}.gap td:first-child{color:var(--gold)}.gap td:nth-child(4){color:#dabbff}#summary footer button{background:#39496c;margin:0 8px}header{font-size:13px}header button{padding:6px 12px}</style><header><h1>X3　<em>一月新年季 × 十二月圣诞季</em>　投放对照　<span style="font-size:14px">v0.23</span></h1>
<button class="active" onclick="view(0)">三周对照</button> <button onclick="view(1)">只看一月</button> <button onclick="view(2)">只看十二月</button> <button onclick="view(3)">指标与依据</button> <button onclick="view(4)">含圣诞对照</button> <button onclick="view(5)">三节查漏</button> <button onclick="view(6)">优化跟进</button> <button onclick="view(7)">未决清单</button>　 <span style="color:#d9afff;font-weight:700">● 一月新增 / 优化</span>　<span style="color:#3ecf8e">● 已有投放口</span>　<span style="color:#f5a524">┄ 候选或待核</span>　<span style="color:#7aa2ff">● 常规玩法与配套</span>　点击横条查看详情</header><main>
<article id="summary"><h2>同周对照 <small>两期各 21 天，按周一对齐。十二月取圣诞排期，一月为讨论稿。</small></h2><div class="compare">
<div><b>W1　开场奖励</b><p>12 月　福箱积分榜投赛米拉，另有凌霜礼包。</p><p>1 月　开箱＋盖楼、酒馆、许愿池、航海普通 P1。</p><strong>待补　开箱本身的大奖、保底和获取方式。</strong></div>
<div><b>W2　玩法与兑换</b><p>12 月　挖孔投海妖和航迹，工坊另投主城。</p><p>1 月　探宝＋超级全垒打、航海普通 P2。</p><strong>待补　探宝奖励、行军款式和兑换币来源。</strong></div>
<div><b>W3　收官奖励</b><p>12 月　异族排行投两款皮肤，另有柳柳礼包。</p><p>1 月　老虎机二期投放典藏系列，集齐解锁私密皮肤。</p><strong>已定　TOP20 可拿齐典藏全套。其他名次与付费深度后定。</strong></div></div>
<footer>鉴藏册和纪念册各带一个同步皮肤礼包。卡蜜拉阶梯排第二周。折扣券替代抢购，双倍券不做。每日礼包与全垒打错开。<button onclick="view(4)">黑五 × 圣诞 × 一月 ↗</button>　<button onclick="view(5)">周年 × 万圣 × 黑五查漏 ↗</button>　<button onclick="view(6)">优化跟进 ↗</button> 6 项新增玩法与优化，另配 1 项典藏收集活动。</footer></article>"""
used=set()
def start(title,day,labels):
 global page,base
 base=day
 page+='<article><h2>'+title+'</h2><div class="gantt"><div class="g-in"><div class="g-row head"><div class="g-name">活动 / 获取方式</div><div class="g-ticks">'
 for i in range(21):
  t=day+dt.timedelta(days=i)
  page+=f'<i style="left:{(i+.5)/21*100}%">{t.month}/{t.day}</i>'
 page+='</div></div><div class="g-ov">'+''.join(f'<div class="g-phase" style="left:{i*100/3}%"><b>W{i+1}　{n}</b></div>' for i,n in enumerate(labels))+'</div>'
def group(n):
 global page
 page+=f'<div class="g-row grp"><div class="g-name"><b>{n}</b></div><div class="g-track"></div></div>'
def row(n,a,b,sub,label,st='play',ids='',note=''):
 global page
 ids=ids.split() if isinstance(ids,str) else ids
 used.update(ids)
 icons=''.join(f'<img src="{imgs[k+"5"]}" alt="{names[k]}" title="{names[k]}">' for k in ids)
 date=lambda i:(base+dt.timedelta(days=i-1)).strftime('%m.%d')
 page+=f'<div class="g-row"><div class="g-name">{n}<small>{date(a)} – {date(b)} · {sub}</small></div><div class="g-track"><button class="g-bar st-{st}" data-kind="{"新增·优化" if n.endswith("优化") else "新增"}" style="left:{(a-1)*100/21}%;width:{(b-a+1)*100/21}%" data-ids="{" ".join(ids)}" data-note="{note}" title="{n}　{date(a)} – {date(b)}　{sub}">{icons}<span>{label}</span></button></div></div>'
def end(note):
 global page
 page+='</div></div><footer>'+note+'</footer></article>'
start('一月　01.11 – 01.31 <small>新年烟花季 · 草案</small><div class="why">历史七日综合分　 W1 开箱（X3）1.635　｜　W2 探宝（P2 两期中位数）2.974　｜　W3 老虎机（X3）2.371　 <button onclick="view(3)">查看优化指标与排期依据 ↗</button></div>',dt.date(2027,1,11),['开箱＋盖楼','探宝＋超级全垒打','老虎机二期＋猜酒杯三期＋黑市'])
group('01　外显投放与返场')
row('元旦阶梯礼包 · 卡蜜拉',8,14,'103901 · 第二周','星马赐福 · 卡蜜拉','play','103901','第二周独立阶梯礼包，档位待定。')
row('新年藏宝图累充 · 大奖待定',1,21,'贯穿大奖','主城返场为候选 · 核对第 10 日大奖','pending')
row('探宝集市 · 行军返场',8,14,'仅随探宝开放','行军款式待选','pending')
row('典藏系列 · 收集进度活动',15,21,'老虎机二期投放 · 集齐解锁私密皮肤','典藏收集 · 集齐领私密皮肤',st='new',note='同一主题下，每款有不同配色、姿势动作与视角。按不同款式累计，不做单款升级。由老虎机二期投放，排行榜 TOP20 能拿齐全套，集齐解锁私密皮肤。角色、款数和获取门槛待定；属性待参考 P2 新数值体系。')
group('02　每周玩法与配套')
row('新年酒馆',1,7,'暂排首周 · 7 天','酒馆 · 首周')
row('许愿池',1,7,'暂排首周 · 随酒馆同开','许愿池 · 7 天')
row('开箱',1,7,'复开','开箱 ＋ 补给')
row('新年每日礼包',1,7,'仅首周 · 与全垒打错开','每日礼包 · 1 月 17 日结束')
row('折扣券',5,7,'暂排首周周五至周日','折扣券',note='替代限时抢购。暂排 1 月 15–17 日，避开第二周全垒打首购与第三周黑市。适用商品与折扣规则待定。')
row('节日集市 · 开箱',1,7,'随开箱开放','开箱集市 · 暂排','pending',note='随开箱结束关闭。具体兑换内容待定。')
row('盖楼 · 摩天计划',1,7,'P2 搬运 · 1 月 11–17 日','盖楼 · 投放门头套装',st='new',note='门头套装随盖楼投放，不再单开拜访礼包。获取条件、末日开楼与结算时点待定。')
row('探宝',8,14,'P2 搬运 · 主玩法','探宝 · 7 天',st='new',note='第二周与超级全垒打同期。奖励和补给方案待定。新年藏宝图累充仍贯穿三周。')
row('节日集市 · 探宝',8,14,'随探宝开放','探宝集市 · 暂排','pending',note='随探宝结束关闭。具体兑换内容待定。')
row('超级全垒打',8,14,'小额副玩法 · 与探宝同期','超级全垒打 · 累购送击球皮肤',st='new',note='首购半价，每棒必得，一键自动随机蓄力。演示不发奖、不计进度。取消每日免费棒和双榜，只留个人最远纪录。价格、概率、累计购棒门槛与皮肤资源待核。')
row('老虎机二期优化',15,21,'新增优化 · 主玩法','老虎机二期优化 · 典藏系列',st='new',note='典藏系列从本期老虎机获取，同期开收集进度活动。保留 BP 和转币礼包。优化提案：有余额且当日未转时，入口显示当前倍率与可转次数。首次转动后撤下。独立累充和 BP 奖励待定。')
row('↳ 老虎机排行榜',15,21,'随老虎机二期 · 保留榜位','TOP20 可集齐典藏全套',note='保留排行榜和付费深度拓展空间。TOP20 能拿齐典藏全套，集齐解锁私密皮肤。其他名次、计分、发奖与补齐方式留待设计。')
row('节日集市 · 老虎机二期',15,21,'随老虎机二期开放','老虎机二期集市 · 暂排','pending',note='随老虎机二期结束关闭。具体兑换内容待定。')
row('猜酒杯三期优化',15,19,'新增优化 · 副玩法','猜酒杯三期优化 · 5 天',st='new',note='优化提案：正式关首次未全对后，展示上次选择及锁定杯位，已占用颜色置灰。不揭示答案。')
row('黑市',15,21,'独立活动 · 第三周','黑市 · 个人折扣货架',st='new',note='个人随机货架、会员卡折扣、锁定商品和每日砍价。商品池、价格及次数待定。门头套装由第一周盖楼投放。')
group('03　航海之路 · 2＋1')
row('航海之路 · 普通 P1',1,7,'第一周','普通大富翁 P1')
row('航海之路 · 普通 P2',8,14,'第二周','普通大富翁 P2')
row('航海之路 · 异族',15,21,'第三周','异族大富翁')
group('04　预购、收藏与贯穿活动')
row('新年预购',1,21,'暂排 21 天','预购 · 分日奖励待定')
def album(name,first,last,desc):
 row('新年'+name,first,last,desc,name+' · '+str(last-first+1)+' 天')
 row('↳ '+name+'皮肤礼包',first,last,'与'+name+'同步开关',name+'皮肤礼包 · 款式待选','pending',note='随'+name+'同步开放和结束，角色待选。')
album('鉴藏册',1,21,'暂排三周')
album('纪念册',8,21,'暂排后两周')
for n,x in [('新年签到','签到奖励待定'),('新年藏宝图累充','计入礼包和达标天数待核')]:row(n,1,21,'21 天',n+'　/　'+x)
end('酒馆、预购、鉴藏册、纪念册及两个配套皮肤礼包已列入计划，日期暂排。卡蜜拉阶梯排在第二周，两个配套礼包各随对应册子同步开关。弹珠二期留待下期评估。')
start('十二月　12.14 – 01.03 <small>圣诞季 · 依据 12 月 11 日记录修订，非线上实况</small>',dt.date(2026,12,14),['福箱','挖孔','异族大富翁'])
group('01　皮肤与外显投放')
row('圣诞福箱 · 积分榜',1,7,'赛米拉系列','赛米拉＋冠环','live','101706 101707 101708 101709 10261')
row('换装卡包 · 凌霜',1,7,'直购','圣夜松翠','live','104305')
row('圣诞挚礼 · 赛米拉',1,21,'贯穿累充 $800 档','酒红蔷薇','live','101710')
row('圣诞预购',1,21,'分日领取','雪景水晶球','live','1045')
row('远航赛 · 圣诞船',1,21,'随开期换船','圣诞船 1–3 阶','live','938101')
row('挖孔 · 极光星海',8,12,'缩短至 5 天','海妖等','live','40020303 40020302 10263 3049')
row('星辉礼堡 · 战车抽奖',8,14,'按原计划','金树星辉号＋航迹','live','48 3048')
row('圣诞礼物工坊 · 掉落合成',8,14,'按原计划','工坊奖励','live','102103 13871006 1046 1047 3002 10009')
row('返场阶梯 · 小红帽典藏',8,14,'换装档位待核','本体＋两档换装待核','pending','103001 103003 103004','原阶梯表包含两款换装，后续记录要求屏蔽 103003、103004。需核对屏蔽范围及实际奖励。')
row('圣夜纪念册 S1 · 柳柳',11,21,'配套皮肤礼包','极光灵鹿','live','101404')
row('异族大富翁 · 排行',15,21,'1350 分 / TOP 50','圣夜猎红＋圣夜兔影','live','103005 103407','沿用原第三周日期，是否提前待核。680 分档已撤。')
row('打飞艇 · NIKKE 版',15,21,'原案 · 落地待核','爱莉希雅系列','pending','104006 104007 104008 104009 10262')
group('02　每周玩法与配套')
for n,a,b,x in [('福箱通行证',1,7,'福箱 BP'),('圣诞珍宝集市',1,7,'集市'),('圣诞酒馆',1,7,'七日分阶段'),('许愿池',1,7,'许愿池'),('圣诞倒数日历',1,7,'七日签到'),('圣诞累充 ＋ 每日豪礼',1,7,'首周累充与豪礼'),('圣诞每日礼包',1,7,'仅首周'),('圣诞幸运转盘',1,7,'小额随机礼包'),('航海之路 · 普通大富翁 P1',1,7,'含巡航通行证'),('折扣券 · 首轮',5,7,'折扣券'),('普通大富翁 P2',8,12,'缩短至 5 天'),('双倍券',11,17,'领券 ＋ 礼包专区'),('圣诞猜酒杯',15,21,'猜酒杯'),('跨年折扣券',18,20,'折扣券')]:row(n,a,b,str(b-a+1)+' 天',x)
group('03　其他贯穿活动')
row('圣夜永冬鉴藏册',1,21,'收藏册','圣夜永冬鉴藏册')
row('OAP 网页累充返利',1,21,'独立推进','网页活动 · 窗口待核','pending')
end('日期待核　挖孔与普通大富翁 P2 于 12 月 25 日结束。第三周暂按 12 月 28 日开始，26–27 日主玩法如何衔接待确认，其他活动仍在。限时抢购未列入。<br>依据　十二月《皮肤投放盘点》、iGame 主批草稿及目录后续定稿。相同活动仅在一组展示，点击头像横条查看具体款式。')
page+='<article id="basis" hidden><h2>一月优化指标　<small>六条优化线 · 八项开发内容 · 一月待实测</small></h2><div class="sheet gap" id="metrics"><table><thead><tr><th>方向</th><th>内容</th><th>重点指标</th><th style="width:40%">判断依据</th></tr></thead><tbody><tr><td>深度付费</td><td>典藏收集、老虎机二期</td><td>日均 ARPC</td><td>看完整收集目标能否带动人均收入。</td></tr><tr><td>小额付费</td><td>超级全垒打</td><td>持续付费系数</td><td>看首购后消费是否分布到多天。</td></tr><tr><td>持续付费</td><td>藏宝图充值签到</td><td>持续付费系数</td><td>只与相同开放天数的方案比较。</td></tr><tr><td>玩法体验</td><td>探宝、盖楼、猜酒杯三期</td><td>持续参与系数</td><td>按实际游玩天数统计，排除自动回收。</td></tr><tr><td>外显返场</td><td>黑市</td><td>日均 ARPC</td><td>只计一次实际购买收入，关注同期商品分流。</td></tr><tr><td>外显投放模式迭代</td><td>直售、阶梯、玩法奖励的获取方式</td><td>标准化日均 ARPC</td><td>同款同窗对比，拆看原始收入、持续付费和参与变化。跨活动评估，不重复计单。</td></tr></tbody></table></div><h2>外显投放模式迭代　<small>保留黑市作为返场渠道，下面只看获取方式</small></h2><div class="compare"><div><b>已定　门头从礼包转入盖楼</b><p>原先通过拜访礼包直接购买，现在通过盖楼获取。建议按楼层逐件解锁，套装终点和各件顺序待定。</p></div><div><b>已定　典藏按不同款式收集</b><p>至尊按单款升级，典藏按不同款式累计，集齐解锁私密皮肤。两条线并行，榜奖 TOP20 可拿齐典藏。</p></div><div><b>建议试验　行军外观分段获取</b><p>保留探宝集市整件兑换作为对照。试验组按进度领同款兑换材料，剩余部分在集市补齐。保持总成本和奖励一致。</p></div></div><footer>历史依据　周年、万圣、黑五前六日复盘中，外显直售、主城和行军线收入的 68%–89% 来自大 R 与超 R。该结果只描述付费集中度。<br>评估　优先同款、同为七天、分组对照。比较探宝整条线的标准化日均 ARPC，不把整条线收入归给行军外观。没有可比参与数据的直售只看原始日均 ARPC。五天及三周活动按同周期另比。</footer><h2>排期依据\u3000<small>2026.12.14 已有试算 · 美元 / 游戏付费者 / 日 · 仅作历史比较</small></h2>\n<div class="compare"><div><b>W1\u3000开箱\u30001.635</b><p>周年开箱的持续参与系数为 58.45%，持续付费系数为 29.30%。用于首周开场，盖楼投放门头套装。</p></div>\n<div><b>W2\u3000探宝（P2）\u30002.974</b><p>P2 两期持续参与系数中位数为 58.5%，参与者平均玩 4.51 天。第二周用探宝替换挖孔，搭配小额全垒打。</p></div>\n<div><b>W3\u3000老虎机\u30002.371</b><p>黑五持续付费系数 49.05%，综合分在这 8 个窗口中最高。收官周重点看跨日购买。</p></div></div>\n<h2>X3\u3000七日活动逐期对照 <small>按调整后日均 ARPC 排序</small></h2><div class="sheet"><table><thead><tr><th>历史活动</th><th>原始日均ARPC</th><th>持续付费系数</th><th>持续参与系数</th><th>综合分</th><th>一月安排</th></tr></thead><tbody><tr><td>黑五老虎机</td><td>2.035</td><td>49.05%</td><td>55.21%</td><td><b>2.371</b></td><td>W3</td></tr><tr><td>黑五钓鱼</td><td>2.144</td><td>18.88%</td><td>54.94%</td><td><b>2.109</b></td><td>仅作对照</td></tr><tr><td>万圣弹珠</td><td>2.031</td><td>22.66%</td><td>59.68%</td><td><b>2.072</b></td><td>仅作对照</td></tr><tr><td>周年开箱</td><td>1.548</td><td>29.30%</td><td>58.45%</td><td><b>1.635</b></td><td>W1</td></tr><tr><td>周年挖孔</td><td>1.101</td><td>17.94%</td><td>57.61%</td><td><b>1.085</b></td><td>仅作对照</td></tr><tr><td>周年弹珠</td><td>1.038</td><td>14.60%</td><td>56.32%</td><td><b>0.999</b></td><td>仅作对照</td></tr><tr><td>黑五挖孔</td><td>0.982</td><td>22.36%</td><td>58.72%</td><td><b>0.997</b></td><td>仅作对照</td></tr><tr><td>周年扭蛋</td><td>0.223</td><td>10.66%</td><td>18.09%</td><td><b>0.184</b></td><td>仅作对照</td></tr></tbody></table></div><p>万圣弹珠得分高于周年开箱。首周开箱沿用已定排期，弹珠二期留待下期。猜酒杯在 X3 万圣只开 5 天，参与者平均玩了 2.37 天，未放入七日排名。</p><h2>P2　探宝 · 第二周主玩法</h2><p>9 月 22 日首七天，参与者平均玩 4.53 天，综合分 1.556。10 月 21 日首七天，平均玩 4.50 天，综合分 4.392。两期参与天数接近，收入表现差异较大。2.974 是两期综合分中位数，不能据此预测 X3 收入。</p><h2>P2　新搬运副玩法 <small>黑五首七日直接礼包 · 缺实际参与天数，无法计算综合分</small></h2><div class="sheet"><table><thead><tr><th>档期</th><th>原型</th><th>原始日均ARPC</th><th>游戏付费者</th><th>买家</th><th>跨日买家</th><th>跨日买家占比</th><th>持续付费系数</th></tr></thead><tbody><tr><td>W1</td><td>摩天计划 21129621</td><td><b>0.890</b></td><td>3725</td><td>574</td><td>168</td><td>29.3%</td><td>11.5%</td></tr><tr><td>W2</td><td>超级全垒打 21129703</td><td><b>0.962</b></td><td>3635</td><td>840</td><td>413</td><td>49.2%</td><td>38.1%</td></tr></tbody></table></div><p>全垒打买家中有 49.2% 在至少两天购买，盖楼为 29.3%。盖楼首周未覆盖全期。两项均按已定方向排入，不能据此推算 X3 额外收入。</p><h2>P2\u3000同口径参考 <small>21 个七日窗口 · 按玩法取各列中位数，跨项目分开看</small></h2><div class="sheet"><table><thead><tr><th>玩法</th><th>期数</th><th>综合分</th><th>原始日均ARPC</th><th>持续付费系数</th><th>持续参与系数</th><th>平均参与天数</th><th>买家渗透率</th></tr></thead><tbody><tr><td>老虎机</td><td>1</td><td><b>4.122</b></td><td>4.431</td><td>19.9%</td><td>35.2%</td><td>3.11</td><td>17.6%</td></tr><tr><td>挖孔</td><td>6</td><td><b>4.046</b></td><td>4.221</td><td>20.8%</td><td>45.1%</td><td>3.71</td><td>44.5%</td></tr><tr><td>掉落合成</td><td>1</td><td><b>3.176</b></td><td>3.036</td><td>27.4%</td><td>58.8%</td><td>4.53</td><td>21.5%</td></tr><tr><td>猜酒杯</td><td>4</td><td><b>3.173</b></td><td>3.397</td><td>17.8%</td><td>42.9%</td><td>3.57</td><td>19.6%</td></tr><tr><td>探宝</td><td>2</td><td><b>2.974</b></td><td>2.964</td><td>17.6%</td><td>58.5%</td><td>4.51</td><td>41.4%</td></tr><tr><td>异族大富翁</td><td>2</td><td><b>2.864</b></td><td>2.922</td><td>27.7%</td><td>37.6%</td><td>3.26</td><td>29.0%</td></tr><tr><td>弹珠GACHA</td><td>2</td><td><b>2.779</b></td><td>2.989</td><td>23.1%</td><td>28.8%</td><td>2.73</td><td>19.3%</td></tr><tr><td>推币机</td><td>1</td><td><b>2.387</b></td><td>2.279</td><td>34.1%</td><td>45.8%</td><td>3.75</td><td>17.4%</td></tr><tr><td>钓鱼</td><td>2</td><td><b>2.165</b></td><td>2.273</td><td>19.2%</td><td>43.6%</td><td>3.61</td><td>25.4%</td></tr></tbody></table></div><p><b>综合分</b> = 日均 ARPC × [1 + 0.6 × (持续付费系数 − 0.20618) + 0.3 × (持续参与系数 − 0.56962)]</p><footer>日均 ARPC = 七日活动收入 ÷ 同期全游戏付费人数 ÷ 7。个人等效付费天数 = 总金额² ÷ 各日金额平方和。持续付费系数按收入加权平均（等效付费天数 − 1）÷ 6，持续参与系数取（参与者平均实际玩法天数 − 1）÷ 6。比例以小数代入。<br>来源\u300012 月 14 日《持续性调整日均ARPC试算》《P2节日活动综合评价》《一月新搬运选型》及 X3 节日体验验证表。历史分数可辅助选型，不能证明哪一周投放最优。</footer></article>'
page+='<article id="gap" hidden><h2>三期查漏\u3000<small>黑五 11.13–12.06\u3000/\u3000圣诞 12.14–01.03\u3000/\u3000新年 01.11–31</small></h2>\n<div class="compare"><div><b>W1\u3000开箱＋盖楼</b><p>门头套装随盖楼投放。先定开箱大奖和保底。卡蜜拉暂挂阶梯，不能同时当作开箱已有大奖。</p></div><div><b>W2\u3000探宝＋超级全垒打</b><p>两项均为新增。先定探宝奖励、免费次数与兑换币，再核行军返场价格。</p></div><div><b>W3\u3000老虎机＋猜酒杯＋黑市</b><p>黑市独立开设，商品池待定。优先定老虎机 BP 大奖、独立累充去留，确认猜酒杯 5 天的免费券来源。</p></div></div>\n<h2>优先补齐已排活动的信息</h2><div class="sheet gap"><table><thead><tr><th>核对项</th><th>黑五 · 提单记录</th><th>圣诞 · 排期记录</th><th>一月 · 当前草案</th><th>建议</th></tr></thead><tbody><tr><td>首周主奖与通行证</td><td>福箱＋福箱 BP</td><td>福箱积分榜＋BP，赛米拉系列</td><td>开箱＋每日礼包，未列主奖或 BP</td><td>开箱与福箱机制不同。先定大奖、保底和榜单，再决定是否配 BP。</td></tr><tr><td>第二周投放</td><td>深渊探宝（挖孔）＋通行证、深渊加冕</td><td>挖孔＋海妖、航迹等</td><td>P2 探宝，行军返场暂挂集市</td><td>区分主玩法大奖和集市兑换。不要沿用挖孔的铲子配置。</td></tr><tr><td>收官付费</td><td>老虎机＋BP＋独立累充</td><td>挚礼贯穿，另有首周累充</td><td>老虎机投放典藏系列，配 BP、转币礼包与贯穿藏宝图</td><td>先定 BP 大奖、藏宝图档位，明确是否另开老虎机累充，避免重复计入预算。</td></tr><tr><td>免费参与和集市</td><td>首周集市，第三周签到</td><td>首周集市、倒数日历、每日豪礼</td><td>签到 21 天，三周集市均暂排</td><td>逐项核对哪些活动带集市、免费道具来源、可兑换量及关闭回收时间。</td></tr><tr><td>周末收尾</td><td>老虎机随第三周结束</td><td>圣诞第三周猜酒杯原排七天</td><td>猜酒杯 1.29 结束，老虎机至 1.31</td><td>末两天保留老虎机收尾，核对猜酒杯停发、余券处理及领奖截止。</td></tr></tbody></table></div><h2>一月配套取舍 <small>已排、暂不做与待定项</small></h2><div class="sheet gap"><table><thead><tr><th>核对项</th><th>黑五 · 提单记录</th><th>圣诞 · 排期记录</th><th>一月 · 当前草案</th><th>建议</th></tr></thead><tbody><tr><td>预购＋鉴藏册</td><td>黑五预购、金秋黑金鉴藏册</td><td>圣诞预购、圣夜永冬鉴藏册</td><td>均已排入，暂定全程</td><td>核对鉴藏册收集来源、预购分日奖励及消耗去向。</td></tr><tr><td>双册配套皮肤礼包</td><td>有典藏阶梯，未按纪念册计</td><td>圣夜纪念册＋柳柳礼包</td><td>鉴藏册、纪念册各配一个皮肤礼包</td><td>各礼包随对应册子开关，款式待选。卡蜜拉阶梯另排第二周。</td></tr><tr><td>双倍券＋折扣券</td><td>双倍专区、两轮折扣</td><td>双倍券、圣诞和跨年折扣</td><td>折扣券替代抢购，双倍券不做</td><td>折扣券暂排首周末，适用商品与叠加规则待定。</td></tr><tr><td>酒馆＋许愿池</td><td>首期都列入提单</td><td>首周均列入计划</td><td>酒馆和许愿池同排首周</td><td>核对免费资源及参与条件。</td></tr><tr><td>航海之路＋巡航 BP</td><td>P1–P4 分期</td><td>普通 P1、P2，第三周排异族</td><td>普通两期＋异族一期</td><td>三周各一期。各期巡航 BP 与排行奖励另核。</td></tr></tbody></table></div><footer>单期差异\u3000黑五的团购及圣诞的网页返利不直接判为漏项。每日礼包黑五分三期，圣诞只开首周，一月先沿用首周安排。<br>核对依据\u3000黑五 W2 清单及首周回读、W3 正式提单 15643–15653；圣诞 12 月 11 日主批草稿、目录定稿和皮肤投放盘点。这里核对排期与提单，未核实线上实际开放情况。</footer></article>'
page+='<article id="review" hidden><h2>一月还缺什么\u3000<small>周年庆、万圣节、黑五 × 一月 v0.23\u3000｜\u3000按提单和排期核对，未改一月档期</small></h2>\n<div class="compare"><div><b>先核航海之路 2＋1</b><p>普通两期已有日期，巡航 BP 和随活动开的子活动尚未展开。异族一期单列排行、通行证和皮肤奖励。</p></div><div><b>再核第三周付费内容</b><p>万圣猜酒杯有独立 BP，黑五老虎机也有。两项这次同时上，建议保留老虎机 BP，猜酒杯先按副玩法配免费券和补给。</p></div><div><b>首周 · 许愿池与折扣券</b><p>许愿池与酒馆同期，折扣券暂排首周末。每日礼包 1 月 17 日结束，次日开启全垒打。</p></div></div><h2>三期共通活动与一月取舍</h2><div class="sheet gap"><table><thead><tr><th>核对项</th><th>周年庆</th><th>万圣节</th><th>黑五</th><th>一月现状与建议</th></tr></thead><tbody><tr><td>许愿池</td><td>W1、W3，105015</td><td>首段、末段，105016</td><td>首期，105017</td><td>已排 1.11–17，与酒馆同开。</td></tr><tr><td>拜访 / 门头礼包</td><td>庆典之约 105607</td><td>南瓜糖果屋 105608</td><td>黑五之约 105609</td><td>首周盖楼投放门头套装，不另开拜访礼包。第三周黑市独立安排。</td></tr><tr><td>限时抢购</td><td>101037，第二轮改至周六</td><td>101045、101046 两轮</td><td>首轮 101049</td><td>本期不做抢购，改投折扣券。</td></tr></tbody></table></div><h2>已排主活动，优先补齐配套说明</h2><div class="sheet gap"><table><thead><tr><th>核对项</th><th>周年庆</th><th>万圣节</th><th>黑五</th><th>一月现状与建议</th></tr></thead><tbody><tr><td>航海普通期</td><td>巡游 BP、巡游拼图</td><td>四期各配 BP、拼图、罗盘累充、集市及每日豪礼</td><td>P1–P4 巡航 BP 分开提，集市、拼图、罗盘累充随主活动</td><td>普通 P1/P2 逐期核对 BP、拼图、航海集市和罗盘消耗。主玩法集市不代表航海集市。</td></tr><tr><td>分期每日礼包</td><td>按周分配，W1–W4 有记录</td><td>三段分别配置</td><td>P1–P3 各一期</td><td>仅排首周，第二周由全垒打承接小额付费。</td></tr><tr><td>阶段累充</td><td>福箱、弹珠有阶段奖励</td><td>福箱、猜酒杯、弹珠分段累充</td><td>首周累充、深渊加冕、老虎机累充</td><td>新年藏宝图已覆盖三周。逐周说明是否另送玩法道具、消费是否同时计入两条进度。</td></tr><tr><td>玩法通行证</td><td>福箱 BP，挖孔另有 BP</td><td>福箱 BP、猜酒杯 BP 109302</td><td>福箱、挖孔、老虎机均有 BP</td><td>仅老虎机已写明。先定开箱和 P2 探宝是否带 BP，再决定猜酒杯三期是否保留独立 BP。</td></tr><tr><td>领奖与回收</td><td>不同周的活动独立结束</td><td>猜酒杯券活动结束时回收，礼包提前停</td><td>老虎机 BP 和累充独立提单</td><td>1.29 猜酒杯先结束，1.31 大盘结束。核对券、礼包、预购及签到最后两天是否仍发过期道具。</td></tr></tbody></table></div><footer>已覆盖\u3000酒馆、签到、藏宝图累充、阶梯、航海 2＋1、预购、鉴藏册、纪念册及两个配套皮肤礼包。双倍券不做，折扣券替代抢购。周年和万圣出现的弹珠、扭蛋不列为必补。<br>待定奖励\u3000开箱大奖与保底、探宝奖励与行军返场、藏宝图大奖候选、两册礼包选角、异族排行奖励。历史福箱不直接等同于一月开箱，黑五「深渊探宝」是挖孔。<br>依据\u3000周年庆 W2–W4 上线清单和第二轮回读、万圣 iGame 提单排期及 10 月 23 日补注、黑五提单总表与 W2 回读及 W3 提交记录。仅反映排期与提单，不代表所有内容均已实际上线。</footer></article>'
page+='<article id="follow" hidden><h2>一月优化跟进\u3000<small>12 月 14 日核对\u3000·\u30006 项新增玩法与优化 ＋ 典藏收集活动</small></h2>\n<div class="compare"><div><b>先核上线条件 · 藏宝图</b><p>已查本地十日充值签到 101461。可计入的礼包名单为空，照这份配置付费不会推进。正式分组与跳转仍未替换。</p></div>\n<div><b>补回已定内容 · 全垒打</b><p>一月版本取消免费棒和双榜。首购半价、每棒必得，累计购买送击球皮肤。排期已补上皮肤投放。</p></div>\n<div><b>两项优化 · 尚缺验收结论</b><p>老虎机看首次实际转动，猜酒杯看第二次主动提交。现有材料是优化提案，未据此判定开发完成。</p></div></div><h2>先解决会影响计费或奖励的问题</h2><div class="sheet gap"><table><thead><tr><th>内容</th><th>查到的进度</th><th>尚缺什么</th><th>建议核对</th><th>完成判断</th></tr></thead><tbody><tr><td>藏宝图 · 充值计数</td><td>十日签到已有代码和实机记录。旧验收气泡遮挡已修。</td><td>本地活动组 131、礼包跳转 101513 为替身。充值白名单为空。</td><td>若一月复用 101461，换正式组、可计入礼包和目标页，核对实际开放期。</td><td>有效购买计入，非名单商品不计。同日重复购买、跨日、重登、期末补发走通。确认服务端和客户端发布安排。</td></tr><tr><td>藏宝图 · 奖励</td><td>一月排 21 天。旧实现每天最多推进一次，目标 10 个达标日，门槛示例 $50。</td><td>旧任务书用皮肤占位；排期主城返场只是候选。</td><td>先确认是否采用此版本。若复用，21 天为开放期，10 天为达标目标，普通签到独立。</td><td>确认门槛、溢出、3/6/9 日节点与第 10 日大奖。复查完成牌配色、购买双浮字、切页背景及终验。</td></tr><tr><td>W2 超级全垒打</td><td>已有演示和玩法定稿。仅留个人最远纪录，自动随机蓄力。</td><td>正式价格、首购规则、倍率概率、累计门槛及击球皮肤资源。</td><td>演示不领奖、不计累计。旧手动松手试算和双榜方案不再适用。</td><td>核对每棒到账、首购只享一次、累计皮肤不重领。榜奖预算不自动回补。</td></tr><tr><td>W3 领取截止</td><td>猜酒杯 1.29 结束，另两项到 1.31。</td><td>活动礼包、预购、签到是否发放过期道具未列。</td><td>猜酒杯票券、放大镜和礼包按同一截止时间核对。</td><td>最后两天不再发无用券，结算与回收顺序明确。</td></tr></tbody></table></div><h2>逐项对照此前 Codex 的方向</h2><div class="sheet gap"><table><thead><tr><th>内容</th><th>查到的进度</th><th>尚缺什么</th><th>建议核对</th><th>完成判断</th></tr></thead><tbody><tr><td>W1 开箱与盖楼</td><td>首日开主玩法和预购。门头已随盖楼投放。</td><td>开箱大奖与保底、门头获取条件、盖楼末日规则。</td><td>检查老版一键开启汇总是否沿用，核对中高档目标。旧 $500 方案不直接套用。</td><td>明确最后一栋能否新开、余料如何处置，奖励入口可见。</td></tr><tr><td>航海 2＋1</td><td>前两期普通、第三期异族。</td><td>一月卡池、成就价位、集市入口和巡航 BP 未展开。</td><td>逐期核拼图、罗盘累充、兑换余量和排行外显。</td><td>检查累计奖励走完后还有无目标。历史纪念卡配方不直接照搬。</td></tr><tr><td>W2 探宝与外显</td><td>已定 P2 探宝，行军暂挂集市。</td><td>主奖与免费次数未定。原研究建议后两周以限定换装为长期目标。</td><td>把探宝、阶梯、双册、异族排行和黑市列成奖励清单，区分核心与返场。</td><td>确认各档拿什么、在哪拿。同款若有多个入口，核对价格与替代奖励。</td></tr><tr><td>W3 典藏收集</td><td>老虎机二期 TOP20 可拿齐全套。不同配色、姿势动作和镜头，按款收集。</td><td>角色、款数、定价与获取门槛待定。属性待参考 P2 新数值体系。</td><td>四款为示例。单款独立使用，集齐解锁私密皮肤，不做形态与单款升级。</td><td>核对榜奖结算后仍能计入收集并领取私密皮肤，重复款不重复计数。</td></tr><tr><td>W3 老虎机二期</td><td>已排。旧提案为入口提示，未见二期验收记录。</td><td>有余额且当天未转才显示当前倍率和可转次数。</td><td>首转后撤下，不新增红点。确认独立累充和 BP 去留。</td><td>看首转覆盖、跨日转动、购买覆盖与综合分。自动回收不计参与。</td></tr><tr><td>W3 猜酒杯三期</td><td>已排。旧提案为记忆辅助，未见三期验收记录。</td><td>首次未全对后显示上次选择、锁定位，已用颜色置灰。</td><td>允许关闭，不泄露答案，保留放大镜价值。</td><td>看二次提交、首关通过、耗券和放大镜使用，只比 5 天同窗。</td></tr><tr><td>W3 黑市</td><td>已定个人折扣货架与省省卡方向。</td><td>候选池、重复外显过滤、刷新锁定、会员权益、砍价底价未定。</td><td>明确开卡前可见价格、锁定跨日保价和到期规则。</td><td>无可售皮肤有替补，折扣不倒挂。此前示例价不作定价。</td></tr><tr><td>跨周验证</td><td>已有七日综合分，在排期依据页可查。</td><td>旧稿按双榜分组，双榜已取消。</td><td>正式开期前重定分组；同周两个优化分开记录曝光与实际行为。</td><td>新内容看全游戏人均收入和原活动分流，历史分数不当作增长预测。</td></tr></tbody></table></div><footer>移出本期\u3000钓鱼回访目标属于 1.4–10 档期，另行核对。挖孔入口续玩、双铲购买说明随挖孔搁置；弹珠二期留待下期。限时抢购、双倍券不做。折扣券暂排首周末。<br>依据\u300012.10《结论梳理》、12.11 十日充值签到任务书与落地报告、12.14《X3 一月活动优化单》、全垒打定稿及本地 checkin10-route-20261211 活动表。未核远端合并、正式服与其他窗口未归档的工作。</footer></article>'
page+='<article id="todoJan" hidden><h2>一月未决清单\u3000<small>12 月 14 日\u3000·\u3000按本地定稿及验收记录整理，未核其他窗口实时进度</small></h2><h2>优先处理 · 足以影响领奖和计费</h2><div class="sheet gap"><table><tbody><tr><td style="width:14%">待核配置</td><td style="width:23%">新年藏宝图</td><td style="color:#e3e8f5">确认是否复用十日签到 101461。该版本礼包白名单为空，分组与跳转仍是测试值。核对 21 天开放期、10 个达标日、门槛、溢出及终奖。</td></tr><tr><td style="width:14%">待设计</td><td style="width:23%">老虎机榜奖衔接</td><td style="color:#e3e8f5">TOP20 可集齐典藏全套已定。榜奖结算后须能计入进度、领私密皮肤。其他名次、计分、重复处理及付费拓展后定。</td></tr><tr><td style="width:14%">待核时间</td><td style="width:23%">期末领取和回收</td><td style="color:#e3e8f5">1.29 猜酒杯先结束，核对后两天签到、预购和礼包停发过期券。逐期核集市、道具回收、榜奖补领。</td></tr></tbody></table></div><h2>按周补齐内容</h2><div class="sheet gap"><table><tbody><tr><td style="width:14%">W1</td><td style="width:23%">开箱、盖楼</td><td style="color:#e3e8f5">开箱主奖、保底、BP 及中高档奖励。盖楼门头套装内容、获取条件、末日开楼和余料规则。</td></tr><tr><td style="width:14%">W2</td><td style="width:23%">探宝、全垒打</td><td style="color:#e3e8f5">探宝主奖、行军返场、免费次数与兑换价格。全垒打首购及常规价格、概率、累计购棒门槛与击球皮肤。</td></tr><tr><td style="width:14%">W2</td><td style="width:23%">卡蜜拉阶梯</td><td style="color:#e3e8f5">皮肤和周次已定。各档价格、内容与展示资源待核。</td></tr><tr><td style="width:14%">W3</td><td style="width:23%">典藏系列</td><td style="color:#e3e8f5">选角、款数、配色、动作、视角和集齐奖励资源。属性等 P2 新数值体系，四款仅为草图。</td></tr><tr><td style="width:14%">W3</td><td style="width:23%">老虎机二期、猜酒杯三期</td><td style="color:#e3e8f5">倍率和可转次数提示、上次猜测与锁定提示均为提案。核对实现和实机验收；确定各自 BP 与阶段累充。</td></tr><tr><td style="width:14%">W3</td><td style="width:23%">黑市</td><td style="color:#e3e8f5">商品池、已拥有过滤、锁定刷新、开卡权益、砍价底价和跨日规则。</td></tr></tbody></table></div><h2>贯穿与并行活动</h2><div class="sheet gap"><table><tbody><tr><td style="width:14%">航海 2＋1</td><td style="width:23%">普通两期、异族一期</td><td style="color:#e3e8f5">巡航 BP、拼图、罗盘累充、集市、兑换和回收逐期核。异族榜奖励另定，不沿用老虎机 TOP20。</td></tr><tr><td style="width:14%">双册</td><td style="width:23%">鉴藏册、纪念册</td><td style="color:#e3e8f5">卡池和收集奖励、两套配套皮肤选角与定价、正式开放窗口及同步关闭。</td></tr><tr><td style="width:14%">基础配套</td><td style="width:23%">预购、签到、酒馆、礼包</td><td style="color:#e3e8f5">分日奖励与道具去向、酒馆和许愿池奖励、各周集市、折扣券适用商品与叠加规则。</td></tr></tbody></table></div><footer>排期取舍\u3000许愿池已排，折扣券替代限时抢购。双倍券不做。每日礼包仅首周。挖孔已替换，弹珠留待下期。门头随盖楼，不再另开拜访礼包。</footer></article>'
page+='''</main><dialog><h3></h3><div></div><p></p><form method="dialog"><button>关闭</button></form></dialog><script>
const art='''+json.dumps({k:[names[k],imgs[k+'9']] for k in used},ensure_ascii=False)+''',d=document.querySelector('dialog');
function view(n){document.querySelectorAll('article').forEach((e,i)=>e.hidden=n===0?i>=3:n!==i);document.querySelectorAll('header button').forEach((e,i)=>e.classList.toggle('active',n===i))}
document.querySelectorAll('.g-bar').forEach(b=>b.onclick=()=>{d.querySelector('h3').textContent=b.title;d.querySelector('div').innerHTML=b.dataset.ids.split(' ').filter(Boolean).map(k=>'<figure><img src="'+art[k][1]+'">'+art[k][0]+' · '+k+'</figure>').join('');d.querySelector('p').textContent=b.dataset.note||b.textContent;d.showModal()});d.onclick=e=>{if(e.target===d)d.close()}
if(location.hash==='#metrics')view(3);if(location.hash==='#review')view(5);if(location.hash==='#follow')view(6);if(location.hash==='#todoJan')view(7);</script></html>'''
out=Path('一月与十二月投放对照_v0.23.html')
out.write_text(page,encoding='utf8')
s=ThreadingHTTPServer(('127.0.0.1',0),SimpleHTTPRequestHandler)
threading.Thread(target=s.serve_forever,daemon=True).start()
with sync_playwright() as p:
 b=p.chromium.launch(channel='msedge')
 t=b.new_page(viewport={'width':1540,'height':700},device_scale_factor=.72)
 t.goto(f'http://127.0.0.1:{s.server_port}/'+out.name)
 print(t.eval_on_selector_all('.g-bar','bs=>bs.filter(b=>b.scrollWidth>b.clientWidth).map(b=>b.innerText)'))
 print(t.locator('.g-ticks i').count(),t.locator('article').count(),[a[:90] for a in t.locator('body').inner_text().splitlines() if '钓鱼' in a],t.locator('#basis').is_visible())
 assert t.locator('.g-ticks i').count()==42 and '钓鱼' not in t.locator('body').inner_text()
 jan=t.locator('article').nth(1)
 assert jan.locator('.st-new').count()==7 and jan.locator('.st-new[data-kind="新增·优化"]').count()==2
 assert '01.11 – 01.17' in jan.locator('.g-row').filter(has_text='门头套装').inner_text()
 assert '01.25 – 01.31' in jan.locator('.g-row').filter(has_text='黑市').inner_text()
 assert '门头套装独立活动' not in page
 assert all(x in jan.inner_text() for x in ['新年酒馆','新年预购','新年鉴藏册','新年纪念册','鉴藏册皮肤礼包','纪念册皮肤礼包','普通 P1','普通 P2','异族大富翁'])
 assert not any(x in jan.inner_text() for x in ['双倍券','限时抢购'])
 for name,dates in [('鉴藏册','01.11 – 01.31'),('纪念册','01.18 – 01.31'),('阶梯礼包','01.18 – 01.24')]:
  rows=jan.locator('.g-row').filter(has_text=name).all_inner_texts()
  assert len(rows)==(1 if name=='阶梯礼包' else 2) and all(dates in r for r in rows),rows
 assert '01.25 – 01.31' in jan.locator('.g-row').filter(has_text='典藏系列 · 收集进度活动').inner_text()
 assert 'TOP20' in jan.inner_text() and t.locator('#todoJan tr').count()==12
 for label,dates in [('许愿池','01.11 – 01.17'),('每日礼包','01.11 – 01.17'),('折扣券','01.15 – 01.17'),('超级全垒打','01.18 – 01.24'),('普通 P1','01.11 – 01.17'),('普通 P2','01.18 – 01.24'),('异族大富翁','01.25 – 01.31')]:
  assert dates in jan.locator('.g-row:not(.head)').filter(has_text=label).inner_text(),label
 assert '挖孔' not in jan.inner_text() and '铲子' not in jan.inner_text() and '2.974' in jan.inner_text()
 assert '01.18 – 01.24' in jan.locator('.g-row').filter(has_text='P2 搬运 · 主玩法').inner_text()
 assert '58.5%' in t.locator('#basis').text_content() and '4.392' in t.locator('#basis').text_content()
 assert '节日累充' not in jan.inner_text() and '新年藏宝图累充' in jan.inner_text()
 assert all(abs(float(x[:-1])-100/3)<0.01 for x in jan.locator('.g-row').filter(has_text='集市').locator('button').evaluate_all('bs=>bs.map(b=>b.style.width)'))
 assert '01.11 – 01.17' in jan.locator('.g-row').filter(has_text='盖楼 · 摩天计划').inner_text()
 for i,name in [(7,'未决清单'),(6,'优化跟进'),(5,'三节查漏'),(4,'三期查漏'),(3,'排期依据'),(1,'一月'),(2,'十二月'),(0,'两期对照')]:
  t.locator('header button').nth(i).click()
  t.screenshot(path=name+'投放_v0.23.png',full_page=True)
 assert t.locator("#metrics tbody tr").count()==6
 t.evaluate("view(6)")
 assert t.locator("#follow tbody tr").count()==12
 t.evaluate("view(5)")
 assert t.locator('#review').is_visible() and t.locator('#review tbody tr').count()==8
 t.evaluate("view(0)")
 t.locator('.g-bar').first.click()
 t.wait_for_function('document.querySelector("figure img").naturalWidth>0',timeout=2500)
 b.close()
s.shutdown()