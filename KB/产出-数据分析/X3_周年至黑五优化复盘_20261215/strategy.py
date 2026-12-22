from pathlib import Path
import json
base=Path('周年至黑五优化看板.html').read_text(encoding='utf8')
raw=[list(map(str.strip,x.split('|'))) for x in Path('p2refresh.txt').read_text(encoding='utf-8-sig').splitlines() if '|' in x]
windows=raw[1:5]
modules=raw[6:]
assert len(modules)==27 and windows[-1][1]=='22'
s=base.split('<div class=head>')[0].replace('X3 周年至黑五 · 优化复盘','节日下一步｜P2 × X3 战略讨论')
s+="""
<style>
.head{background:linear-gradient(118deg,#132738 25%,#154951)}header{padding-block:36px}header p{max-width:890px}h1{font-size:clamp(28px,3.8vw,44px)}h2{margin-top:38px}.lead{font-size:17px}.grid article{display:flex;flex-direction:column}.grid .foot{margin-top:auto}article p{margin-bottom:14px}.scene{background:#163442;color:white;border-radius:15px;padding:24px;margin-top:14px}.scene p{color:#dfebee}.scene b{color:#90f5ce}.scene h3{font-size:22px}.scene .grid{margin-top:16px}.scene .grid div{border-top:1px solid #54747c;padding-top:12px}.scene small{color:#abd2d4}nav{gap:21px}.steps{display:flex;flex-wrap:wrap;gap:6px;margin-bottom:14px}.steps button{padding:8px 14px}.highlight{color:#9c4a24}td:first-child{text-align:left}#matrix{max-height:435px}#matrix th{position:sticky;top:0}#matrix td:first-child{background:white;position:sticky;left:0}#matrix th:first-child{left:0;z-index:2}#matrix td{min-width:78px}#matrix td:first-child{min-width:115px}.num{font-size:25px;font-weight:bold;color:#11816c}.intro{margin-bottom:18px}.dim{color:#657980}.thin{height:13px;display:flex;border-radius:4px;overflow:hidden;margin:6px 0 13px}.thin i{background:#0d927f}.thin span{background:#526f88}article h3{line-height:1.5}a:hover{text-decoration:underline}html{scroll-behavior:smooth}@media(max-width:600px){.scene{padding:16px}h2{font-size:21px}nav{font-size:14px}.lead{font-size:15px}}
</style>
<div class=head><header><small>策略讨论稿　 /　 P2 × X3　　 2026.12.15</small>
<h1>如果节日结束后，玩家还想回来？</h1>
<p class=lead>建议把下一轮节日做成一段能留下作品、关系和回忆的旅程。每周换玩法，玩家自己选的目标一直在，节后还有地方展示。</p></header></div>
<div class=rail><nav><a href=#bet>核心提案</a><a href=#p2>P2 四节</a><a href=#case>增长案例</a><a href=#ideas>六个方向</a><a href=#test>怎么试</a><a href=#data>数据底表</a></nav></div>
<main><section id=bet><h2>01　最值得投的一件事，让玩家有一个自己的节日目标</h2>
<p class=intro>三个问题决定内容怎么做。第一天，我为什么想开始？第二周，我为什么愿意再来？活动结束，我留下了什么？</p>
<div class=grid><article><em>开场　·　先看到想要的结果</em><h3>P2 黑五差距集中在首周</h3><div class=num>−$13.5 万</div><p>与万圣同为 22 天。后 15 天黑五反超约 $3 万。开场就让玩家预览最终成果，第一局完成一个可见变化。</p></article>
<article><em>中段　·　给回来的理由</em><h3>猜酒杯二期的买家回来得更多</h3><div class=num>43.5% → 56.2%</div><p>P2 10 月到 12 月的五日买家跨日率。新增图鉴、重复卡处理和循环关，值得逐个拆开试。</p></article>
<article><em>节后　·　留下一件作品</em><h3>X3 已经有更大的购买人群</h3><div class=num>46.0% → 57.3%</div><p>万圣到黑五的周节日买家率。下一步可以测这批人有多少愿意在下一节继续同一个收藏目标。</p></article></div>
<div class=scene><small>原创概念示例　 /　尚未立项</small><h3>一座由玩家亲手建成的节日港湾</h3>
<p>开场给玩家一座空码头，先看三种成品，再选灯塔、舞台或水族馆。选灯塔的人当场点亮第一盏灯。朋友选择舞台，两人可以互访，也能各自完成。</p>
<div class=grid><div><b>第一周 · 发现</b><p>探宝找回灯芯。免费路线能建完整灯塔，完成当天就能用作个人主页背景。</p></div><div><b>第二周 · 合作</b><p>公会成员把各自的灯塔放进共同海图，接成一条航线。小公会按活跃人数定目标，单人也能走完。</p></div><div><b>第三周 · 展演</b><p>灯塔在公会庆典中亮起。玩家选灯光和纪念合影，节后保留作品。下个节日可换造型，后来者从新主题直接开始。</p></div></div>
<p><b>先只做一个场景。</b> 复用主城、纪念卡和现成小游戏，用三张逐步完成的画面验证吸引力。外观变体和演出可选购，基础完工免费。首轮不加常驻货币，不给跨节属性。</p></div></section>
<section id=p2><h2>02　P2 单独看，四个节日各自赢在哪里</h2>
<div class=two><article><h3>首周与后续收入　·　万美元</h3><small><b>■ 开场 7 天</b>　■ 余下天数　　周年更长，比较效率看日均</small>"""
names=['周年','音乐','万圣','黑五']
for name,r in zip(names,windows):
 total,first=[float(r[j][1:-1]) for j in (2,6)]
 s+=f'<div class=flex>{name} · {r[1]} 天　<small>{first:.1f} + {total-first:.1f}</small><b>{total:.1f}</b></div><div class=thin><i style="width:{first/1.2}%"></i><span style="width:{(total-first)/1.2}%"></span></div>'
s+='</article><article><h3>买家规模与消费深度</h3><div class=scroll><table><tr><th>节日</th><th>日均收入</th><th>买家</th><th>客单¹</th></tr>'
for name,r in zip(names,windows):
 s+=f'<tr><td>{name}</td><td>{r[3]}</td><td>{int(r[4]):,}</td><td>{r[5]}</td></tr>'
s+="""</table></div><small>¹ 整窗节日收入 ÷ 节日去重买家。周年 36 天，累计消费受窗口长度影响。</small></article></div>
<div class=band><b>万圣适合研究开场，黑五适合研究后程。</b> 万圣与黑五全游戏付费人数从 6,758 降到 5,923，节日买家从 3,859 降到 3,183。买家人均从 $219 升至 $232。按全游戏付费人数折算，节日日均 ARPC 约 $5.68 和 $5.68。总收入下降与付费盘缩小同时发生，单凭流水无法断言版本退步。</div>
<p class=note>整期按 P2 首尾日统计，8/12–9/16、9/22–10/13、10/21–11/11、11/19–12/10。日均 ARPC 按已四舍五入的节日收入估算。与 X3 的周指标分开阅读。</p></section>
<section id=case><h2>03　P2 有四种值得学的做法</h2><div class=steps id=pick></div><article id=panel></article>
<p class=note>切换查看详细案例。下面的方向是基于案例提出的假设，未做因果认定。</p></section>
<section id=ideas><h2>04　六个可以独立试的方向</h2><p class=intro>如果只能做一项，先试“共同作品”。如果有第二组资源，试“玩家出题”。两项分别验证持续目标和内容供给，避免同时改奖励、价格与玩法。</p><div class=grid>"""

for tag,title,desc,check in [
('优先试　·　跨周目标','共同作品，让每周进度看得见','把三周分散的任务奖励变成一件作品的三个完成阶段。玩家缺席一周可以用当周玩法补进度。','同奖励对照，比较第一周玩家第二周的实玩率、末周回流和节后主动展示。'),
('大胆试　·　玩家创作','玩家出题，朋友来破局','猜酒杯通关者用官方模板排一道题，系统先验有解。好友挑战后留下解法回放，双方都能看见。','先做固定题库的好友挑战。比较好友题与系统题的自愿再玩率，排除任务和奖励驱动。'),
('内容供给　·　集体选择','把下一周交给玩家决定','本周全服投票选出下一站。两个分支共用关卡逻辑，只改变故事、场景和首领奖励外观，落选路线放进支线。','看结果揭晓后的回访，单独观察落选玩家。若只提高投票点击，停止扩充分支。'),
('社交　·　异步协作','让轻度玩家也能当主角','参考 P2 周年宴会和 X3 远航赛。探索者带回材料，设计者决定摆放，收藏者策展。每个人至少有一次可见贡献。','按公会随机，小公会独立观察。看不同贡献人数、次周回访及贡献是否被少数人垄断。'),
('外显　·　使用场景','出售一次能被朋友看到的演出','把主城、行军和纪念卡串成一段出航仪式。玩家选已有外观和动作，好友可回看，免费版也可完整演出。','先给已有外显增加一次展示位。看七天重复使用、他人主动查看和旧皮肤再装备，再决定是否制作新套装。'),
('长期　·　跨节收藏','节日闭幕后开放个人博物馆','保留每期的一张合影、一件作品和一个高光记录。下期可邀请上期搭档共同布展，允许新玩家直接从当期开始。','隔一期再测老玩家自发回访和新玩家首日完成率。若新玩家理解成本上升，取消跨期前置。')]:
 s+=f'<article><div><em>{tag}</em></div><h3>{title}</h3><p>{desc}</p><div class=foot><b>先验证</b>　{check}</div></article>'
s+="""
</div></section>
<section id=test><h2>05　从一张进度图开始，分三次决定是否加码</h2>
<article><h3>第一轮　同一份奖励，换一种目标表达</h3>
<p>选一个覆盖两周的档期，先用现有素材拼出三个完成态。对照组看到原奖励列表，实验组看到自己逐步点亮的灯塔。两组的玩法、奖励、价格、入口位置和提醒频次完全一致。不给额外回流奖励。</p>
<p><b>怎么判</b>　首周第一次实际操作时按服和历史付费分层随机，展示前固定名单。主指标为第二周至少实际操作一次的人数占名单比例，未回访记零。先按现有样本估算可识别的提升幅度，预先约定值得制作的最小改善。</p>
<p><b>何时停止</b>　只提升进度页点击、没有提升第二周实玩，就停止追加美术。若样本不足，跨期复验。检查人均在线负担、非节日消费、全游戏人均收入和新玩家完成率。</p></article>
<div class=two style="margin-top:14px"><article><h3>第二轮　再测别人能看见有没有价值</h3><p>在个人作品有效后，按互不影响的公会组测试共同海图。对比同样的个人作品与额外开放共建的版本，检查轻度玩家留下来的人数和小公会差距。</p></article><article><h3>第三轮　再测跨节和付费</h3><p>先测节后保留作品能否带来下一节回访。确认后单独测付费演出。若只替代原有皮肤消费，保留展示能力，暂缓新增商品。</p></article></div>
<div class=band><b>本轮要讨论的取舍</b>　是否愿意把一次新副玩法的制作预算，改投一个能跨两周的作品原型？建议先做两周验证，再决定是否建设长期系统。以上均为提案，不改已定一月排期。</div></section>
<section id=data><h2>06　P2 模块底表</h2><article><div class=flex><h3>全期收入　·　万美元</h3><select id=sort aria-label=模块排序><option value=1>按四节合计</option><option value=2>按周年</option><option value=3>按音乐节</option><option value=4>按万圣</option><option value=5>按黑五</option></select></div><div id=matrix class=scroll></div><small>颜色按同一金额刻度。横线为该分类无记录，0.0 可能含舍入小额。其余为汇总项，固定置底。收入受活动时长、服段与礼包归类影响。</small></article>
<details class=sources><summary>数据来源与限制</summary><p>P2 通过 v1041 成功订单按混合-节日活动分类汇总，含 BP 和节日挖矿。查询截止 12/14，按节日流水自动识别窗口，黑五最后一天为 12/10。单玩法另用五日或七日窗，分母为各窗全游戏去重付费人数。跨日买家指至少两个游戏日购买过。X3 按各节首批服前三个完整周比较。未把两个项目的绝对收入横向排名。</p>"""
root=Path.cwd().parent
for f in [Path.cwd()/'p2refresh.txt',Path.cwd()/'周年至黑五优化看板.html']+[next(root.glob(p)) for p in ['P2_*1214/Puzzle*.md','P2_*1214/一月新*.md','P2_*1214/*综合*.md','P2_节日收入*/*.md','P2_节日宴会*/README*.md','X3_公会远航赛_二*/*FINAL.html']]:
 s+=f'<a href="{f.as_uri()}">↗ {f.stem}</a>'
s+='</details></section></main><script>const rows='+json.dumps(modules,ensure_ascii=False)
s+="""
const cases=[
['猜酒杯 · 扩大购买面','同为五日，低客单也可以带来更高的人均收入','P2 10 月 → 12 月，买家率 19.0% → 48.5%，买家人均 $121 → $69.79，日均 ARPC $4.600 → $6.775。人均操作 2.93 → 3.29 天。黑五全期猜酒杯 $20.3 万，占节日收入约 27%。','二期增加图鉴解封、重复卡换碎片、循环关与星级。先单测重复卡能否推进下一个明确目标。X3 万圣同玩法五日付费群参与率已有 94.6%，买家跨日率仅 26.0%，优先观察玩过之后为何回来。'],
['探宝 · 增加购买深度','首周和整期给出了不同的结论','音乐节到万圣的首七天，买家率 34.0% → 48.8%，人均操作 4.53 → 4.50 天。拉到完整 22 天，买家 3,802 → 2,630，人均 $27 → $77，收入约 $10.2 万 → $20.2 万。','先拆开场目标吸引力和后续阶段价值。记录每一阶段首次到达、首购、二购与停止位置。整期收入变化不能单归因于某一关。'],
['全垒打 · 跨日购买','小体量副活动也有独立价值','黑五首七天，全垒打 840 名买家中 413 人跨日购买，占 49.2%。农庄 43.6%，盖楼 29.3%。同期按各自首七天计算，日均 ARPC 分别为 $0.962、$1.444、$0.890。','想要更多人隔天回来买，优先研究全垒打。想看当周收入效率，研究农庄。X3 已改为累计棒数奖励，单独验证跨日率，不能照搬 P2 预期。'],
['周年宴会 · 共同参与','一次贡献容易，长期身份需要另做验证','P2 周年宴会八天，9,833 人开过食材袋，8,156 人捐过菜，2,971 人升过厨师等级。X3 远航赛二期点参加后接任务从 66.5% 升至 86.2%，通行证买家仅从 41 到 43。','让玩家在一次操作后就看到共同成果。分别评估贡献、再参与和付费。宴会三项是行为人数，未验证严格先后关系；远航赛首期有故障且时长不同。']]
function pick(i){document.getElementById('pick').innerHTML=cases.map((c,j)=>'<button class="'+(i==j?'on':'')+'" onclick="pick('+j+')">'+c[0]+'</button>').join('');let c=cases[i];document.getElementById('panel').innerHTML='<h3>'+c[1]+'</h3><p>'+c[2]+'</p><div class=foot><b>可以怎么用</b>　'+c[3]+'</div>'}
function draw(){let k=+document.getElementById('sort').value,box=document.getElementById('matrix');box.innerHTML='<table><thead><tr><th>模块</th><th>合计</th><th>周年</th><th>音乐</th><th>万圣</th><th>黑五</th></tr></thead><tbody>'+rows.slice(0,-1).sort((a,b)=>(+b[k]||0)-(+a[k]||0)).concat([rows.at(-1)]).map(r=>'<tr>'+r.map((v,j)=>'<td style="background-color:'+(j>1?'rgba(22,161,132,'+Math.min(.38,(+v||0)/62)+')':'white')+'">'+v+'</td>').join('')+'</tr>').join('')+'</tbody></table>';box.scrollTop=0}
document.getElementById('sort').onchange=draw;pick(0);draw()
</script></html>"""
Path('P2与X3节日策略看板.html').write_text(s,encoding='utf8')

