"""沿星璃老虎机数值报告格式呈现钓鱼；只改展示，不重算数值。"""
from pathlib import Path
import collections,hashlib,html,json,re
import markdown
from bs4 import BeautifulSoup

ROOT=Path(__file__).resolve().parents[1]

def render():
    out=ROOT/'收口_20261109'
    simpath=out/'整期路径_试算.json'
    modelpath=ROOT/'evidence/model.json'
    sim=json.loads(simpath.read_text(encoding='utf-8'))
    model=json.loads(modelpath.read_text(encoding='utf-8'))
    old=json.loads((ROOT/'evidence/x3_design_v2.json').read_text(encoding='utf-8'))
    stages=json.loads((ROOT/'单渔场图鉴阶段投放_20261106/图鉴阶段_当前调整.json').read_text(encoding='utf-8'))
    design=json.loads((ROOT/'纪念卡与英雄皮肤_20261106/设计数据.json').read_text(encoding='utf-8'))
    from exchange_cost_report import MODEL as COST_MODEL,load as load_cost,pair as cost_pair,html_section
    exchange=load_cost() if COST_MODEL.exists() else None
    fields=(ROOT/'正式值_给98_20261109.md').read_text(encoding='utf-8')
    source=BeautifulSoup(markdown.markdown(fields,extensions=['tables','fenced_code']),'html.parser')
    esc=lambda x:html.escape(str(x))
    def table(head,rows):
        return '<div class="table-wrap"><table><thead><tr>'+''.join('<th>'+esc(x)+'</th>' for x in head)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+esc(x)+'</td>' for x in row)+'</tr>' for row in rows)+'</tbody></table></div>'
    def note(text,kind='note'):
        return f'<div class="{kind}">{text}</div>'
    def sectiontitle(k,t,lead):
        return f'<div class="section-label">{k}</div><h2>{t}</h2><p class="lead">{lead}</p>'
    panels=[]
    def panel(key,label,body):panels.append((key,label,body))

    from token_values_report import html_section as token_values_html
    from token_values_20261109 import load as load_token_values
    token_values=load_token_values()
    panel('values','代币价值','<div class="section-label">00 / 全稿统一美元口径</div>'+token_values_html())

    body=sectiontitle('01 / 先看这版','先看花多少钱，再看能拿什么','沿用已经过的数值稿。本轮确认直接合并，剩余金额和代码差异单独列出。')
    body+=note('<strong>先看体验，再定具体数值。</strong> 用户已定基础三条合计与集齐大奖各50%；新增<a href="#experience">钓鱼体验曲线</a>先比较普通钓鱼、命中间隔和逐批反馈，最后列建议。旧17:18奖励、预算和兑换成本均为历史参考，不是50%方案报价。','decision')
    body+='<div class="summary-grid">'+''.join(f'<div class="summary"><span>{a}</span><strong>{b}</strong><p>{c}</p></div>' for a,b,c in [
        ('鱼竿权益','×5 → ×10 → 跳过动画','$4.99／$19.99／$49.99；一键全购$49.99。'),
        ('图鉴与纪念卡','10档 · 20张满级','图鉴6＋成就6＋商店10，渠道上限22张。'),
        ('皮肤与互动','皮肤随竿 · 互动换币','皮肤只最高竿/全购；互动道具2800鱼币。')])+'</div>'
    body+='<h3>选择一条明确购买路线</h3><p>只切换已有试算结果，不把预算线性插值成不存在的购包方案。7天任务做满、100%成功；优先补卡，再换互动，最后换材料。</p>'
    body+='<div class="controls"><label for="scenario">购买路线</label><select id="scenario">'+''.join(f'<option value="{i}"'+(' selected' if i==2 else '')+'>'+esc(z['path']['name'])+' · $'+f"{z['cash_usd']:.2f}"+'</option>' for i,z in enumerate(sim['paths']))+'</select></div>'
    body+='<div class="metric-grid" aria-live="polite"><div class="metric"><span>整期实付</span><strong id="metric-cash"></strong><small>含鱼竿、BP、罐及已达标成就</small></div><div class="metric"><span>鱼币预算中位数</span><strong id="metric-coins"></strong><small id="metric-range"></small></div><div class="metric"><span>平均可获得纪念卡</span><strong id="metric-card"></strong><small>按补至20张的兑换策略</small></div><div class="metric"><span>可兑2800币互动道具</span><strong id="metric-interaction"></strong><small>先补卡后，样本中有足够余币的比例</small></div></div>'
    body+='<p class="result-line" id="scenario-result"></p>'
    body+=table(['已定项目','这版采用的值','当前状态'],[
        ['鱼竿加成','判定区35／45／60%；鱼币/积分×1.2／1.6／2；重量下限+3／9／15%','本轮已确认'],
        ['纪念卡商店','320币×3张＋800币×7张，共10张；满级后不可兑换','本轮已确认；代码待接'],
        ['英雄皮肤','只随最高档鱼竿/全购获得','本轮已确认；正式道具待接'],
        ['2800币兑换位','改为新制作的皮肤互动道具','投放已确认；内容窗口负责具体效果'],
        ['回收','未用饵1钻（R2100）；鱼不回收；鱼币→1冒险阅历','沿此前确认'],
    ])
    body+=note('这是一份数值收口稿，尚未改游戏配置。当前路径账可复核；同口径历史整期ROI基准仍未核，不能把试算理解为整案已经验收。')
    panel('overview','先看这版',body)

    from free_paid_experience_report import html_section as experience_html,load as load_experience
    experience=load_experience()
    body=sectiontitle('01B / 免费与付费，先体验再定数','钓鱼体验曲线','免费、小额付费、中大额一般与收益优化四种情况；先看总表、增量与能换到什么，再评审50%建议。')
    body+=experience_html()
    panel('experience','钓鱼体验曲线',body)

    body=sectiontitle('02 / 历史单饵与目标','17:18历史三目标试算','本页保留旧奖励和旧整期，不是当前50%定数；请先看前一页“钓鱼体验曲线”。')
    body+=note('用户17:19已定基础三条合计／集齐额外各50%，17:21要求先体验再定数。以下旧分配仅保留历史可追溯，不作为当前正式落表依据。','decision')
    from target_plain_language import md_intro
    body+=markdown.markdown(md_intro(),extensions=['tables'])
    body+='<div class="flow"><div><b>普通鱼 / 重复鱼</b><span>按品质给2／4／10／50币</span></div><i>或</i><div><b>新命中目标</b><span>前两条同奖，第三条大反馈</span></div><i>→</i><div><b>统一结算</b><span>乘最高竿倍率一次，鱼币与积分同额</span></div></div>'
    body+='<h3>完整奖励档与配置对应</h3>'+table(['本轮档位','抽到该轮的权重','TARGET_HIT_REWARD（每种一次）','TARGET_COMPLETE_REWARD（集齐另发）','最后一种合计','整轮合计'],[
        ['稀有',100,'2鱼币','62鱼币','64鱼币','68鱼币'],['史诗',50,'5鱼币','120鱼币','125鱼币','135鱼币'],['传说',10,'10鱼币','240鱼币','250鱼币','270鱼币']])
    body+=note('加权整轮101.5625鱼币不变。本次把价值从单条基础奖移到集齐大奖；第三条合计已含这条基础奖，不能再发一份合计。方向已由用户确认，数量为按此方向重分配的执行稿。','confirmed')
    body+='<h3>普通鱼售价与单饵边界</h3>'+table(['鱼品质','基础售价','首次收集返饵','备注'],[['稀有','2币','3饵','仅首次返饵'],['史诗','4币','5饵','仅首次返饵'],['传说','10币','10饵','仅首次返饵'],['超凡','50币','20饵','仅首次返饵']])
    body+='<p>三种目标不重复；同种鱼一批最多推进一次，本批余鱼正常出售。集齐立即整组刷新，一批最多完成一轮，不把同批余鱼重复投入下一轮。最高档仍可手动最多×10。</p>'
    analytic=json.loads((out/'三目标_不重复精算.json').read_text(encoding='utf-8'))
    body+='<h3>平均完成一轮需要多少饵</h3>'+table(['钓鱼等级','单次1条','单次5条','单次10条','单次50条'],[[lev]+[f"{next(x['mean_baits_per_round'] for x in analytic if x['level']==lev and x['batch']==b):.2f}饵" for b in [1,5,10,50]] for lev in [1,2,3,4,5,6,7,8]])
    body+='<p class="sub">这是固定等级、100%成功的长期平均；整期跨级路径另列。50条一批会延后目标刷新，不能将单条结果直接乘50。美元口径统一引用前面的<a href="#values">代币价值</a>；最终材料价值按实际可兑商品与限购计算。</p>'
    body+=note('开发差异：当前占位代码按鱼品质给20／40／80／160，再加统一200，而且目标鱼仍拿基础币。98需要按本轮档位及上面的单次价值规则调整，单改金额不足以对齐。')
    panel('targets','历史目标试算',body)

    body=sectiontitle('03 / 鱼竿与礼包','三档权益，全购直接到最高档','各档取最高值，不叠乘。单买任一档后不能再全购；逐档买齐$74.97，全购$49.99。')
    body+=table(['档位','价格','单次条数','判定区','鱼币/累计积分','重量下限提升','角色形象'],[
        ['免费','$0','1条','30%','×1','0%','原形象'],['×5','$4.99','手动最多5条','35%','×1.2','3%','原形象'],['×10','$19.99','手动最多10条','45%','×1.6','9%','原形象'],['跳过动画','$49.99','最多min(余饵,50)','60%','×2','15%','阿米娜新皮肤'],['一键全购','$49.99','同最高档','60%','×2','15%','阿米娜新皮肤']])
    body+='<h3>每档实际附赠</h3>'+table(['礼包','鱼饵','定向辅助','钻石','100 VIP点道具','皮肤'],[
        ['$4.99 ×5',5,0,2500,25,'无'],['$19.99 ×10',20,2,10000,100,'无'],['$49.99最高档',60,6,25000,250,'正式英雄皮肤×1'],['$49.99全购总和',85,8,37500,375,'同款皮肤仅1份']])
    body+=note('<strong>本轮已确认：</strong>35／45／60%的判定区，×1.2／1.6／2币分倍率，3／9／15%重量下限提升。全购发三档奖励之和，不再额外重复发三档赠品。','confirmed')
    body+='<h3>联盟团购</h3>'+table(['×5包','×10包','最高档包','全购包'],[[1250,5000,12500,12500]])
    body+='<p>全购按实际$49.99计团购积分和充值积分，不再将三子包计一次。公会礼物是另一套系统，四包GuildGift保持空，不新增礼物。</p>'
    panel('rods','鱼竿与礼包',body)

    body=sectiontitle('04 / 图鉴与成就','一个渔场，图鉴28种收口','鱼种仍保留32种；图鉴阶段保留10档，合计6张纪念卡＋30个传奇万能信物。首次集齐32鱼种最多返196饵。')
    body+=table(['不同鱼种数','本档传奇信物','本档纪念卡','累计信物','累计卡'],[[s['target_unique_fish'],s['target_goods'].get('52003',0),s['target_goods'].get('NEW_FISH_CARD',0),s['cumulative'].get('52003',0),s['cumulative'].get('NEW_FISH_CARD',0)] for s in stages['active_stages']])
    body+=note('沿你此前的决定：删去30／32种末两档，不另新增奖励入口，也不把移出奖励自动塞进BP或成就。')
    body+='<h3>成就礼包六档 · 沿旧稿候选</h3>'+table(['累计成功钓鱼','价格','鱼饵','纪念卡','钻石','100 VIP点道具'],[[p['successful_fish'],f"${p['usd']:.2f}",p['bait'],p['card'],p['gem'],p['vip']] for p in design['packs']])
    body+='<p>六档合计$186.94、1052饵、6卡。达标后才获得购买资格，购买后才发奖励；×50成功计50条。整期试算没有提前借用尚未解锁的成就赠饵。</p>'
    body+='<h3>纪念卡供给</h3><div class="supply"><div><b>6</b><span>图鉴</span></div><i>＋</i><div><b>6</b><span>成就</span></div><i>＋</i><div><b>10</b><span>商店上限</span></div><i>＝</i><div><b>22</b><span>渠道上限 / 满级需20</span></div></div>'
    body+='<p>允许少量溢出，满级后商店不可兑换。不能把这个规则扩大成“背包数量够升级就禁止兑换”。</p>'
    panel('collection','图鉴与成就',body)

    body=sectiontitle('05 / BP、任务与罐','免费量、付费量和购买资格分开','这三项保留旧稿投放；它们都进入整期预算，不能把存钱罐的50饵算成免费奖励。')
    body+=table(['渠道','现金','整期鱼饵','其他奖励','条件'],[['每日登录','$0','7天共14饵','每日2饵','按7天都登录计算'],['BP免费轨','$0','满级50饵','10小时通用加速','满级2000经验'],['BP付费轨','$9.99','额外275饵','定向辅助×5','购买且达到对应等级'],['存钱罐','$2.99','50饵','1503钻＋100 VIP点道具×15','成功钓20条后可买一次']])
    totals=collections.Counter();rows=[]
    for i,z in enumerate(old['bp'],1):
        for group in ['free','paid']:
            for item,n in z[group].items():totals[(group,item)]+=n
        if i in [1,5,10,15,20]:
            hours=totals[('free','11004')]
            rows.append([i,i*100,int(totals[('free','9201070')]),f'{hours:g}小时',int(totals[('paid','9201070')]),int(totals[('paid','9201071')])])
    body+='<h3>BP累计进度</h3>'+table(['等级','累计经验','免费累计饵','免费累计通用加速','付费额外累计饵','付费额外辅助'],rows)
    body+='<h3>每日经验从哪里来</h3>'+table(['任务来源','每日最多经验','条件'],[['登录及其他任务',290,'登录、集卡、日常、加速等任务完成'],['当日钓鱼1／5／10／20条','10＋50＋100＋200＝360','各档达成后获得'],['每日合计',650,'当日任务全部完成']])
    body+='<p>7天仅其他任务做满可得2030经验，因此期末预算允许满免费BP；这不是首日能领64饵，也不是实际玩家满级率预测。</p>'
    body+='<h3>常规补给</h3>'+table(['礼包','单份现金','鱼饵','辅助','限购'],[[p['id'],f"${p['price']:.2f}",int(p['bait']),int(p['contents'].get('9201071',0)),p['limit']] for p in model['packs'] if 4903077<=p['id']<=4903084])
    panel('bp','BP、任务与罐',body)

    body=sectiontitle('06 / 兑换商店','一份鱼币预算，选择怎么花','先给新卡与互动留出兑换位，再看材料货架。下列单价与限购沿现有稿，本轮只改新卡总数和2800币奖励内容。')
    body+=note('商品币价与限购沿已定稿；美元列为17:18旧奖励下的历史成本，不是50%建议的报价。三目标最终数值待体验评审后定，再重算兑换美元。','decision')
    newrows=[['纪念卡·低价档','320币','3张','960币','保留原低价档'],['纪念卡·高价档','800币','7张','5600币','本轮改为合计10张'],['新皮肤互动道具','2800币','1份，沿旧槽整理','2800币','正式ID/效果由互动内容窗口交付']]
    if exchange:
        for row,amount in zip(newrows,[320,800,2800]):row.extend(cost_pair(amount,exchange))
    body+=table(['新增兑换位','单价','全期限购','全买所需','状态']+(['兑1份：最优期望美元','兑1份：一般期望美元'] if exchange else []),newrows)
    body+=note('<strong>两种预算不要混：</strong>商店10张全买＋互动＝9360币；若图鉴与成就已拿12张，只补缺的8张至满级＋互动＝7760币。英雄皮肤本体只随最高竿/全购获得，不在商店再投同款。','confirmed')
    def itemname(z):
        n=z['x3_name']
        return f"道具{z['x3_item']}（显示名待接入）" if n.startswith(('TXT_','Text_')) else n
    body+='<h3>现有材料及外观货架</h3>'+table(['奖励','每份数量','每份鱼币','全期限购']+(['兑1份：最优期望美元','兑1份：一般期望美元'] if exchange else []),[[itemname(z),z['x3_quantity'],z['x3_price'],z['x3_limit']]+(list(cost_pair(z['x3_price'],exchange)) if exchange else []) for z in model['exchange']])
    if exchange:body+='<p>美元列为零余额独立取得这一份商品所需鱼币的整包现金，已计免费供给。各行不能相加当合购价；详细买法、中位/P90与合购看“兑换要花多少”分页。</p>'
    body+='<h3>兑换池深</h3>'+table(['范围','槽位 / 商品种类','全部兑换所需鱼币'],[['旧店＋本轮新3槽','23槽 / 14种',1147700],['可核美元价的旧货架','15槽',930540],['其中排除外显后的实用材料','14槽 / 7种',923040],['仅金属、传奇书、信物、高级木板','10槽 / 4种',166875]])
    body+='<p>全部有限购。池深是货架容量，不代表每个玩家都需要这些东西。当前超R示例平均41,366币，尚未耗尽上述核心货架。</p>'
    panel('shop','兑换商店',body)

    if exchange:
        costbody=BeautifulSoup(html_section(exchange),'html.parser')
        first=costbody.find('h2')
        if first:first.decompose()
        panel('exchange-cost','兑换要花多少',sectiontitle('06B / 兑换预期美元','换到每档商品，要花多少美元','最优和一般两条路径，先计免费供给，再补付费缺口；给币金额仍按当前三目标候选。')+str(costbody))

    body=sectiontitle('07 / 历史分R预算与ROI','17:18历史整期预算与ROI','以下1000条轨迹/路线沿17:18旧奖励，不是本次50%建议；它们是明确购买路径，不是线上R级平均消费或最低成本攻略。')
    body+=note('历史参考：本页所有币数与ROI未改套50%建议；请看“钓鱼体验曲线”的新逐日模型，待用户定数后再重算最终整期账。','decision')
    body+=table(['路线','明确购买内容','现金'],[['免费','7天登录＋免费BP','$0'],['小R示例','×5竿＋付费BP＋罐','$17.97'],['中R示例','全购竿＋付费BP＋罐＋前4档成就','$99.93'],['大R示例','全购竿＋付费BP＋罐＋6档成就＋1个$99.99补给','$349.90'],['超R示例','同上，$99.99补给共8个，未超限10','$1049.83']])
    body+='<h3>先看实物兑现</h3>'+table(['路线','平均成功鱼数','鱼币中位数〔P10～P90〕','平均总卡数','满20卡样本比例','可兑互动样本比例','皮肤本体'],[[z['path']['name'],f"{z['mean']['catches']:.0f}",f"{z['coin_p10_p50_p90'][1]:.0f}〔{z['coin_p10_p50_p90'][0]:.0f}～{z['coin_p10_p50_p90'][2]:.0f}〕",f"{z['mean']['total_card']:.2f}",f"{z['card20_rate']:.0%}",f"{z['interaction_rate']:.0%}",'有' if z['skin_owned'] else '无'] for z in sim['paths']])
    body+=note('按补卡优先策略，小R/中R路线不能把2800币互动道具也写成必得。大R/超R样本可补满20卡并兑换互动；这不是最低满级成本。')
    body+='<h3>已知材料价值与实付</h3>'+table(['路线','直接材料USD','余币兑材料USD','钓鱼已知合计USD','钓鱼自身ROI下界','条件累充参考USD'],[[z['path']['name'],f"${z['mean']['direct']:.2f}",f"${z['mean']['special_route_material_usd']:.2f}",f"${z['mean']['isolated_known_usd']:.2f}",'不适用' if z['known_roi_fishing_only'] is None else f"{z['known_roi_fishing_only']:.2f}×",f"${z['mean']['key_usd']:.2f}"] for z in sim['paths']])
    body+='<p>直接材料含钻石、VIP点道具、免费BP加速与图鉴信物。卡、皮肤、互动、鱼竿便利和未用辅助缺美元价，均未编估值。每条轨迹的余额先按限购兑换再求均值；已花给卡和互动的币不再计材料，已用饵不再加回收价值。</p>'
    body+=note('<strong>条件累充另列：</strong>采用旧100652/629钥匙模板作参考，尚未核W2实际同窗与白名单，不计入钓鱼自身ROI。<br><strong>历史对齐未核：</strong>缺同模块、同窗口、同渠道范围的历史整期ROI基准，不能判“ROI未投爆已通过”。')
    body+='<h3>替代路线：不补卡和互动，只兑材料</h3>'+table(['路线','鱼币兑换材料的已知美元期望'],[[z['path']['name'],f"${z['mean']['material_route_usd']:.2f}"] for z in sim['paths']])
    body+='<p>这张表是放弃商店卡和互动的另一选择，不能与上面补卡路线相加。所有路线均不保证排行名次，主账未计榜奖。</p>'
    panel('budget','分R预算与ROI',body)

    body=sectiontitle('08 / 榜奖与回收','竞争奖励单列，剩余资产再回收','总榜看累计获得鱼币，兑换不掉排名；日榜看指定鱼最大重量。榜奖不能摊给每个玩家。')
    body+=table(['榜单 / 名次','直接材料已知USD','额外鱼币'],[[z['scope']+' '+str(z['begin'])+'～'+str(z['end']),f"${z['known_usd']:.2f}",int(z['fish_coin'])] for z in old['rank']])
    body+=note('日榜第1名每天10000币，高于“补缺8张卡＋互动”的7760币。若获得榜奖，要加到同一个钱包重新分配，不能把额外币同时兑换与回收。')
    # Keep the current migration table exactly; no new day-target design in a format change.
    daytable=next(t for t in source.find_all('table') if 'DailyTargetMinGram' in t.get_text())
    body+='<h3>单渔场日榜迁移</h3>'+str(daytable)
    body+='<p>沿同鱼种映射迁到保留渔场；第1日目标需6级，第5日需8级，保留原限制，不在本轮版式调整中改目标。</p>'
    body+='<h3>回收口径 · 已定</h3>'+table(['剩余资产','回收所得','计价边界'],[['每1个未用鱼饵','1钻（R2100）','终值$0.002；已用饵不能再算'],['鱼','不发回收奖励','鱼走消耗，断开旧鱼回收奖励链'],['每1鱼币','1冒险阅历','不是旧3分钟加速；已兑换的币不能再回收']])
    panel('rank','榜奖与回收',body)

    body=sectiontitle('09 / 待定与落地','只收剩余金额，不重过整套设计','数值已定、候选金额和程序实施分开记录，避免把展示稿当成游戏已生效。')
    body+=table(['项目','当前结论','下一步'],[['三目标价值分配','基础三条合计／集齐额外各50%；体验页给整数建议','用户先看体验后定最终数；旧17:18数值仅历史'],['成就六档','沿旧HTML候选；总账已纳入','最终联合数值收口时保留此候选边界'],['互动道具','2800鱼币投放位已定','互动内容窗口交正式ID和效果'],['现有节日累充','用户已允许接入','98/leader核W2同窗AO和白名单'],['历史ROI基准','同口径基准缺失','补证前不报整案已通过']])
    body+='<h3>交给98的程序差异</h3><ol>'+''.join('<li>'+s+'</li>' for s in [
        '按本轮品质给目标奖励；第一/第二条同奖，第三条显示小奖＋额外完成奖。',
        '推进目标的每种1条不再出售；一批余鱼正常卖。鱼币与累计分只乘一次最高竿倍率。',
        '纪念卡满级后服务端禁止兑换，客户端同步；商店上限10张，不擅自改成背包够升级即禁止。',
        '皮肤占位替换为真道具；2800币接互动内容窗口正式道具。',
        '单渔场、10档图鉴、六档成就门槛、日榜鱼与重量同步；旧奖励不并发。',
        '失败扣饵与回收双链核实；累充和全购不重复计充值。',
    ])+'</ol>'
    body+=note('本窗未改TSV、未导表、未提交或部署。98实施后，在本人WT跑官方本地导表并反查导出结果；编译、配置、游戏表现分别验收。')
    panel('pending','待定与落地',body)

    for h in source.find_all('h1'):h.decompose()
    body=sectiontitle('10 / 字段与来源','给配置窗口的完整逐字段表','这里保留工程字段、旧值、正式值/候选值和依据。前面各页供看数值，这一页供98逐项落配置。')
    body+='<details><summary>展开完整字段表与计算边界</summary>'+str(source)+'</details>'
    body+='<h3>版式参考与数值指纹</h3><p>版式参考星璃老虎机《数值配置_v1说明.html》：深蓝金色页头、纸色背景、模块分页、预算先行。本轮只改变信息组织和样式，不改数值JSON或确认状态。</p>'
    digest=hashlib.sha256(simpath.read_bytes()).hexdigest()
    body+='<p class="sub">本页试算源SHA256：<code>'+digest+'</code>。完整数值MD、确认记录、精算和字段冻结摘录均保存在本案同目录。</p>'
    panel('fields','字段与来源',body)

    css=r'''
:root{--ink:#172b3c;--paper:#f5f1e8;--panel:#fffdf8;--gold:#bd944e;--line:#ddd3c4;--muted:#586c78}
*{box-sizing:border-box}html{color-scheme:light}body{margin:0;background:var(--paper);color:var(--ink);font:16px/1.8 "Microsoft YaHei","PingFang SC",sans-serif}
header{padding:42px max(24px,calc((100vw - 1320px)/2)) 34px;background:var(--ink);color:#fff9ed;border-bottom:6px solid var(--gold)}
.eyebrow{font:14px Georgia,serif;letter-spacing:2.5px;color:#e2bf83}h1{font:500 clamp(32px,4vw,48px)/1.3 "SimSun",serif;margin:15px 0 18px;max-width:1000px}
header p{max-width:1050px;color:#dae1e3}header strong{color:#efd09c}.stamp{display:inline-block;padding:5px 12px;border:1px solid #80909a;color:#edce98;font-size:14px}
.header-metrics{display:grid;grid-template-columns:repeat(3,1fr);max-width:1120px;border-top:1px solid #657681;margin-top:24px;gap:25px}
.header-metrics div{padding:17px 0 0}.header-metrics b{display:block;color:#edce98;font:32px/1.3 Georgia,serif}.header-metrics span{font-size:15px;color:#d5dfe3}
.content{max-width:1370px;padding:0 24px 48px;margin:auto}.tabs{position:sticky;top:0;z-index:5;background:#f5f1e8f5;display:flex;gap:4px;padding:14px 0;border-bottom:1px solid #cfc3ad;overflow-x:auto;scrollbar-width:thin}
.tabs button{white-space:nowrap;border:0;background:transparent;padding:11px 14px;color:#365164;cursor:pointer;font:15px/1.5 "Microsoft YaHei",sans-serif;min-height:44px;border-radius:2px}
.tabs button[aria-selected=true]{background:var(--ink);color:#fff9ed;box-shadow:inset 0 -3px var(--gold)}button:focus-visible,select:focus-visible,summary:focus-visible{outline:3px solid #bb7d25;outline-offset:3px}
article{margin-top:24px;background:var(--panel);padding:30px 32px;border:1px solid #e0d5c2;min-width:0}article[hidden]{display:none}
.section-label{font-size:14px;letter-spacing:1px;color:#82622f;margin-bottom:9px}h2{font:500 30px/1.45 "SimSun",serif;margin:0 0 18px;color:var(--ink)}h3{font-size:21px;margin:30px 0 12px;color:#785a29}
p{margin:16px 0;overflow-wrap:anywhere}.lead{font-size:17px;color:#4d626c;margin-top:0}.sub,small{font-size:14px;color:var(--muted)}strong{color:#8b3b20}
.note,.decision,.confirmed{padding:17px 21px;background:#f0ede4;border-left:4px solid #b89761;margin:23px 0;overflow-wrap:anywhere}.decision{background:#fff2d8;border-left-color:#b47b2b}.confirmed{background:#edf2ea;border-left-color:#778a65}
.summary-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:0;border:1px solid var(--line);margin:25px 0}.summary{padding:20px;border-right:1px solid var(--line)}.summary:last-child{border:0}.summary>span{font-size:14px;color:#68756e}.summary strong{display:block;margin-top:8px;color:var(--ink);font-size:21px}.summary p{font-size:15px;margin-bottom:0}
.controls{display:flex;gap:16px;flex-wrap:wrap;align-items:center;margin:20px 0}select{padding:10px 14px;border:1px solid #a6aaa1;background:white;color:var(--ink);font:16px "Microsoft YaHei",sans-serif;min-height:44px;max-width:100%}
.metric-grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));border:1px solid var(--line)}.metric{padding:19px 17px;border-right:1px solid var(--line);min-width:0}.metric:last-child{border:0}.metric>span{display:block;font-size:14px;color:var(--muted)}.metric strong{display:block;font:30px/1.6 Georgia,serif;color:var(--ink)}.metric small{display:block;overflow-wrap:anywhere}.result-line{padding:15px 19px;background:#e8eee8;color:#2d4e42}
.table-wrap{max-width:100%;overflow:auto;margin:22px 0;border:1px solid var(--line)}table{border-collapse:collapse;width:100%;font-size:15px;line-height:1.7;min-width:650px}th{background:#e9e3d6;text-align:left;color:#263c4d;padding:12px 14px;vertical-align:top;font-weight:600}td{padding:12px 14px;border-top:1px solid #e5ddcf;vertical-align:top;overflow-wrap:anywhere;max-width:380px}tbody tr:nth-child(even){background:#f8f5ee}
.flow{display:flex;gap:18px;align-items:center;padding:24px;background:#eae5d9;margin:25px 0}.flow>div{flex:1}.flow b,.flow span{display:block}.flow span{font-size:14px;margin-top:7px}.flow i,.supply i{font-style:normal;color:#9d7b43}.supply{display:flex;align-items:center;gap:20px;background:#172b3c;padding:24px;color:#f7f1e7}.supply b{font:32px Georgia,serif;color:#ebc88d;display:block}.supply span{font-size:14px}
details{margin-top:20px}summary{cursor:pointer;background:#e9e3d6;padding:16px 18px;font-weight:600}details[open]>summary{margin-bottom:22px}code{font:14px/1.7 Consolas,monospace;overflow-wrap:anywhere}li{margin:11px 0;overflow-wrap:anywhere}footer{color:#67746f;font-size:14px;padding:23px 0;border-top:1px solid var(--line);margin-top:28px}.print{float:right;background:none;border:1px solid var(--gold);color:#edce98;padding:9px 14px;cursor:pointer;font:14px "Microsoft YaHei",sans-serif}
@media(max-width:900px){.summary-grid{grid-template-columns:1fr}.summary{border-right:0;border-bottom:1px solid var(--line)}.metric-grid{grid-template-columns:repeat(2,minmax(0,1fr))}.metric:nth-child(2){border-right:0}.metric:nth-child(-n+2){border-bottom:1px solid var(--line)}}
@media(max-width:640px){header{padding:28px 20px}h1{font-size:31px}.content{padding:0 12px 30px}.header-metrics{gap:12px}.header-metrics b{font-size:25px}.header-metrics span{font-size:14px}.tabs{padding:10px 0}.tabs button{padding:10px 12px;font-size:14px}article{padding:22px 17px;margin-top:15px}h2{font-size:26px}.lead{font-size:16px}.metric{padding:15px 12px}.metric strong{font-size:26px}.flow{display:block;padding:19px}.flow>div{padding:9px 0}.flow i{display:block}.supply{gap:10px;flex-wrap:wrap}.supply b{font-size:27px}.note,.decision,.confirmed{padding:15px 17px}.print{display:none}table{min-width:680px}}
@media print{header{background:white;color:var(--ink);padding:0}header p,header strong,.header-metrics b,.header-metrics span,.stamp{color:var(--ink)}.tabs,.print,.controls{display:none}article[hidden]{display:block!important}article{break-before:page;border:0;padding:10px 0}article:first-of-type{break-before:auto}.content{padding:0;max-width:none}.table-wrap{overflow:visible}table{min-width:0;font-size:11px}td,th{padding:6px}.supply{background:white;color:var(--ink)}.supply b{color:var(--ink)}details>*{display:block!important}}
'''
    buttons=''.join(f'<button type="button" role="tab" id="tab-{key}" aria-controls="panel-{key}" aria-selected="{str(i==0).lower()}" tabindex="{0 if i==0 else -1}">{label}</button>' for i,(key,label,_) in enumerate(panels))
    articles=[]
    for i,(key,label,body) in enumerate(panels):
        s=BeautifulSoup(body,'html.parser')
        for t in s.find_all('table'):
            if not t.parent or 'table-wrap' not in t.parent.get('class',[]):t.wrap(s.new_tag('div',attrs={'class':'table-wrap'}))
        articles.append(f'<article role="tabpanel" id="panel-{key}" aria-labelledby="tab-{key}"'+(' hidden' if i else '')+'>'+str(s)+'</article>')
    js=r'''
const tabs=[...document.querySelectorAll('[role=tab]')];
const panels=[...document.querySelectorAll('[role=tabpanel]')];
function showPanel(index,focus=false,scroll=false){
 tabs.forEach((tab,i)=>{tab.setAttribute('aria-selected',String(index===i));tab.tabIndex=index===i?0:-1;panels[i].hidden=index!==i;});
 if(focus)tabs[index].focus();
 history.replaceState(null,'','#'+panels[index].id.slice(6));
 if(scroll)document.querySelector('.tabs').scrollIntoView({block:'start'});
}
tabs.forEach((tab,index)=>{
 tab.addEventListener('click',()=>showPanel(index,false,true));
 tab.addEventListener('keydown',event=>{
  let next=index;
  if(event.key==='ArrowRight')next=(index+1)%tabs.length;
  else if(event.key==='ArrowLeft')next=(index+tabs.length-1)%tabs.length;
  else if(event.key==='Home')next=0;
  else if(event.key==='End')next=tabs.length-1;
  else return;
  event.preventDefault();showPanel(next,true);
 });
});
const initial=tabs.findIndex(tab=>tab.id==='tab-'+location.hash.slice(1));
const defaultIndex=tabs.findIndex(tab=>tab.id==='tab-values');
showPanel(initial<0?Math.max(0,defaultIndex):initial);
window.addEventListener('hashchange',()=>{const i=tabs.findIndex(tab=>tab.id==='tab-'+location.hash.slice(1));if(i>=0)showPanel(i);});
const data=JSON.parse(document.querySelector('#fishing-scenario-data').textContent);
function displayScenario(){
 const z=data.paths[Number(document.querySelector('#scenario').value)];
 document.querySelector('#metric-cash').textContent='$'+z.cash_usd.toFixed(2);
 document.querySelector('#metric-coins').textContent=z.coin_p10_p50_p90[1].toLocaleString('en-US',{maximumFractionDigits:0})+'币';
 document.querySelector('#metric-range').textContent='P10～P90：'+z.coin_p10_p50_p90[0].toFixed(0)+'～'+z.coin_p10_p50_p90[2].toFixed(0)+'币';
 document.querySelector('#metric-card').textContent=z.mean.total_card.toFixed(2)+'张';
 document.querySelector('#metric-interaction').textContent=(z.interaction_rate*100).toFixed(0)+'%';
 const roi=z.known_roi_fishing_only===null?'免费路径不计算ROI':('钓鱼已知材料ROI下界 '+z.known_roi_fishing_only.toFixed(2)+'×');
 document.querySelector('#scenario-result').textContent='皮肤本体：'+(z.skin_owned?'随全购获得':'不含')+'；'+roi+'。不含榜奖，条件累充另列；卡、皮肤与互动未编美元价。';
}
document.querySelector('#scenario').addEventListener('change',displayScenario);displayScenario();
document.querySelector('#print-report').addEventListener('click',()=>window.print());
let printedDetails=[];
window.addEventListener('beforeprint',()=>{printedDetails=[...document.querySelectorAll('details')].map(x=>[x,x.open]);printedDetails.forEach(([x])=>x.open=true);});
window.addEventListener('afterprint',()=>printedDetails.forEach(([x,open])=>x.open=open));
'''
    period_path=out/'三目标白话/同预算整期对比.json'
    period=json.loads(period_path.read_text(encoding='utf-8')) if period_path.exists() else None
    embedded=json.dumps({'paths':sim['paths'],'source_sha256':digest,'target_period':period},ensure_ascii=False).replace('</',r'<\/')
    exchange_script=('<script id="fishing-exchange-data" type="application/json">'+json.dumps(exchange,ensure_ascii=False).replace('</',r'<\/')+'</script>') if exchange else ''
    exchange_script+='<script id="fishing-experience-data" type="application/json">'+json.dumps(experience,ensure_ascii=False).replace('</',r'<\/')+'</script>'
    exchange_script+='<script id="fishing-token-values-data" type="application/json">'+json.dumps(token_values,ensure_ascii=False).replace('</',r'<\/')+'</script>'
    output='<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>钓鱼大师 · 整体数值收口</title><style>'+css+'</style></head><body>'
    output+='<header><button class="print" id="print-report" type="button">打印全部数值</button><div class="eyebrow">X3 / BLACK FRIDAY / FISHING</div><h1>钓鱼大师<br>先看整期拿到什么，再逐项收口</h1><div class="stamp">统一代币价值 · 再看体验 · 三目标数量待评审</div><p>鱼竿卖效率与皮肤，图鉴和成就投纪念卡，鱼币承接补卡、互动和材料。把免费、付费、兑换与回收放在同一张账里看。</p><div class="header-metrics"><div><b>$49.99</b><span>最高竿 / 一键全购</span></div><div><b>20张</b><span>纪念卡满级，供给上限22张</span></div><div><b>2800币</b><span>新制作的皮肤互动道具</span></div></div></header>'
    output+='<main class="content"><nav class="tabs" role="tablist" aria-label="钓鱼数值模块">'+buttons+'</nav>'+''.join(articles)+'<footer>当前数值收口稿 · 版式参考星璃老虎机数值说明 · 数据与字段明细保留在最后一页。三目标具体数量待体验评审，旧17:18试算仅历史参考；尚未改游戏配置。</footer></main>'
    output+='<script id="fishing-scenario-data" type="application/json">'+embedded+'</script>'+exchange_script+'<script>'+js+'</script></body></html>'
    target=ROOT/'正式值_给98_20261109.html';target.write_text(output,encoding='utf-8')
    meta={'format_reference':'星璃老虎机/数值配置_v1_1502/数值配置_v1说明.html','panels':[k for k,_,_ in panels],
        'scenario_sha256':digest,'fields_md_sha256':hashlib.sha256((ROOT/'正式值_给98_20261109.md').read_bytes()).hexdigest(),
        'html_sha256':hashlib.sha256(target.read_bytes()).hexdigest(),'original_scenarios_recomputed':False,'exchange_cost_section':exchange is not None,'token_values_section':True}
    (out/'分页格式_生成记录.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(meta,ensure_ascii=False))

if __name__=='__main__':
    from render_slot_style_fishing import main
    main()
