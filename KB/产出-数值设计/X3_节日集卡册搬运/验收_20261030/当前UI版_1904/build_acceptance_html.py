"""Single-file album review using the established x3-feature-test report builder."""
from pathlib import Path
import importlib.util,json,html,base64,hashlib,datetime,subprocess
R=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('qa_report',r'C:\Users\linkang\.agents\skills\x3-feature-test\scripts\make_html_report.py')
qa=importlib.util.module_from_spec(spec);spec.loader.exec_module(qa)
d=json.loads((R/'配置审计_冻结版本.json').read_text(encoding='utf8'))
m=json.loads((R/'玩家路径_条件模拟.json').read_text(encoding='utf8'))
E=Path('E:/X3AlbumVerification_20261030');h=html.escape
handoff_path=R/'当前UI交接规范化.json'
if not handoff_path.exists():handoff_path=R/'运行版本_只读快照.json'
handoff=json.loads(handoff_path.read_text(encoding='utf8')) if handoff_path.exists() else {}
currency_chain=json.loads((R/'玩家上游货币链_配置取证.json').read_text(encoding='utf8')) if (R/'玩家上游货币链_配置取证.json').exists() else {}
def table(headers,rows):
    return '<div class="scroll"><table><thead><tr>'+''.join('<th>'+h(str(c))+'</th>' for c in headers)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+str(c)+'</td>' for c in row)+'</tr>' for row in rows)+'</tbody></table></div>'
def pill(text,kind='yes'):return f'<span class="pill {kind}">{h(text)}</span>'
def section(title,body,id):return {'h2':title,'html':f'<div id="{id}" class="anchor"></div>'+body}
CSS='''<style>
:root{--paper:#f7f3e9;--card:#fffdf6;--ink:#26251e;--ink-soft:#565447;--muted:#807b68;--line:#ddd4be;--amber:#997523;--wine:#554724}
.wrap{max-width:1180px;padding-top:38px}body{font-family:"Microsoft YaHei","Segoe UI",sans-serif}h1,h2,.metric strong{font-family:"SimSun","Songti SC",serif}h1{font-size:44px;max-width:850px}h2{font-size:27px;margin-top:0}section{margin-top:58px}.sub{max-width:900px;line-height:1.9}.ticket{color:#d6b565;background:#25271f;border:0;padding:7px 12px;letter-spacing:.12em}.banner{border-radius:0!important}.banner b{font-size:19px}.banner p{line-height:1.8}nav{position:sticky;top:0;z-index:5;background:rgba(247,243,233,.97);border-block:1px solid var(--line);display:flex;gap:24px;padding:13px 4px;overflow-x:auto}nav a{white-space:nowrap;color:#554724;text-decoration:none;font-size:13px;font-weight:bold}.anchor{scroll-margin-top:75px}.metrics{display:grid;grid-template-columns:repeat(4,1fr);background:#26291f;color:#ead8ab;margin:28px 0}.metric{padding:25px;border-right:1px solid #53543c}.metric strong{display:block;font-size:36px;line-height:1.25}.metric span{font-size:12px;color:#d0c8af}.route{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;counter-reset:route}.route article{padding:23px;background:#fffdf6;border:1px solid var(--line);min-height:158px;position:relative}.route article:before{counter-increment:route;content:"0" counter(route);display:block;font-size:12px;color:#a78231;letter-spacing:.15em;margin-bottom:9px}.route b{font-size:18px;display:block;margin-bottom:8px}.route p{margin:0;color:#696554;font-size:13px}.loop{background:#eae4d2;border-left:4px solid #a6812e;padding:17px 22px;margin-top:12px}.note{background:#eee8d9;border:1px solid #e0d8c3;border-radius:0;padding:16px 20px;color:#5b5541;font-size:13px}.warning{background:#fbecd7;border-left:4px solid #bd8230;padding:18px 20px}.small{font-size:12px;color:#797460}td{font-size:13px}th{font-size:12px;white-space:nowrap}td:first-child{font-weight:bold}.stars{display:flex;height:28px;margin:22px 0 8px;overflow:hidden}.stars span{display:grid;place-items:center;color:white;font-size:12px}.legend{display:flex;gap:20px;flex-wrap:wrap;font-size:13px}.figuregrid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:18px}.figuregrid figure{margin:0;background:#fffdf6;border:1px solid var(--line)}.figuregrid img{width:100%;height:auto;display:block;cursor:zoom-in}.figuregrid figcaption{padding:14px;font-size:13px;line-height:1.7}.figuregrid b{display:block}.num{font-variant-numeric:tabular-nums}.calc{background:#26291f;color:#f5e8c9;padding:26px}.calc-row{display:flex;gap:28px;align-items:center;flex-wrap:wrap}.calc input[type=range]{width:260px;accent-color:#cfaa53}.calc label{font-size:13px}.calc-results{display:grid;grid-template-columns:repeat(3,1fr);gap:20px;margin-top:24px}.calc-results strong{font-size:29px;display:block;color:#f7d98f}.calc-results small{color:#d0c5a6}.video-shell{background:#171b16;padding:18px;color:#e8d8b2}.video-shell video{width:100%;max-height:740px;background:#090c08}.video-shell p{font-size:13px}.two{display:grid;grid-template-columns:1fr 1fr;gap:18px}.zoom{border:0;background:rgba(10,15,10,.95);padding:16px;max-width:96vw;max-height:96vh}.zoom::backdrop{background:#000b}.zoom img{max-width:88vw;max-height:88vh;object-fit:contain}.zoom button{position:absolute;right:12px;top:12px;padding:8px 15px;border:0;background:#ead9ae}.details{border:1px solid var(--line);padding:18px;margin-top:18px}summary{cursor:pointer;font-weight:bold;color:#5e512b}code{overflow-wrap:anywhere}.checks{display:flex;gap:12px;flex-wrap:wrap;margin-bottom:15px}.checks span{font-size:12px;padding:4px 9px;background:#e7ebdf;color:#4b6541}.checks .pending{background:#f3e5cd;color:#936324}
@media(max-width:760px){h1{font-size:32px}.wrap{padding:25px 16px 70px}.metrics{grid-template-columns:1fr 1fr}.metric{padding:17px}.metric strong{font-size:29px}.route,.figuregrid{grid-template-columns:1fr 1fr}.two{grid-template-columns:1fr}.calc-results{grid-template-columns:1fr}.figuregrid figcaption{font-size:11px}nav{gap:18px}}
@media(max-width:440px){.route{grid-template-columns:1fr}.figuregrid{gap:10px}.figuregrid figcaption{padding:9px}h2{font-size:23px}}
@media print{nav,.calc,.zoom{display:none}body{background:white}.wrap{max-width:none}.figuregrid{grid-template-columns:repeat(3,1fr)}section{break-inside:avoid}.video-shell:after{content:"视频请打开HTML播放"}}
</style>'''
nav='<nav aria-label="评审目录">'+''.join(f'<a href="#{i}">{t}</a>' for i,t in [('decision','验收结论'),('path','玩家路径'),('numbers','数值总账'),('sources','获取与消耗'),('screens','界面实显'),('recording','连续录屏'),('simulation','路径试算'),('evidence','证据与边界')])+'</nav>'
metrics='<div class="metrics">'+''.join(f'<div class="metric"><strong>{a}</strong><span>{b}</span></div>' for a,b in [('54 件','6章 × 每章9件'),('4 品质','蓝 / 紫 / 橙 / 红鉴赏宝箱'),('$19.99','黑金鉴赏证，非集齐费用'),('21 天','评审模型窗口，非开服回执')])+'</div>'
sections=[]
sections.append(section('01 / 今日验收结论',nav+metrics+'''<div class="checks"><span>远端配置已核</span><span>54件引用已核</span><span>兑换与付费档已核</span><span class="pending">章奖两项差异待处理</span><span class="pending">到账与重登单独验</span></div><p>收集目标已形成三层：<b>单件首得领礼盒 → 集齐章节领补缺奖励 → 全册拿永久外显</b>。普通线与黑金线按同一件藏品推进，重复藏品走鉴赏星回收，继续补缺。</p><div class="warning"><b>今天可用于功能评审；不等于线上放行。</b><br>界面切换、编译、配置引用、真实支付、实际到账与重登是不同证据层。没有同场景证据的环节在本页明确列为待验。</div>''','decision'))
route=[('进入节日鉴藏册','节日活动入口 → 六章进度与全收集大奖；看见王座和铭牌，知道收集的终点。'),('获取鉴赏宝箱','参与活动赚币兑换蓝/紫；花钻买紫/橙；每日现金礼包补充。持黑金权益可买红箱与折扣箱。'),('开启宝箱拿藏品','蓝只出3星，紫保4星，橙保5星，红保6星。高品质保星级，仍可能抽到重复。'),('新藏品领首得奖励','到鉴赏家手册领取普通礼盒；购买鉴赏证后，同件藏品再领黑金奖励。'),('补齐章节再补缺','前四章各给1个自选箱。留给后期缺口，避免还没形成缺口就把自选用掉。'),('全册集齐拿外显','54件全齐 →「黑金鉴藏家」永久头衔 +「黑金古王座」家具；预览用于提前表达目标。')]
sections.append(section('02 / 玩家从哪里来，为什么继续', '<div class="route">'+''.join(f'<article><b>{a}</b><p>{b}</p></article>' for a,b in route)+'</div><div class="loop"><b>重复卡的回路：</b>重复藏品 → 金秋鉴赏星 → 紫 / 橙 / 红鉴赏宝箱，或自选箱 → 补缺 → 推进章节与全册。<br><span class="small">鉴赏宝箱产藏品；藏品礼盒产SLG/养成资源，两者不是同一种箱子。</span></div>','path'))
bars='<div class="stars">'+''.join(f'<span style="flex:{n};background:{col}">{star}★ ×{n}</span>' for star,n,col in [(3,32,'#548aab'),(4,13,'#8870ad'),(5,6,'#bc8834'),(6,3,'#ad5d48')])+'</div>'
chestrows=[('蓝','1张：必3★','1','不保新卡'),('紫','1张随机3/4★（80%/20%）＋1张必4★','2','不保新卡'),('橙','2张随机3/4/5★（70%/22%/8%）＋1张必5★','3','不保新卡'),('红','2张随机3/4/5/6★（60%/25%/10%/5%）＋1张必6★','3','不保新卡')]
chapter_rows=[]
chapter_reward_text=['自选箱×1','自选箱×1','自选箱×1＋美酒×1','自选箱×1；紫箱×3缺配','美酒×1','信物×1；对需求少1']
for j,g in enumerate(d['groups']):
    cs=[c for c in d['cards'] if c['Category']==g['Id']]
    counts=[sum(c['Star']==str(star) for c in cs) for star in (3,4,5,6)]
    assert sum(counts)==9
    chapter_rows.append((h(g['LcName']),*counts,chapter_reward_text[j]))
chapter_table=table(['章节','3★','4★','5★','6★','当前章奖'],chapter_rows)
rewardrows=[('普通首得·54件全拿','蓝礼盒32＋紫礼盒13＋橙礼盒9；1小时通用加速×2','每种新藏品首次获取后领取'),('黑金首得·额外轨','紫礼盒32＋橙礼盒31；美酒×3、红鉴赏宝箱×1、传奇信物×1、1小时加速×2','需鉴赏证，按对应已收集藏品领'),('第1 / 2 / 3 / 4章','各自选箱×1；第3章额外美酒×1','全章9件不同藏品集齐'),('第5 / 6章','美酒×1 / 万能传奇信物×1','各章9件集齐'),('全册大奖','「黑金鉴藏家」永久头衔×1＋「黑金古王座」家具×1','54件不同藏品集齐')]
sections.append(section('03 / 数值总账：产卡与领奖分开看',bars+table(['宝箱品质','单箱产出','总张数','重复规则'],chestrows)+'<p class="small">概率是随机槽的星级分布，不是指定藏品概率；同星级共有32 / 13 / 6 / 3件可抽。</p>'+chapter_table+'<p class="small">前四章全部为3/4星，可由蓝紫箱推进；后两章有5/6星，需高星箱或自选补缺。章奖表按当前实际配置，差异保留待处理。</p>'+table(['奖励层','全拿时的内容','条件'],rewardrows)+'<div class="warning"><b>现配与10-28需求有两项差异：</b>第4章现配缺紫鉴赏箱×3；第6章信物现配1、需求2。本报告如实披露，未擅自改投放，业务验收待owner处理。</div><p class="note">普通首得共54个藏品礼盒，黑金额外63个。礼盒内随机资源不能按全部奖池逐项相加；本报告不凭空给礼盒估美元价，不虚报ROI。</p>','numbers'))
source_rows=[('黑五珍宝集市','蓝30＋紫10','350勋章买满','蓝5 / 紫20勋章；为活动币兑换容量'),('巡游集市·4期','每期蓝8＋紫3；全期蓝32＋紫12','合计1,040航海代币','每期蓝80＋紫180代币；需4期均参与'),('两路合计','蓝62＋紫22','350勋章＋1,040航海代币','不是免费实得；币产出与玩家达成仍需核'),('每日蓝2紫1','<b>未计入已配总量</b>','旧模型假设','当前已合配置未追到发放入口，等owner核实')]
shoprows=[('普通钻石货架','蓝80 / 紫400 / 橙2000','蓝2、紫2、橙1 / 日','买满2,960钻 / 日'),('鉴赏家优价货架','蓝40 / 紫200 / 橙1000','蓝2、紫2、橙1 / 日','买满1,480钻 / 日，需权益'),('鉴赏家红箱','5,000钻 / 箱','整期3个','不按每日刷新'),('鉴赏星货架','紫30 / 橙120 / 红200 / 自选300星','紫3、橙1、自选1 / 日；红整期2','重复3/4/5/6★分别给1/5/20/50星')]
cashrows=[('$0.99','蓝6＋紫1','每日单档1次'),('$2.99','蓝10＋紫4＋橙1','每日单档1次'),('$4.99','蓝15＋紫7＋橙2','每日单档1次'),('一键全购 $4.99','蓝31＋紫12＋橙3','组合三档内容，非额外第四包'),('黑金一键全购 $2.99','同样蓝31＋紫12＋橙3','鉴赏证权益；约6折'),('黑金鉴赏证 $19.99','黑金首得轨＋全购折扣＋专享兑换','不等于付费即得全部藏品')]
calc='''<div class="calc"><div class="calc-row"><b>投入计算器</b><label>购买天数 <input id="days" type="range" min="1" max="21" value="7"> <output id="daysout">7</output> 天</label><label><input id="priv" type="checkbox" checked> 持黑金鉴赏证</label></div><div class="calc-results"><div><small>每日全购现金＋证价</small><strong id="cashcost"></strong></div><div><small>所选钻石货架买满</small><strong id="gemcost"></strong></div><div><small>现金全购取得鉴赏箱</small><strong id="boxcost"></strong></div></div><p class="small" style="color:#d4c7a8;margin:16px 0 0">按每天都买满计算，不代表集齐成本。现金与钻石是两条可选投入；不自动合并，也未加红箱。持证计算包括一次证价$19.99。</p></div>'''
sections.append(section('04 / 获取与消耗：每个口子算清楚','<div class="two"><div class="note"><b>福箱支线</b><br>获得黑五钥匙 → 开福箱，每把钥匙产1勋章 → 黑五珍宝集市 → 蓝/紫鉴赏箱。换满这一支需要350勋章，相当于350次福箱的产币量；免费能否拿足钥匙另核。</div><div class="note"><b>航海支线</b><br>获得罗盘 → 航海移动 → 宝藏/神秘岛等事件产航海代币 → 巡游集市 → 蓝/紫鉴赏箱。落岛有随机性，1,040代币不能换算成固定免费罗盘数。</div></div>'+table(['渠道','投放 / 可兑换量','成本','口径'],source_rows)+'<h3>钻石与重复回收</h3>'+table(['货架','单价','限量','说明'],shoprows)+'<p class="note">两套钻石货架使用不同商品ID，普通货架没有排除权益玩家的配置条件。<b>1,480钻只是优价货架的日购满成本，不是鉴赏家所有商店的消费上限。</b>同日双买与限购刷新仍需真实扣币验证。</p><h3>现金投入</h3><p class="small">PackPrice.Dollar的单位是美分：99 / 299 / 499 / 1999分别为$0.99 / $2.99 / $4.99 / $19.99。测试服截图中的购买币数不代表真实支付回调已验。</p>'+table(['商品','内容','规则'],cashrows)+calc,'sources'))
labels={'album':('鉴藏册主页','六章进度、全收集大奖与六入口。'), 'handbook':('鉴赏家手册','普通 / 黑金切换，藏品与首得奖励对应。'),'daily':('每日礼包','三档内容、鉴赏家全购6折；当前中文实显。'),'openpack':('开启卡包','箱子库存与开启入口。'),'recycle':('藏品回收','重复藏品与鉴赏星回路。'),'shop_entry':('卡包商店入口','商店货架与返回路径。')}
labels['ordinary_recycle']=('普通回收兼容','从普通入口进入时，自动隐藏节日底栏。')
if handoff.get('unowned_state',{}).get('hasCert') is False:
    labels['daily']=('每日礼包·未购证','真实服务端未持有鉴赏证；黑金权益全购锁定。新整句文案多语言key待导入。')
    labels['handbook']=('鉴赏家手册·未购证','已有藏品进度保留；黑金奖励仍需解锁。')
shots=[]
navfile=Path(handoff.get('navigation_results',str(E/'navigation_check/navigation_results.json')))
if handoff.get('screenshots') or navfile.exists():
    rows=handoff.get('screenshots') or json.loads(navfile.read_text(encoding='utf8'))
    for row in rows:
        p=Path(row.get('screenshot',row.get('path','__missing__')))
        if not p.exists():continue
        title,caption=labels.get(row['view'],(row['view'],''))
        shots.append(f'<figure><img class="evidence-image" loading="lazy" src="{qa.data_uri(str(p))}" alt="{title}"><figcaption><b>{title}</b>{caption}<br><span class="small">{datetime.datetime.fromtimestamp(p.stat().st_mtime):%m-%d %H:%M:%S} · 点击看原图</span></figcaption></figure>')
sections.append(section('05 / 界面实显：保留游戏原画面','<p>以下为本轮Unity运行截图。截图用于确认布局、文本、资源与选中态；交易与领奖以连续操作和到账证据为准。</p><div class="figuregrid">'+''.join(shots)+'</div>','screens'))
video=Path(handoff.get('review_video','__not_ready__'))
if video.is_file() and video.suffix.lower()=='.mp4':
    vr=base64.b64encode(video.read_bytes()).decode('ascii')
    body=f'<div class="video-shell"><video id="review-video" controls preload="metadata" playsinline src="data:video/mp4;base64,{vr}"></video><p>左侧连续游戏画面，右侧步骤与结果；视频已内嵌，转发HTML即可播放。</p></div>'
    recorded_at=(handoff.get('screenshots') or [{}])[0].get('captured_at','2026-10-30 16:36')
    body+='<p class="small">本片被测时间：'+h(recorded_at[:19].replace('T',' '))+'。后续改动需另补证据，本片结论仅覆盖记录中的版本与操作。</p>'
    marks=handoff.get('timeline',[])
    stepspath=Path(handoff.get('steps','__missing__'))
    if not marks and stepspath.is_file():
        step_data=json.loads(stepspath.read_text(encoding='utf8'))
        steps=step_data.get('steps',[]) if isinstance(step_data,dict) else step_data
        marks=[{'seconds':x.get('t',0),'time':f"{int(x.get('t',0))//60:02}:{int(x.get('t',0))%60:02}",'action':x.get('state',''),'result':x.get('note','')+' '+({'ok':'通过','bug':'BUG','warn':'待优化'}.get(x.get('verdict',''),'待验'))} for x in steps]
    if handoff.get('capture_recovery'):
        body+='<p class="note">视频展示连续界面操作；末尾重新回首页未纳入本片。测试角色没有购买通行证，片中未进行真实充值。</p>'
    if handoff.get('known_pending'):
        body+='<p class="warning">新增折扣说明key已导本地16语，中央Sheet尚未同步；完整多语排版、实际付款、兑换与重登另验。</p>'
    if marks:
        plain_notes={'手册未购证状态':'测试角色未购买通行证；已有收藏进度保留。','真实开启一个宝箱':'画面中橙箱库存5→4，开启动画使用节日宝箱。'}
        for mark in marks:
            if mark.get('action') in plain_notes:mark['result']=plain_notes[mark['action']]
        rows=[]
        for x in marks:
            time_label=h(str(x.get('time','')))
            if 'seconds' in x:time_label=f'<button type="button" data-seek="{float(x["seconds"])}">{time_label}</button>'
            rows.append((time_label,h(str(x.get('action',''))),h(str(x.get('result','')))))
        body+=table(['时间（点击跳转）','内容','证据范围'],rows)
else:
    body='<div class="warning"><b>当前版本连续录屏正在补齐。</b><br>本页不使用旧6秒页面片替代。录屏交付后将视频、步骤时间点和运行版本一起嵌入同一个HTML。</div>'
sections.append(section('06 / 界面连续录屏',body,'recording'))
simrows=[]
for key,x in m['result'].items():
    if '攒星' in key:continue
    title=key.replace('仅已配置兑换·免费','兑换换满，不另花钻 / 现金').replace('仅已配置兑换·','兑换换满＋').replace('额外假设每日蓝2紫1·免费','另假设每日蓝2紫1')
    simrows.append((h(title),' / '.join(str(int(x['median_by_day'][i])) for i in (6,13,20)),f"{x['completion_rate']:.1%}",f"{x['diamonds_median']:,.0f}",f"${x['usd_median']:.2f}"))
sections.append(section('07 / 玩家能走到哪里：条件试算', '<div class="warning"><b>这是路径模型，不是玩家实测完成率。</b><br>统一假设活动币足够、两路兑换换满；真实免费玩家是否够币仍待核。21天、每场景3,000次，同星级独立随机近似全服洗牌袋；未开启自选箱统一留到D21补缺（开启后限时24小时），非最省钱攻略。</div>'+table(['模型投入','D7 / D14 / D21件数中位','D21全齐','钻石中位','现金中位'],simrows)+'<p>只算已配置的兑换容量时，零额外现金与钻石场景中位停在44/54；若再假设每日蓝2紫1，则变为50/54。<b>两者差异说明每日发箱的真实入口必须先核清，不能把旧模型里的每日投放直接当现配。</b></p><details class="details"><summary>模型边界与旧版更正</summary><p>模型时间轴另作假设：勋章蓝30紫10摊在D1～D7；航海四期于D1/6/11/16一次领满，未以部署回执确认。D7/D14结果受此影响。本轮用真实章节9件完成条件；旧v4以星级收集比例近似完成章节，会提前给自选。旧v4还把持证每日全购按$4.99算，本轮按现价$2.99。模型不计未验证的其他发箱渠道、不模拟全服洗牌状态，也不把模型结果当上线KPI。</p><p>持证花钻场景只买优价货架，不叠普通钻石货架。全购现金按未全齐日购买；高星随机、领取顺序和自选策略均会改变结果。</p></details>','simulation'))
checks=[('章节奖励对需求','存在差异·待处理','第4章缺紫箱×3；第6章现配信物1/需求2。未改投放，不作业务通过。'),('配置与引用','已核','固定远端SHA；54卡、6章、奖励/商店/组合礼包/权益链。引用无缺失不代表兑现全部需求。'),('界面新版本','本轮截图已取得','最终放行以录屏交接的源指纹、实际编译与操作覆盖为准。'),('连续UI操作','录屏交接后回填','不能用截图代替真实点击与返回。'),('开箱 / 回收 / 兑换到账','待同场景证据','服务端请求、前后库存与消耗、重登保持。'),('真实支付回调','未验','GM造状态不替代真实充值链路。'),('免费投放实际可达','待核','活动币免费收入预算、每日2蓝1紫是否存在未合配置。'),('线上排期与部署','未在本报告执行','计划21天；以正式服务器部署回执为准。')]
if video.is_file():
    checks=[(a,('连续UI已录；见时间点' if a=='连续UI操作' else b),('58秒连续GameView及九个步骤；只认本片覆盖操作，未验真实付款。' if a=='连续UI操作' else c)) for a,b,c in checks]
    checks.append(('新增文案多语','本地已导入，完整多语待验','三个新key已导本地16语；中央Sheet401未同步，完整多语界面不作通过。'))
fingerprint={}
compilefile=Path(handoff.get('compile_manifest',str(E/'daily_style_compile_start.json')))
if compilefile.exists():
    compiledata=json.loads(compilefile.read_text(encoding='utf8'))
    for p,want in handoff.get('targets',compiledata.get('targets',{})).items():
        q=Path(p);got=hashlib.sha256(q.read_bytes()).hexdigest() if q.exists() else None
        fingerprint[p]={'compiled_sha256':want,'current_sha256':got,'equal':got==want}
runtime_sources_match=bool(fingerprint) and all(x['equal'] for x in fingerprint.values())
recorded_assets_intact=video.is_file() and hashlib.sha256(video.read_bytes()).hexdigest()==handoff.get('video_sha256') and all(hashlib.sha256(Path(x['screenshot']).read_bytes()).hexdigest()==x['sha256'] for x in handoff.get('screenshots',[]))
version_path=Path(handoff['current_version'])
version=json.loads(version_path.read_text(encoding='utf8'))
log=Path(handoff['build']['path']).read_text(encoding='utf8')
compile_ok='Tundra build success' in log and log.rfind('Tundra build success')>log.rfind('error CS')
frozen_snapshot_verified=recorded_assets_intact and version['targets']==handoff['targets'] and compile_ok
prior_proof={'sha256':hashlib.sha256(version_path.read_bytes()).hexdigest()}
if video.is_file() and not runtime_sources_match and not frozen_snapshot_verified:
    raise RuntimeError('Neither current runtime version nor previously reviewed frozen recording can be verified')
if not runtime_sources_match:
    for s in sections:
        if s['h2'].startswith('05 /'):
            s['html']='<div class="warning"><b>这些截图与58秒片对应19:04固定验收版本。</b>共享工程交窗后可能变化，以下只证明记录中的版本与操作；首页遮挡等问题保留待修。</div>'+s['html']
audit={'config_ref':d['source_ref'],'tables':d['tables'],'album_configuration':d,'conditional_model':m,'upstream_currency_chain':currency_chain,'runtime_source_hashes':fingerprint,'handoff':handoff,'model':{'seed':m['seed_base'],'n_per_scenario':3000,'not_player_data':True},'built_at':datetime.datetime.now().astimezone().isoformat()}
audit.update({'runtime_scope':'frozen_20261030_1904_ui_revision','current_runtime_sources_match':runtime_sources_match,'recorded_assets_intact':recorded_assets_intact,'runtime_version_manifest_sha256':prior_proof['sha256'],'frozen_snapshot_verified':frozen_snapshot_verified})
extra_check=R/'上游货币链_独立验收.json'
if extra_check.exists():audit['upstream_numerical_check']=json.loads(extra_check.read_text(encoding='utf8'))
checker=R/'数值独立验收.json'
checker_text='独立数值复核进行中；未以自查代替独立结论。'
if checker.exists():
    ck=json.loads(checker.read_text(encoding='utf8'));audit['numerical_check']=ck
    checker_text=h(str(ck.get('summary',ck.get('status','详见随附独立验收JSON'))))
appendix='<details class="details"><summary>版本、数值核验与可接管证据</summary><p>配置：<code>dev_festival_11@'+d['source_ref']+'</code>；本轮远端核实同SHA。实际UI可能包含待合源修改，UI不能仅用配置分支SHA代表。</p><p>独立数值复核：'+checker_text+'</p><p>冻结20张配置的SHA256、54卡完整奖励、录屏交接与源指纹已随本页内嵌。点击下载可交给下一位复验。</p><button id="download-evidence" type="button">下载本页证据清单 JSON</button></details>'
sections.append(section('08 / 验收边界与交接',table(['验收项','状态','判定依据 / 尚缺证据'],checks)+appendix,'evidence'))
from album_review_revision import revise,EXTRA_CSS
sections,revision=revise(sections,d,m,handoff,table,section,qa.data_uri)
sections[0]['html']='<p class="warning"><b>19:04界面版：58秒连续流程，首页入口遮挡待修，源码未提交。</b><br>数值仍冻结df11@4bdf476d；运行鉴赏证49.99。下文29.99／9.99为前版模型假设，新“前7天黑金至尊特惠”尚未实现。全页不作上线放行结论。</p>'+sections[0]['html']
audit['ui_update_source']=handoff['ui_original_handoff']
audit['ui_business_scope']={'config_baseline':'df11@4bdf476d','runtime_pass_usd':49.99,'historical_model_pass_usd':29.99,'historical_model_sprint_usd':9.99,'latest_user_proposal':'前7天黑金至尊特惠，含证/染色/宝箱/养成；尚未配置','pending':handoff['pending_scope']}

audit['presentation_revision_v2']=revision
audit['supplemental_images']=[json.loads((R/'模块切图_补充截图来源.json').read_text(encoding='utf8'))]
v2_check=R/'修订v2_独立验收.json'
if v2_check.exists():audit['report_revision_numerical_check']=json.loads(v2_check.read_text(encoding='utf8'))
report={'title':'节日集卡册 · 数值与界面验收 · 2026-10-30','ticket':'X3 / FESTIVAL ALBUM / REVIEW 10.30','headline':'金秋黑金鉴藏册<br>数值 × 玩家路径 × 实机验收','subtitle':'供今天评审：先看玩家拿到什么，再看要付出什么，最后按实机证据判断做到哪一步。','status':'partial','banner':'<b>评审版 · 已核配置，按证据分项验收</b><p>数值基线已固定；界面与录屏按版本标注，真实支付、到账、重登与正式排期单列边界。</p>','sections':sections,'footer_left':'X3 · 节日集卡册 · 验收资料','footer_right':datetime.datetime.now().strftime('%Y-%m-%d %H:%M')}
report.update({'title':'节日集卡册 · 玩家路径与奖励细则 · v2','headline':'节日集卡册 · 玩家怎么走，钱怎么花','subtitle':'主推29.99通行证，配合每日小额复购、核心玩法日常活跃和9.99尾段冲刺。','banner':''})
report.update({'title':'节日集卡册 · 数值冻结基线与19:04界面验收','headline':'节日集卡册 · 数值与当前界面分项验收','subtitle':'58秒新实机与版本指纹；保留冻结数值、条件模型和全部待修项，不作线上放行。'})
output=qa.build(report)
payload=json.dumps(audit,ensure_ascii=False).replace('<','\\u003c')
script='''<dialog class="zoom" id="zoom"><button type="button" id="closezoom">关闭</button><img alt="实机截图原图" id="zoomimg"></dialog>
<script>
const days=document.getElementById('days'),priv=document.getElementById('priv'),sprint=document.getElementById('sprint');
function update(){const n=+days.value,p=priv.checked;document.getElementById('daysout').textContent=n;document.getElementById('cashcost').textContent='$'+((p?29.99:0)+(p?2.99:4.99)*n+(sprint.checked?9.99:0)).toFixed(2);document.getElementById('gemcost').textContent=((p?1480:2960)*n).toLocaleString()+' 钻';document.getElementById('boxcost').textContent=46*n+' 个';}days.addEventListener('input',update);priv.addEventListener('change',update);sprint.addEventListener('change',update);update();
const zoom=document.getElementById('zoom');document.querySelectorAll('.evidence-image').forEach(x=>{x.tabIndex=0;const open=()=>{document.getElementById('zoomimg').src=x.src;zoom.showModal()};x.addEventListener('click',open);x.addEventListener('keydown',e=>{if(e.key==='Enter')open()})});document.getElementById('closezoom').onclick=()=>zoom.close();zoom.addEventListener('click',e=>{if(e.target===zoom)zoom.close()});
const moduleTabs=[...document.querySelectorAll('.module-tabs [role=tab]')];function selectModule(tab){moduleTabs.forEach(t=>{const active=t===tab;t.setAttribute('aria-selected',String(active));t.tabIndex=active?0:-1;document.getElementById(t.getAttribute('aria-controls')).hidden=!active})}moduleTabs.forEach((tab,i)=>{tab.addEventListener('click',()=>selectModule(tab));tab.addEventListener('keydown',e=>{let n;if(e.key==='ArrowDown'||e.key==='ArrowRight')n=(i+1)%moduleTabs.length;if(e.key==='ArrowUp'||e.key==='ArrowLeft')n=(i+moduleTabs.length-1)%moduleTabs.length;if(e.key==='Home')n=0;if(e.key==='End')n=moduleTabs.length-1;if(n!==undefined){e.preventDefault();selectModule(moduleTabs[n]);moduleTabs[n].focus()}})});
document.querySelectorAll('[data-seek]').forEach(b=>b.onclick=()=>{const v=document.getElementById('review-video');if(v){v.currentTime=+b.dataset.seek;v.scrollIntoView({block:'center',behavior:'auto'});v.play()}});
document.getElementById('download-evidence').onclick=()=>{const blob=new Blob([document.getElementById('evidence-json').textContent],{type:'application/json;charset=utf-8'});const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download='festival-album-evidence-20261030.json';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000)};
</script>'''
head,sep,body=output.partition('<div class="wrap">')
output='<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'+head+CSS+EXTRA_CSS+'</head><body>'+sep+body+f'<script id="evidence-json" type="application/json">{payload}</script>'+script+'</body></html>'
dest=R/'节日集卡册_验收_20261030.html';dest.write_text(output,encoding='utf8')
(R/'报告构建清单.json').write_text(json.dumps({'path':str(dest),'sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),'bytes':dest.stat().st_size,'screenshots':len(shots),'video_embedded':video.is_file() and video.suffix.lower()=='.mp4','runtime_source_hashes':fingerprint},ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps({'path':str(dest),'bytes':dest.stat().st_size,'screenshots':len(shots),'video':str(video) if video.is_file() else None,'runtime_sources_match':all(x['equal'] for x in fingerprint.values())},ensure_ascii=False))
