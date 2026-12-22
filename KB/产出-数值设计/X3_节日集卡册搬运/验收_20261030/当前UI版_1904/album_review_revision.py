"""User-facing v2: video first, plain player path, complete reward disclosure."""
from pathlib import Path
import json,html,collections
R=Path(__file__).resolve().parent

def revise(sections,d,m,handoff,table,section,data_uri):
    x=json.loads((R/'修订v2_奖励细则与收集百分比.json').read_text(encoding='utf8'))
    h=html.escape
    old=dict(zip(('decision','path','numbers','sources','screens','recording','simulation','evidence'),sections))
    quality_names={'230018':'蓝色藏品礼盒','230019':'紫色藏品礼盒','230020':'橙色藏品礼盒'}
    def display_name(item,name):return quality_names.get(item,name)
    def reward(rows):return '＋'.join(h(display_name(r['item_id'],r['name']))+'×'+str(r['quantity']) for r in rows)
    def copy_section(key,title):
        return {'h2':title,'html':old[key]['html']}
    out=[copy_section('recording','01 / 先看录屏：主要界面怎么走')]
    out[0]['html']='<p class="small">本片为19:04固定界面版本。29.99通行证与9.99冲刺为原报告模型；现运行价49.99，新黑金至尊组合方案尚未实现。</p>'+out[0]['html']
    goal='<div class="metrics"><div class="metric"><strong>$29.99</strong><span>主付费：通行证解锁黑金奖励与权益</span></div><div class="metric"><strong>$0.99起</strong><span>日常复购：买鉴赏箱，继续补收藏</span></div><div class="metric"><strong>$9.99</strong><span>尾段冲刺：只为剩余缺口付一次</span></div><div class="metric"><strong>7 模块</strong><span>现有6个功能＋计划新增冲刺</span></div></div>'
    nav='<nav aria-label="评审目录">'+''.join(f'<a href="#{i}">{t}</a>' for i,t in [('recording','先看录屏'),('path','玩家怎么走'),('modules','7个模块'),('numbers','拿什么奖励'),('sources','每天买什么'),('simulation','各层进度'),('screens','界面原图'),('evidence','待完成项')])+'</nav>'
    steps=[
      ('先让玩家每天来玩','玩家先参加福箱、航海等核心活动。有了勋章和航海代币，就到活动集市换蓝紫鉴赏箱；集卡是给这些日常参与再添一个目标。'),
      ('开出新藏品，马上领到东西','新藏品计入六章进度，去手册领普通奖励。重复的藏品去回收换星，再换箱或自选；不会因为重复就完全白抽。'),
      ('旧模型：29.99通行证的购买理由','玩家已有一些收藏时，能看到对应的黑金奖励。买证后可领这些额外奖励，同时获得每日全购优惠和专享商店；买的是额外收益与后续优惠。'),
      ('每天花小钱，补今天的收藏','低星还缺时，0.99包补蓝紫；想补5星时，看带橙箱的礼包。持证玩家2.99全购拿蓝31、紫12、橙3，作为日常复购主入口。'),
      ('中后期看缺什么，不再只堆数量','前四章主要是3/4星；后两章才卡5/6星。低星齐了，蓝紫的价值转向回收星；只差6星时，要明确引到红箱或自选。'),
      ('尾段还有缺口，再给9.99冲刺','在玩家看得见还差哪几件时，提供一次小额补缺选择。建议以自选/补缺内容承接；具体给几件尚待配数，不能承诺一买就全齐。')]
    path=goal+'<p class="lead"><b>我们希望玩家走的是：每天玩核心活动 → 收集、领奖 → 买29.99通行证 → 每日小额补卡 → 尾段用9.99冲刺补缺。</b></p><div class="route">'+''.join(f'<article><b>{a}</b><p>{b}</p></article>' for a,b in steps)+'</div>'
    path+='<p class="note">本节保留原报告的29.99通行证／9.99冲刺模型，不代表最新定价决定。数值冻结源19.99、19:04运行态49.99分开记账；最新前7天黑金至尊阶梯组合尚未配置。</p>'
    player_section=section('03 / 前版条件路径模型（非当前定价方案）',path,'path')
    modules=[
      ('1','鉴藏册','看六章进度、章奖和全册大奖','让玩家知道还差什么、集齐值不值得','已有'),
      ('2','鉴赏家手册＋通行证','普通/黑金两轨，按新藏品领奖','旧模型按29.99；本片运行49.99，权益与价格分开核','模块已有；证价待改'),
      ('3','开卡包','开启蓝/紫/橙/红鉴赏箱','把活动参与和付费转成收藏进度','已有'),
      ('4','每日礼包','三档小额包＋一键全购','承接每天的小额、高频复购','已有'),
      ('5','卡包商店','用钻石、鉴赏星换箱；持证有专享区','补缺、消耗库存资源，也表达持证权益','已有'),
      ('6','藏品回收','重复藏品换金秋鉴赏星','让重复有去处，回到补缺循环','已有'),
      ('7','旧提案：尾段冲刺礼包','后期按剩余缺口提供补缺内容','9.99单档，承接最后一小步付费','计划新增；内容待配')]
    files=['album.png','handbook.png','openpack.png','daily.png','shop.png','recycle.png',None]
    tabs=[];panels=[]
    for j,(row,filename) in enumerate(zip(modules,files),1):
        num,name,action,purpose,status=row
        tabs.append(f'<button type="button" role="tab" id="module-tab-{j}" aria-controls="module-panel-{j}" aria-selected="{str(j==1).lower()}" tabindex="{0 if j==1 else -1}"><span class="module-num">{num.zfill(2)}</span><span>{h(name)}<small>{h(status)}</small></span></button>')
        if filename:
            caption='19:04同轮商店实机；历史账号权限边界见视频与待验项。' if j==5 else '19:04验收实机原图；点击放大查看。'
            visual=f'<figure class="module-shot"><img class="evidence-image" loading="lazy" src="{data_uri(str(R/"运行截图_1904"/filename))}" alt="{h(name)}对应实机截图"><figcaption>{caption}</figcaption></figure>'
        else:
            visual='<div class="module-empty"><strong>尚未配置</strong><p>9.99尾段冲刺礼包还没有实机界面，当前无截图。</p><p>目标：在收集尾段提供一次小额补缺；具体内容与数量待配。</p></div>'
        panels.append(f'<div class="module-panel" role="tabpanel" id="module-panel-{j}" aria-labelledby="module-tab-{j}" tabindex="0"'+('' if j==1 else ' hidden')+f'><div class="module-info"><span class="small">模块 {num} / 7</span><h3>{h(name)}</h3><p><b>玩家做什么</b><br>{h(action)}</p><p><b>为什么有这一块</b><br>{h(purpose)}</p><p class="note">{h(status)}</p></div>{visual}</div>')
    browser='<div class="module-browser"><div class="module-tabs" role="tablist" aria-label="选择功能模块">'+''.join(tabs)+'</div><div class="module-panels">'+''.join(panels)+'</div></div>'
    body=nav+'<p>点击一个模块，右侧显示对应实机截图和用途。<b>现有6个功能＋计划新增1个冲刺。</b></p>'+browser+'<details class="details"><summary>展开7模块完整说明表</summary>'+table(['序号','模块','玩家在这里做什么','作用','状态'],modules)+'</details><p class="small">普通/黑金两轨归在同一本手册中；外部福箱、航海作为进卡来源另列。截图按各自版本标注，不代表新目标已配置。</p>'
    out.append(section('02 / 7个功能模块，点选查看对应截图',body,'modules'))
    out.append(player_section)
    rule_rows=[('3★藏品（32件）','蓝藏品礼盒×1','紫藏品礼盒×1'),('4★藏品（13件）','紫藏品礼盒×1','橙藏品礼盒×1'),('5★藏品（6件）','橙藏品礼盒×1','橙藏品礼盒×2'),('6★藏品（3件）','橙藏品礼盒×1','橙藏品礼盒×2；部分藏品另有特殊奖')]
    rewards_html='<p><b>先拿到一种新藏品，再到手册领取对应奖励；领到礼盒后，再开礼盒拿资源。</b>普通轨不需要买证；黑金轨需要持证且已经拿到对应藏品。两轨各领一次，重复藏品不会再次触发首得奖励。</p>'+table(['新藏品星级','普通轨：每件给什么','黑金轨：每件额外给什么'],rule_rows)
    specials=[c for c in x['cards'] if any(r['item_id'] not in ('230018','230019','230020') for r in c['normal']+c['black'])]
    rewards_html+='<h3>四件特殊藏品：把额外奖励写全</h3>'+table(['藏品','普通轨完整奖励','黑金轨额外完整奖励'],[(h(c['name'])+f"（{c['star']}★）",reward(c['normal']),reward(c['black'])) for c in specials])
    rewards_html+='<h3>礼盒里到底能开出什么</h3><p>下表是<b>藏品礼盒</b>，产出资源；用于收集卡片的是另一个<b>鉴赏宝箱</b>。每开1个礼盒，只随机获得下列其中1项。</p>'
    all_ids=list(dict.fromkeys(r['item_id'] for p in x['pools'].values() for r in p['entries']))
    pool_maps={k:{r['item_id']:r for r in v['entries']} for k,v in x['pools'].items()}
    pool_rows=[]
    for item in all_ids:
        row=[h(x['item_names'][item])]
        for box in ('230018','230019','230020'):
            e=pool_maps[box].get(item);row.append(f"×{e['quantity']:,} · {e['probability']:.0%}" if e else '—')
        pool_rows.append(row)
    pool_rows.append(('单盒概率合计','100%','100%','100%'))
    rewards_html+=table(['资源','蓝礼盒：数量 / 概率','紫礼盒：数量 / 概率','橙礼盒：数量 / 概率'],pool_rows)
    val=json.loads((R/'单盒价值_估值取证.json').read_text(encoding='utf8'))
    value_rows=[]
    for bid in ('230018','230019','230020'):
        v=val['values'][bid]
        value_rows.append((quality_names[bid],f"{float(v['priced_expected_diamonds']):,.2f}钻",f"约${float(v['priced_usd_equivalent']):.2f}",'已覆盖全部候选项' if v['complete'] else '仅已定价部分；另有5%概率获渊海秘币×1，未折价'))
    rewards_html+='<h3 id="box-values">单个藏品礼盒值多少</h3><p><b>按每个候选奖励的「数量×概率×单价」相加，算长期平均资源价值。</b>每次实际只出其中一项；美元仅按500钻＝1美元折算，不代表现金返还或礼盒售价。</p>'+table(['资源礼盒','单盒概率加权价值','美元等值','估值覆盖'],value_rows)
    rewards_html+='<p class="note">估值优先采用普通钻石店价格；缺项采用注明门槛的VIP货架价和历史数值锚，因此不是统一的原价口径，也不据此直接宣称通行证ROI。橙盒完整期望值＝2,717.30钻＋0.05×渊海秘币单价；秘币独立价未确认，未按0计价。</p>'
    anchor_rows=[]
    for iid,p in val['prices'].items():
        anchor_rows.append((h(x['item_names'][iid]),'待定' if p['diamonds'] is None else f"{float(p['diamonds']):,.2f}钻/个",h(p['basis'])))
    rewards_html+='<details class="details"><summary>展开单价来源与估值口径</summary>'+table(['道具','本次单价','来源 / 限制'],anchor_rows)+'<p class="small">商店价格读取与本报告相同的冻结配置。在线价值表授权已过期；技能书与材料袋沿用表内注明日期的历史价值锚，尚未重新确认在线主表。Ⅲ阶蓝图普通店行关闭，因此采用可见的VIP货架32,500钻，未使用关闭行50,000钻。</p></details>'
    normal=collections.Counter();black=collections.Counter()
    for c in x['cards']:
        for r in c['normal']:normal[r['item_id']]+=r['quantity']
        for r in c['black']:black[r['item_id']]+=r['quantity']
    def total(counter):return '；'.join(h(display_name(i,x['item_names'][i]))+'×'+str(n) for i,n in counter.items())
    rewards_html+='<h3>54件全收集时，手册一共能领多少</h3>'+table(['奖励轨','全部领取总量'],[('普通轨（免费）',total(normal)),('黑金轨（持证后额外）',total(black)),('两轨礼盒合计','蓝32＋紫45＋橙40，共117个藏品礼盒；特殊奖另计')])
    rewards_html+='<p class="note">买证只解锁黑金奖励资格，不会直接送出54件藏品或一次发完63个黑金礼盒。礼盒奖池里的各项是随机候选，不能把每盒所有候选都加起来当收益。</p>'
    rewards_html+='<h3>集齐章节、集齐全册，另外给什么</h3>'+table(['目标','当前已核奖励'],[(h(g['name'])+'（9件）',reward(g['reward'])) for g in x['groups']]+[('全册54件',reward(x['book_rewards']))])
    rewards_html+='<p class="warning">章奖与10-28需求仍有两处差异：第4章少紫鉴赏箱×3；第6章信物现配1、需求2。这里展示现配，尚未擅改投放。</p>'
    rewards_html+='<details class="details"><summary>展开54件藏品逐项奖励（按六章）</summary>'
    for g in x['groups']:
        rewards_html+='<h3>'+h(g['name'])+'</h3>'+table(['藏品','星级','普通轨','黑金轨额外'],[(h(c['name']),str(c['star'])+'★',reward(c['normal']),reward(c['black'])) for c in x['cards'] if c['chapter']==g['id']])
    rewards_html+='</details>'
    out.append(section('04 / 鉴赏家手册：什么时候领、每件领多少',rewards_html,'numbers'))
    daily=[('还在补3/4星','$0.99','蓝鉴赏箱×6＋紫鉴赏箱×1','低门槛尝试，补基础收藏'),('开始补5星','$2.99','蓝×10＋紫×4＋橙×1','橙箱每个保1张5星'),('普通玩家一键全购','$4.99','蓝×31＋紫×12＋橙×3','三档合购，别与4.99单档混淆'),('持证玩家一键全购','$2.99','同样蓝×31＋紫×12＋橙×3','用每日优惠推动持证后的复购'),('尾段还有缺口','$9.99（目标）','建议自选/补缺；数量待配','不做大额追投，不承诺一次必齐')]
    purchase=table(['玩家现在缺什么','买多少金额','具体买到什么','为什么买'],daily)+'<p class="small">当前还有4.99单档：蓝15＋紫7＋橙2；与普通全购同价，页面应把全购内容表达清楚。</p>'
    purchase+='<p><b>后期只差6星时：</b>每日礼包没有红箱，不能只靠蓝紫数量继续卖。先引导玩家看鉴赏星兑换、持证专享红箱和自选；尾段再用9.99冲刺承接剩余缺口。</p>'
    purchase+='<div class="two"><div class="note"><b>福箱日常接进集卡</b><br>玩福箱 → 每把钥匙产1勋章 → 集市换蓝紫鉴赏箱。该路换满要350勋章；免费能拿多少钥匙还需核。</div><div class="note"><b>航海日常接进集卡</b><br>用罗盘航行 → 岛屿事件产代币 → 巡游集市换蓝紫箱。四期兑换容量需1,040代币，能否赚足还需核。</div></div>'
    purchase+='<p>消费举例：只买证 <b>$29.99</b>；证＋3天权益全购 <b>$38.96</b>；再买一次9.99冲刺则为 <b>$48.95</b>。这是金额示例，不是集齐保价或总消费上限。</p>'
    purchase+='''<div class="calc"><div class="calc-row"><b>按最新目标算一算</b><label>每日全购 <input id="days" type="range" min="0" max="21" value="3"> <output id="daysout">3</output> 天</label><label><input id="priv" type="checkbox" checked> 买29.99通行证</label><label><input id="sprint" type="checkbox"> 加一次9.99冲刺</label></div><div class="calc-results"><div><small>现金总额</small><strong id="cashcost"></strong></div><div><small>所选钻石货架买满（另选）</small><strong id="gemcost"></strong></div><div><small>每日全购取得鉴赏箱</small><strong id="boxcost"></strong></div></div><p class="small" style="color:#d4c7a8">冲刺仅计算目标价，内容未配，不计入箱数或收集进度。鉴赏箱、钻石货架是可选投入，不要求每天都买满。</p></div>'''
    out.append(section('05 / 每天买什么，最后差几件时买什么',purchase,'sources'))
    labels=['只参加活动，不额外花钱/钻','不买证，愿意花钻补卡','买29.99证＋花钻补卡','买证＋每日全购＋花钻']
    tier_rows=[]
    for title,t in zip(labels,x['tiers']):
        cells=[title]
        for n,pct in zip(t['collected_by_day'],t['collection_percentage']):
            cells.append(f'<b>{int(n)}/54 · {pct:.1f}%</b><div class="progressbar"><span style="width:{pct:.4f}%"></span></div>')
        cells.extend([f"{t['full_collection_rate']:.1%}",f"${t['cash_goal_pass_29_99']:.2f}",f"{t['diamond_median']:,.0f}"])
        tier_rows.append(cells)
    tier_rows.append(('新增9.99尾段冲刺','—','—','内容待配，暂不算进度','待模拟','$9.99单次','待核'))
    layers='<p>先看每层玩家收了多少，再看这一层有多少人集齐。<b>件数和百分比都按54件全册计算。</b></p>'+table(['玩家投入方式','第7天收集','第14天收集','第21天收集','这层有多少人全齐','现金中位','钻石中位'],tier_rows)
    layers+='<p class="note">这是条件试算：假设玩家能换满两路活动币商店，实际免费货币是否够还没核完。29.99场景沿用现有权益与投放，只把原证价19.99加10；尚未加入9.99冲刺。收集百分比是中位件数÷54，整册集齐率是这一层集满的玩家占比，含义不同。</p>'
    layers+='<p class="note">当前试算中，持证＋每日全购＋花钻的人，第7天中位已集齐，之后就没有继续补卡的需求。日购应服务收集期间的小额复购；9.99冲刺面向尾段仍有缺口的人，已经齐的玩家不继续推补卡包。</p>'
    layers+='<p><b>读成玩家路径就是：</b>不额外投入的人先收到大半；愿意花钻的人继续补后两章；买证的人多拿奖励、买箱更便宜；愿意每日小额复购的人更快补到高星。最后一两件的缺口，留给自选和计划中的9.99冲刺。</p>'
    layers+='<details class="details"><summary>查看试算前提</summary><p>21天、每层3,000次；勋章箱摊D1～7，航海箱在D1/6/11/16领满。这些是时序假设，不是实际玩家数据；未开启自选留末日补缺，开启后24小时。模拟近似全服随机抽取，不承诺单人按此结果集齐。旧版额外每日蓝2紫1未追到配置入口，未算进上面四层。</p></details>'
    out.append(section('06 / 前版投入假设下的收集进度（保留模型）',layers,'simulation'))
    out.append(copy_section('screens','07 / 六张实机原图，点开看细节'))
    pending=table(['本次目标','已核现状','后续需要做什么'],[('鉴赏证价格与新版组合','冻结源19.99；19:04运行49.99','新前7天至尊组合待定分档、原皮资格和已购证规则；不能以旧29.99模型代替'),('尾段冲刺$9.99','当前没有配置','定补缺内容和数量，再验证收集进度'),('每天核心玩法活跃','福箱/航海到鉴赏箱链已追通','补齐免费收入预算，确认实际可达'),('普通/黑金奖励','本页已展开全部54件与礼盒概率','处理两处章奖差异，补到账与重登证据')])
    pending+='<details class="details"><summary>展开原始验收证据、当前未验项与版本</summary>'+old['evidence']['html'].replace('<div id="evidence" class="anchor"></div>','',1)+'</details>'
    pending+='<p class="small">录屏固定在10-30 19:04版本。首页限时自选宝箱入口遮章进度待修；界面源码未提交。真实付款、完整兑换/回收及重登持久化未验；交窗后新增改动不自动纳入本片。</p>'
    out.append(section('08 / 目标方案与现状，还有哪些要跟进',pending,'evidence'))
    return out,x

EXTRA_CSS='''<style>
.module-browser{display:grid;grid-template-columns:250px minmax(0,1fr);border:1px solid #ddd4be;background:#fffdf6}.module-tabs{padding:12px;display:flex;flex-direction:column;gap:6px;background:#eee8d9}.module-tabs button{display:flex;align-items:center;gap:12px;padding:14px 12px;text-align:left;border:1px solid transparent;background:transparent;color:#554724;cursor:pointer;font:inherit;font-size:14px}.module-tabs button small{display:block;font-size:11px;margin-top:5px;color:#807b68}.module-tabs button[aria-selected=true]{background:#26291f;color:#f7d98e;border-color:#a6812e}.module-tabs button[aria-selected=true] small{color:#d0c8af}.module-tabs button:focus-visible{outline:3px solid #b78f30;outline-offset:2px}.module-num{font-size:12px;opacity:.7}.module-panel{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,310px);gap:24px;padding:20px;min-height:590px}.module-panel[hidden]{display:none}.module-info h3{font-size:23px;margin:12px 0 25px}.module-info p{font-size:14px;line-height:1.9}.module-shot{margin:0;min-width:0}.module-shot img{display:block;width:100%;height:auto;max-height:550px;object-fit:contain;cursor:zoom-in}.module-shot figcaption{padding-top:10px;font-size:11px;line-height:1.7;color:#797460}.module-empty{padding:30px;background:#eee8d9;align-self:start;border:1px dashed #bca574;line-height:1.9}.module-empty strong{font-size:24px}.module-empty p{font-size:14px}#box-values{scroll-margin-top:18px}
@media(max-width:900px){.module-browser{grid-template-columns:210px minmax(0,1fr)}.module-panel{grid-template-columns:1fr}.module-info h3{margin:8px 0}.module-info p{margin:8px 0}.module-shot{max-width:310px;margin:auto}}@media(max-width:600px){.module-browser{display:block}.module-tabs{display:grid;grid-template-columns:1fr 1fr}.module-tabs button{font-size:12px;padding:10px;gap:8px}.module-panel{min-height:0;padding:16px}.module-tabs button:last-child{grid-column:1/-1}}
.wrap{padding-top:24px}header .eyebrow{display:none}.ticket{margin-bottom:8px;padding:4px 10px}header{margin-bottom:20px}.banner{padding:10px 16px;margin-top:15px}.banner .dot{font-size:20px}.banner b{font-size:14px}.banner p{font-size:12px}h1{font-size:36px}section:first-of-type{margin-top:20px}.video-shell video{max-height:580px}.progressbar{height:5px;background:#e9e1cd;margin-top:8px;min-width:100px}.progressbar span{display:block;height:100%;background:#aa8738}#recording{scroll-margin-top:10px}#path{scroll-margin-top:10px}.calc select{padding:5px}.details table{margin-top:15px}
</style>'''
