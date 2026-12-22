"""同一份原始证据同时生成摸底MD与单文件HTML；不定新方案。"""
import collections,datetime,html,json,math
from pathlib import Path
from research import ROOT,save,table
from calculate import x3,p2,rewards,J

M=json.loads((ROOT/'evidence/model.json').read_text(encoding='utf-8'))
MAN=json.loads((ROOT/'evidence/source_manifest.json').read_text(encoding='utf-8'))
PER=['春节','深海'];RS=['1超R','2大R','3中R','4小R','5免费']
RN={'1超R':'超R','2大R':'大R','3中R':'中R','4小R':'小R','5免费':'节前零付费'}
WIN={'春节':'2026-01-20～01-27','深海':'2026-06-24～07-01'}
sku=J('reused_sku');rod=J('reused_rod');flow=J('flow');models=J('player_model');ret=J('event_retention');bases=J('base');rbase=J('r_base');ei=J('exchange_items')
def one(rows,**q):
    found=[r for r in rows if all(r.get(k)==v for k,v in q.items())]
    assert len(found)==1,(q,len(found))
    return found[0]
tot={p:one(sku,p=p,r='ALL',tpl='ALL') for p in PER}
bm={p:one(bases,p=p,scope='全观察部署服',family='ALL') for p in PER}
pm={p:one(models,p=p,r='ALL') for p in PER}
FAM={str(2013450000+n):('等级礼包' if n<=60 else '鱼竿' if n<=65 else '鱼饵补给' if n<=71 else '随机礼包' if n<=74 else 'BP') for n in range(53,76)}
def num(v,d=0):return f'{v:,.{d}f}'
def usd(v):return '$'+num(v,2)
def pct(v):return num(100*v,1)+'%'
def ratio(a,b):return a/b if b else 0
def metric(rev,buyers,den):return [usd(rev),num(buyers),pct(ratio(buyers,den)),usd(ratio(rev,den)),usd(ratio(rev,buyers))]
sections=[]
def section(key,title,intro):
    s={'key':key,'title':title,'intro':intro,'blocks':[]};sections.append(s);return s
def paragraph(s,text):s['blocks'].append({'type':'p','text':text})
def tab(s,headers,rows,note='',title=''):
    s['blocks'].append({'type':'table','headers':headers,'rows':rows,'note':note,'title':title})
def chart(s,title,rows,maxval=None,unit=''):
    s['blocks'].append({'type':'chart','title':title,'rows':rows,'max':maxval or max(x[1] for x in rows),'unit':unit})

s=section('start','先看结论：先校准鱼币预算，再讨论每档奖励',
 '这份摸底回答三件事：P2钓鱼靠谁付费、玩家一期能获得什么、X3改版会改变哪些数值约束。范围已按交接稿锁定：只摸底，不提出新定价、不改配置。')
paragraph(s,'P2两期钓鱼直接SKU收入分别为 '+usd(tot['春节']['rev'])+' / '+usd(tot['深海']['rev'])+'。鱼竿分别占28.0% / 24.2%，其余收入主要来自等级礼包、鱼饵补给、BP和随机礼包。')
paragraph(s,'X3旧配置的鱼种、等级、掉落池、鱼竿、BP鱼饵投放基本沿用P2；主要差别在兑换奖励替换和每日登录额外2饵。新方向把「排行分」变成可花的鱼币，但旧Point每饵期望只有2.2～3.125，旧交单实际每耗一饵却产生约20～21币，不能直接保留旧商店价格当作等价换算。')
paragraph(s,'P2节前零付费层玩家的钓鱼条数中位数仅64～65，所得鱼币中位数约600；10万币是头部档。普通玩家体验和10万币大奖必须分别定目标，不能用全体平均产币倒推免费玩家预算。')
paragraph(s,'X3无线上数据。本报告的X3结论均为提交 '+MAN['ref'][:12]+' 的配置/代码分析；没有验证正在开发的新机制。P2当前表用于结构对照，不冒充两期历史版本冻结。')

s=section('scope','口径：复用历史收入，补查参与与收支',
 '营收、参与和兑换均使用春节 '+WIN['春节']+'、深海 '+WIN['深海']+' 两窗；服段分别为实际观察到消耗鱼饵的147 / 143服。')
tab(s,['项目','本轮口径'],[
 ['收入','v1041.ods_user_order；成功单pay_status=1；sum(pay_price)，美元标价流水；不汇总本地币actual_charge，不等同扣费渠道净到账。'],
 ['SKU范围','明确23个模板2013450053～2013450075，逐一映射名字与功能；复用已有sku/rod/daily/源SQL，不重跑鱼竿营收。'],
 ['参与者','鱼饵11112833，change_type=2，reason=fishing_drop；每期按user_id去重；条数=实际消耗鱼饵数，非点击次数。'],
 ['付费玩家付费率 / ARPU','钓鱼SKU买家数或收入 ÷ 同窗、同观察服的全部游戏买家。春节N=4,637；深海N=4,066。'],
 ['参与者购买比例','钓鱼买家÷钓鱼参与者，单独标注，不能与上面的付费玩家付费率混用。买过SKU但没钓的3个人单列差额。'],
 ['R级','沿用已有调研：节前30天全游戏付费≥1000 / 200 / 50 / >0 / 0美元。是自定义消费分层，不是官方R标签；零付费层也可能在活动中首充。'],
 ['行为留存','以北京时间08:00分行为日D0～D6，首日钓鱼人群固定为分母；结束边界D7流水单列，不能当作完整第8天。'],
 ['统计限制','未拉同窗登录DAU，不能报告全体活跃参与率；P2历史渠道捆绑SKU未穷尽归因，23SKU为直接口径；跨期不同服段不能直接归因设计优劣。']
],title='所有分母与时间边界')
paragraph(s,'新鲜时间核验：首笔鱼饵消耗为01-20 08:01 / 06-24 08:01，末笔为01-27 08:00 / 07-01 08:00。因此横跨8个北京日历日期，主行为窗口约7天。结束边界仍有约2.67万饵结算，保留在总量中，不作为完整日留存。分位数用Trino approx_percentile，为近似值。')

s=section('revenue','营收：这是一条由中高付费玩家撑起的货架',
 '窗口：春节 '+WIN['春节']+' / 深海 '+WIN['深海']+'；各期147 / 143观察服；收入限钓鱼23个直接SKU。')
tab(s,['期次','收入USD','买家','付费玩家付费率','付费玩家ARPU','ARPPU','参与者','参与者购买比例'],[
 [p,*metric(tot[p]['rev'],tot[p]['buyers'],bm[p]['buyers']),num(pm[p]['users']),pct(tot[p]['buyers']/pm[p]['users'])] for p in PER
],note='分母：付费玩家付费率、付费玩家ARPU使用同窗全部游戏买家，春节N=4,637，深海N=4,066。参与者购买比例用12,270 / 9,622；其中2 / 1名买家没有消耗鱼饵，所以该列是近似货架渗透比例。')
for p in PER:
    b=bm[p]
    rows=[]
    for f in ['等级礼包','鱼竿','鱼饵补给','随机礼包','BP']:
        r=one(bases,p=p,scope='全观察部署服',family=f)
        rows.append([f,*metric(r['revenue'],r['buyers'],b['buyers']),pct(r['revenue']/tot[p]['rev'])])
    tab(s,['SKU族','收入USD','买家','付费玩家付费率','付费玩家ARPU','ARPPU','收入占比'],rows,
        note=f'分母：{p}{WIN[p]}，全部游戏买家N={num(b["buyers"])}；各SKU族买家可重叠，不能相加。',title=p+'：分SKU族')
chart(s,'结论：鱼竿约占四分之一，其余付费不能漏算。',
 [(p+' · '+f,one(bases,p=p,scope='全观察部署服',family=f)['revenue']) for p in PER for f in ['等级礼包','鱼竿','鱼饵补给','随机礼包','BP']],unit=' USD')
for p in PER:
    rows=[]
    for r in RS:
        a=one(sku,p=p,r=r,tpl='ALL');den=one(rbase,p=p,r=r)['all_game_payers']
        rows.append([RN[r],*metric(a['rev'],a['buyers'],den),pct(a['rev']/tot[p]['rev']),num(a['part']),num(den)])
    tab(s,['节前30天分层','收入USD','买家','付费玩家付费率','付费玩家ARPU','ARPPU','收入占比','参与者','分层分母N'],rows,
        note='分母：'+p+WIN[p]+'，同观察服、同R层全部游戏买家（各行N列）；活动期收入仍仅钓鱼23SKU。节前零付费不等于本期全程免费。',title=p+'：R级收入与触达')
paragraph(s,'春节 / 深海，超R层贡献约65.5% / 71.3%的钓鱼直接收入。六级竿参与者分别120 / 119人，收入集中度沿用已有调研；最高竿是购买后的分组，不能据此证明买竿导致花费增加。')
tab(s,['共同服段稳健性','收入USD','买家','付费玩家付费率','付费玩家ARPU','ARPPU','同窗全部游戏买家N'],[
 [p,*metric((r:=one(bases,p=p,scope='共同部署服',family='ALL'))['fishing_revenue'],r['fishing_buyers'],r['buyers']),num(r['buyers'])] for p in PER
],note='分母：同一批两期都观察到钓鱼的服，春节/深海各自全部游戏买家N=2,858 / 599。此表两期服白名单固定，但生命周期、人群规模差异仍大；只作敏感性核验，不能据总收入增减判断钓鱼设计变好/变差。')

s=section('activity','参与与留存：首日人群到末日仍在钓约21%～28%',
 '窗口：同上两期；147 / 143观察服；只统计确实耗饵的行为，不把曝光、登录或领BP奖励算成钓鱼参与。')
tab(s,['期次','累计参与者','消耗鱼饵','人均条数','条数P50','条数P90','人均北京日历活跃天'],[
 [p,num(pm[p]['users']),num(pm[p]['bait']),num(pm[p]['bait_avg'],1),num(pm[p]['bait_p50']),num(pm[p]['bait_p90']),num(pm[p]['days_avg'],2)] for p in PER
],note='分母为各期实际钓鱼参与者N=12,270 / 9,622。活跃天数来自原日历日聚合，不能与下面08点行为日直接相加。')
rows=[]
for d in range(7):
    a=one(ret,p='春节',day=d);b=one(ret,p='深海',day=d)
    rows.append(['D'+str(d),num(a['users']),num(a['bait']),pct(a['d0_returners']/a['d0_cohort']),num(b['users']),num(b['bait']),pct(b['d0_returners']/b['d0_cohort'])])
tab(s,['08点行为日','春节钓鱼人数','春节耗饵','春节D0 cohort仍钓','深海钓鱼人数','深海耗饵','深海D0 cohort仍钓'],rows,
    note='留存分母固定：春节D0钓鱼N=7,142；深海N=5,664。D6为原首日参与者在第7个完整行为日仍钓比例，不是全游戏登录留存。')
chart(s,'结论：首日钓鱼人群的持续参与随活动推进下滑；这里只描述行为，不推断流失原因。',
 [(p+' D'+str(d),100*one(ret,p=p,day=d)['d0_returners']/one(ret,p=p,day=d)['d0_cohort']) for p in PER for d in [1,3,6]],maxval=100,unit='%')

s=section('fish','鱼种与每饵期望：旧Point很低，重量不影响总榜积分',
 '配置范围：P2当前2177/2124表＋10-29的2121快照；X3 '+MAN['ref'][:12]+'。历史真实捕获权重没有用当前表反推为已发生事实。')
tab(s,['品质','鱼种数（两场合计）','每条Point','首次返饵/种','重量规则'],[
 [str(q),sum(f['quality']==q for f in M['fish']),next(f['point'] for f in M['fish'] if f['quality']==q),
  next(f['bait'] for f in M['fish'] if f['quality']==q),'各鱼Min～Max区间内随机；见64鱼附表'] for q in range(1,5)
],note='64鱼品质/Point/重量/首次返饵逐条核对：0差异。首次返饵全部激活的理论总量392，但要钓到并领取；不是开局送392。')
tab(s,['等级','累计条数门槛','每场可抽鱼种','稀有Q1','史诗Q2','传说Q3','非凡Q4','每饵Point期望'],[
 [r['level'],num(r['threshold']),r['fish_count'],*[pct(r['quality_probability'][str(q)]) for q in range(1,5)],num(r['point_per_bait'],4)]
 for r in M['pool_model'] if r['farm']==21760001
],note='两渔场同级品质概率及Point期望相同；16个池共288个候选行逐条比对P2源池，0差异。每饵消耗1，批量钓N条消耗N饵，不是倍率免费送鱼。')
paragraph(s,'公式：E(Point/饵)=Σ(鱼种权重×条数×Point)/总权重；批次排行增量=floor(本批Point总和×(1+鱼竿积分加成))。重量只影响记录/重量日榜，不乘进总榜Point。定向卡可替换一批的第一条鱼，因此以上为不使用定向道具的基础随机期望。')
tab(s,['条件条数','当前鱼等级','每场解锁上限','原始Point期望','六级旧竿×2参考'],[
 [r['bait'],max(z['level'] for z in M['pool_model'] if z['farm']==r['farm'] and z['threshold']<=r['bait']),r['max_unlocked_per_farm'],num(r['expected_base_points'],1),num(r['rod6_expected_points'],1)]
 for r in M['scenarios'] if r['farm']==21760001
],note='条件模型：从等级1开始，每条鱼后升级；固定一个渔场、不含定向卡/返饵再投入/批次跨等级冻结，原始Point不含每次整数取整。六级旧竿列是全程已有该竿的对照情景，不代表免费玩家实际能持有。')
paragraph(s,'全榜上榜门槛仍是1,000分。无竿加成、无定向的单条逐级期望约413饵才到；六级旧竿约215饵。它远高于普通层64～100饵中位数，因此不能把「参与钓鱼」等同于「能上总榜」。目标奖励合并后达标人数需重算。')

s=section('bait','鱼饵供给：免费量、BP与付费量必须拆开',
 '历史流向：春节 '+WIN['春节']+' / 深海 '+WIN['深海']+'，各自全观察服；配置：P2源表与X3固定提交。')
source_rows=[]
groups=[('图鉴首次激活',['actv_fishing_ill_active_rewards']),('BP领奖（混合免费/付费）',['battle_pass_rewards']),
        ('直购到账（含TOKEN等渠道）',['iap_pack','inner_iap_pack']),('预购链领取（不是自动免费）',['activity_package']),
        ('开箱/开箱补发（来源待再穿透）',['open_gachabox','gacha_box_lost_reward']),('道具使用（不能单凭reason判免费）',['item_use']),('邮件补发',['mail_event_reissue'])]
for title,rs in groups:
    row=[title]
    for p in PER:
        vals=[r for r in flow if r['p']==p and r['asset_id']=='11112833' and r['change_type']=='1' and r['reason_id'] in rs]
        q=sum(r['qty'] for r in vals);row += [num(q),num(q/pm[p]['users'],1)]
    source_rows.append(row)
tab(s,['鱼饵到账入口','春节总量','摊到参与者人均','深海总量','摊到参与者人均'],source_rows,
    note='“摊到参与者人均”是全服该来源总量÷实际钓鱼参与者，不是领取者人均；BP有未钓者领取，人数不能混作参与。入口有混合付费/免费，未强行二分。所有获得总量与消费、回收可以不同，不能以差额当余额快照。')
tab(s,['固定供给项','P2','X3旧配置','能否直接当免费上限'],[
 ['每日登录','30 BP经验，无直给鱼饵','30 BP经验＋2饵/日','X3新增2/日；按7天14饵，实际领取另算'],
 ['每日全部10任务','650 BP经验','650 BP经验','需完成相应行为/领取；不是每天自动650'],
 ['BP满级','20级，累计2,000经验','相同','2000/650：理论最快第4个任务日；不等于实际满级率'],
 ['BP免费轨','50饵＋10个1h通用加速','相同','必须达到对应等级；50不是每天50'],
 ['BP付费轨','$9.99，额外275饵＋5助力','$9.99，相同数量','不是免费；50免费＋275付费合计325'],
 ['首次图鉴','每种3/5/10/20饵，两场理论392','相同','高阶鱼要升级、首次领取，不能按392无条件发'],
 ['存钱罐','每条鱼+2，40满','相同；$2.99购50饵','钓20条触发后仍须付费，不算免费'],
 ['补给复购','071为单日可重复10次的高价补给','4903081 $99.99→500饵，每日10次','7完整UTC日理论35,000饵/$6,999.30；需每天有货且买满'],
],note='X3每日重置范围经服务端Bindings.cs验证：4903077～4903084均按UTC日建实例/计数；其余每日限1，081每日限10。杆/等级/存钱罐/BP按期，不能把“限购10”误读成整期仅10。P2历史限购周期以实际活动与旧调研为参考，未拉各期购买资格的版本冻结。')

s=section('coin','鱼币与兑换：中位数约800币，平均数被头部拉高',
 '窗口：春节 '+WIN['春节']+' / 深海 '+WIN['深海']+'；各自147 / 143观察服。币11112840；订单入口fishing_trade，兑换入口activity_exchange。')
coin_rows=[]
for p in PER:
    def fq(t,rs):return sum(r['qty'] for r in flow if r['p']==p and r['asset_id']=='11112840' and r['change_type']==t and r['reason_id'] in rs)
    incoming=fq('1',['fishing_trade','mail_event_rank','mail_ark']);trade=fq('1',['fishing_trade']);out=fq('2',['activity_exchange']);rec=fq('2',['item_recycle'])
    coin_rows.append([p,num(trade),num(incoming-trade),num(out),num(rec),pct(out/incoming),num(trade/pm[p]['bait'],2),num(pm[p]['coin_avg'],1),num(pm[p]['coin_p50'])])
tab(s,['期次','交单产币','排行/其他产币','兑换耗币','回收耗币','兑换/获得','交单币/耗饵','参与者人均所得','所得P50'],coin_rows,
    note='兑换/获得是窗口流量比，不能叫最终余额沉淀率；异步到账/旧存量/非活跃等均可能影响。回收按流水单列，不拿获得减消费代替余额快照。')
for p in PER:
    rows=[]
    for r in RS:
        a=one(models,p=p,r=r)
        rows.append([RN[r],num(a['users']),num(a['bait_p50']),num(a['coin_p50']),num(a['coin_avg'],1),num(a['coin_p90']),
            num(a['exchangers']),pct(a['exchangers']/a['users']),num(a['fish_level8_users']),num(a['coin_100k_users'])])
    tab(s,['节前30天层','人数','条数P50','所得币P50','所得币人均','所得币P90','兑换人数','兑换参与比','≥1320条人数','获得≥10万币人数'],rows,
        note='分母：'+p+WIN[p]+'该层真实钓鱼参与者。R层鱼币含排行邮件；数量不是未花余额。P50/P90为近似分位数，均值和中位数不代表同一个具体玩家。',title=p+'：一期预算分层')
tab(s,['订单品质','命中0～1条','命中2条期望','命中3条期望','最多一次基础币'],[
 [q,num(next(x['expected_coin'] for x in M['orders'] if x['quality']==q and x['matches']==0),2),
  num(next(x['expected_coin'] for x in M['orders'] if x['quality']==q and x['matches']==2),2),
  num(next(x['expected_coin'] for x in M['orders'] if x['quality']==q and x['matches']==3),2),100*2**(q-1)] for q in [1,2,3]
],note='每单扣3条鱼；按订单品质与命中数抽奖励，再加鱼竿加成。12条X3 REWARD_POOL对照P2的9个源池，候选数量/权重一致。期望按真实权重和归一化，权重不强行当百分数。')
chart(s,'结论：只有约0.5%的参与者实际兑换了春节10万币主城，不能按“人均够不够”评价大奖。',
 [('春节获得≥10万币',100*pm['春节']['coin_100k_users']/pm['春节']['users']),('深海获得≥10万币',100*pm['深海']['coin_100k_users']/pm['深海']['users']),
  ('春节兑主城',100*66/pm['春节']['users']),('深海兑原主城',100*18/pm['深海']['users'])],maxval=1,unit='%')
# Exchange quantity fingerprint: P2 reason_sub only activity ID, so recover by gained asset, not pretend slot ID exists.
ex_rows=[]
for e in M['exchange']:
    row=[e['p2_id'],e['p2_comment'],num(e['p2_price']),e['p2_limit']]
    for p in PER:
        matches=[r for r in ei if r['p']==p and r['change_type']=='1' and r['asset_id']==str(e['p2_item'])]
        if matches:
            quantity=sum(r['qty'] for r in matches)/e['p2_quantity']
            # Each source reward is unique in these slots; one gain quantity per asset was verified.
            users=max(r['users'] for r in matches)
            row += [num(quantity),num(users),num(quantity*e['p2_price'])]
        else:row += ['0（本窗无该奖流水）','0','0']
    ex_rows.append(row)
tab(s,['P2兑换ID','原奖品','价格币','限购','春节份数','春节人数','春节耗币','深海份数','深海人数','深海耗币'],ex_rows,
    note='先查完整20位配置，再按兑换获得的奖品asset_id还原份数；P2 reason_sub_id只有活动21127700，不能套X3“活动_兑换位”格式。部分深海新增位春节未投放；0表示本窗无该奖品兑换流水，不表示该档曝光后无人选择。兑换逐位推算耗币应与币消耗总额对账。')

s=section('compare','X3现状：主数值没重定，兑换内容已经换了',
 '固定基线：origin/dev_festival '+MAN['ref']+'；P2源表、现成历史快照和代码三方交叉。X3未上线，没有实际收入、参与或兑换表现。')
tab(s,['模块','P2基线','X3固定提交现状','本轮判断'],[
 ['鱼种 / Point / 重量','两场64鱼，Point 2/4/10/50','64鱼逐条一致，首次返饵一致','继承原模型'],
 ['鱼等级 / 概率','0/20/70/170/320/520/820/1320条','16等级行、288候选一致','继承原模型'],
 ['旧鱼竿五权益','6级、5付费档，总价$114.95','6行五参数逐项一致','新三档尚未计入本现状快照'],
 ['旧交单','每单扣3鱼，品质与命中决定掉落','候选权重与数额一致，鱼币/排行分分离','新目标鱼机制在开发，不能视为已生效'],
 ['商店','春节基础9位，深海追加到20位','20位币价/限购可一一对应，但奖励换成X3道具','数量/价值须单独评估，不能因币价相同就称ROI等价'],
 ['BP','2000经验；50免费饵＋275付费饵','$9.99，20级，数量一致','每日650经验需做任务，非钓500鱼满级'],
 ['每日补给','十项任务650经验，登录不直接给饵','650经验外，登录新增2饵','7天直给比P2多14饵'],
 ['排行','1000门槛；总榜积分、七日重量榜','总榜7奖励段到Top200；日榜仍看最大重量','新“可兑换鱼币=积分”需保留累计获得，不随消费扣榜'],
 ['礼包','53～75这23模板','4903063～3085；随机三档P2数量浮动、X3固定100/250/500','并非23档鱼饵全量照搬，随机档须单独看'],
])
ex3=[]
for e in M['exchange']:
    name='深海成长礼包' if e['x3_item'] in ['9201082','9201036'] else e['x3_name']
    ex3.append([e['id'],e['p2_id'],e['p2_comment'],name+'×'+str(e['x3_quantity']),num(e['x3_price']),e['x3_limit'],num(e['x3_price']*e['x3_limit'])])
tab(s,['X3位','P2对照位','原奖品','X3现奖品','币价','限购','买满耗币'],ex3,
    note='总池1138340币，其中两个9999尾部填充位占749925；剔除尾部后18项核心池388415币。两个10万位分别是永久主城81195与成长礼包9201036，后者不是另一套主城。7,500位9201082也是成长礼包，非原P2的14天主城。')
rw=x3('Reward__Reward');growth=[]
for item,rid in [('9201082','82062250'),('9201036','82062251')]:
    c=rewards([r for r in rw if r['RewardID']==rid])
    growth.append([item,rid,'、'.join(M['item_names'].get(k,k)+'×'+num(v) for k,v in c.items())])
tab(s,['成长礼包Item','UseParameter → Reward','打开后实际获得'],growth,
    note='已追两层 Item.UseParameter → Reward 内容，且核过同提交i18n均名为“深海成长礼包”；没有给未知养成道具编美元价。')
paragraph(s,'X3内部同道具价差：万能传奇信物有300币/个（限30）与400币/个（限100），后档单价贵33.3%；传奇技能书4本/125币与8本/250币同效率，3本/100币和6本/200币同效率但略低；神秘金属34/1250、41/1500、10/375效率接近。价差本身可作为前段优惠/后段容量，但当前是否这样设计没有决策证据。')
# Full rank reward chain
rankrows=[]
for r in x3('Rank__RankRewardSlotCfg'):
    if r['RankType']!='2086':continue
    c=rewards([z for z in rw if z['RewardID']==r['RewardID']])
    rankrows.append([r['RankSlotBegin']+'～'+r['RankSlotEnd'],r['RewardID'],'、'.join(M['item_names'].get(k,k)+'×'+num(v) for k,v in c.items())])
tab(s,['总榜名次','RewardID','X3奖励内容'],rankrows,note='总榜MinScore=1000；7奖励段到Top200。日榜7天分别指定一鱼，按重量Max排名，见rank_rules与原始表；它不是市集三目标鱼。')
paragraph(s,'旧鱼竿对照有一处需纠正旧调研页：gen_page.py把前五档“大鱼下限提升”写成3/6/9/12/15%，本轮原始2121与X3一致的准确值为0/3/6/9/12/15%。本轮只纠正模型说明，旧营收SQL与收入结果不受影响；未覆盖其他窗口的既有页面。')

s=section('rods','鱼竿：原五权益是产出加成，新方向主要卖操作便利',
 '对照为P2当前原表、X3旧提交与11-05用户已拍板方向；旧营收窗口仍为春节/深海。新方向没有销量数据，不做收入预测。')
tab(s,['旧竿等级','单档USD','累计USD','命中区','鱼币倍率/单','单次条数上限','积分倍率/饵','重量下限区间提升'],[
 [int(r['Level']),usd([0,4.99,9.99,19.99,29.99,49.99][int(r['Level'])-1]),
  usd(sum([0,4.99,9.99,19.99,29.99,49.99][:int(r['Level'])])),pct(int(r['HitAreaBp'])/10000),
  num(r['coin_per_order_factor'],1)+'×',r['MaxCatchCount'],num(r['score_per_bait_factor'],1)+'×',pct(int(r['BigFishLowerBoundBp'])/10000)] for r in M['rods']
],note='大鱼下限不是“大鱼概率加15个百分点”：随机区间下限变为min+(max-min)×bp/10000，平均重量相应变化。50条/批只是省操作，同时扣50饵；不能把总产出误说成每饵100倍。')
tab(s,['已定方向','数值约束'],[
 ['1档$4.99','手动×5，每次扣对应鱼饵'],['2档$19.99','手动×10'],['3档$49.99','自动=跳过动画；手动仍最多10，自动min(剩饵,50)'],
 ['全购$49.99','独立SKU一次获得三档权益；单买过任一档就不能全购；界面用组合礼包'],
 ['开发清单的参数','四行保留1/5/10/10，原币/积分/重量加成归零，命中区均3000；自动上限另配50。属于已批开发方向，尚非当前基线。'],
 ['对花费梯子的影响','旧满竿需$114.95；新全购$49.99，票面降低56.5%；三档单买合计$74.97。只表示价格结构变化，不能机械预测营收降幅。']
])
paragraph(s,'P2顶档高收入同时混合了自动便利、积分×2、鱼币×2、顺序买和高饵量需求。新档只卖便利时，旧顶档买家比例不能直接当新档付费率。应把旧五项权益拆开讨论，而不是用“P2六级竿很卖”直接支持任意新三档产出。')

s=section('budget','一个R层玩家一期能拿什么：先看预算，再看兑换选择',
 '这里把P2每层历史鱼币预算放到X3旧商店价格作条件对照；不是X3新版本预测，更不是同一个“中位数玩家”的完整轨迹。')
rows=[]
for p in PER:
    for r in RS:
        a=one(models,p=p,r=r);z=one(sku,p=p,r=r,tpl='ALL');c=a['coin_p50']
        den=one(rbase,p=p,r=r)['all_game_payers']
        rows.append([p+' '+RN[r],num(a['bait_p50']),num(c),usd(z['rev']/z['buyers']),pct(z['buyers']/den),usd(z['rev']/den),
            str(min(30,int(c//300)))+'个',str(min(60,int(c//125))*4)+'本','可兑' if c>=800 else '不够',
            pct(a['fish_level8_users']/a['users'])])
tab(s,['期次/层','钓鱼条数P50','鱼币P50','该层买家ARPPU','付费玩家付费率','付费玩家ARPU','独立全买信物(300/个)','独立全买技能书(125/4本)','800币奖','1320条达成比例'],rows,
    note='ARPPU分母为该期该层钓鱼SKU买家；付费玩家付费率及付费玩家ARPU分母为该期该层全部游戏买家N，逐层人数见营收R级表。相同鱼币预算的多个兑换选项互斥，不能相加；买家平均支出与全层鱼币/条数中位数不绑定成同一人。')
paragraph(s,'免费/低付费层的普通体验约为几十次钓鱼、低级鱼与数百币兑换；中高R的均值很容易被少数重度玩家拉高。满鱼等级需要1,320条，但只表示所有鱼被解锁，不表示图鉴集齐。');
paragraph(s,'只买$9.99 BP且最终满级，来自BP的总鱼饵是325，其中275是付费增量；它不保证单独把钓鱼等级升到8。等级礼包全8档合计$316.92、3,170饵，但高档有鱼等级门槛，不能当作开局一次都能买。新三档赠饵/杂项尚待定，不能据旧礼包数量替新版本算总ROI。')

s=section('questions','下一步和用户对的问题：先定可达性，再填新数值',
 '以下是需要业务判断的问题，不把开发占位值当最终值。鱼竿三价、全购逻辑、手动10/自动50和独立活动组已定，不重复问。')
tab(s,['顺序','待对的问题','为什么影响数值'],[
 [1,'免费、BP买家、中R、超R各希望拿到什么？10万位主城准备覆盖哪层、多少人？','先锁每层目标和预算，再反推奖励/商店；不能从旧价格抄出可达性。'],
 [2,'最终活动实际开几天、哪天刷新？','P2行为窗约7天；X3 TimeController=0依赖部署时间。免费14饵、BP可做任务日、每日限购都随真实天数变化。'],
 [3,'是否维持原2/4/10/50 Point比例？目标鱼命中与集齐一轮各补多少预算？','新基础每饵期望2.2～3.125与旧交单20～21币不等量；需要一起校准。这里只保留问题，不给新量级。'],
 [4,'三目标鱼如何抽：只抽已解锁鱼、是否按品质加权？集齐后整组刷新/每日上限是什么？','高级鱼当前极低概率，可能卡轮次；三个“种类”应去重；不可抽尚未解锁的鱼。'],
 [5,'一批50条内集齐后，剩余鱼能否继续命中新一轮？','已定同种目标每批只算一次；若整批最多结一轮，手动与自动的单位饵奖励会不同，必须量化再定奖励。'],
 [6,'哪些鱼币奖励计总榜？集齐养成奖励是否也附币？','排行应累计获得，兑换消耗不回退；目标币若计榜会改变1000门槛覆盖。'],
 [7,'商店保留哪些大奖、成长包和尾部材料？是否保留同物前便宜后贵？','现价与限购照搬，但主城与两个成长包已经不是P2原奖；总池和每层可兑需重定。'],
 [8,'新三档/全购赠饵与附赠物如何安排？还保留每日饵包、存钱罐与等级包吗？','已定全购价格和权益，不等于赠品已定；旧竿营收不能直接预测去产出加成后的便利档销量。']
])
paragraph(s,'已知待核而不冒充完成：P2历史各补给资格/折扣的版本冻结；BP免费/付费领奖实际拆分与满级率；预购/宝箱附饵对应的外围付费；两期真实跨服分组与总榜分数分布；X3最终排期和新参数。当前没有足够证据给整个活动绝对美元ROI或新版本营收预测。')

s=section('appendix','附表与复算入口',
 '本轮原始SQL、JSON、固定提交TSV、P2源CSV、模型与报告均归本目录；读报告不需要联网。收入明细复用前窗，新的聚合带SQL哈希与查询时间。')
for p in PER:
    rows=[]
    for n in range(53,76):
        t=str(2013450000+n);z=one(sku,p=p,r='ALL',tpl=t)
        rows.append([t,FAM[t],*metric(z['rev'],z['buyers'],bm[p]['buyers']),z['n'],z['rep']])
    tab(s,['P2 SKU','模块','收入USD','买家','付费玩家付费率','付费玩家ARPU','ARPPU','订单','同SKU≥2次人数'],rows,
        note='分母：'+p+WIN[p]+'同观察服全部游戏买家N='+num(bm[p]['buyers'])+'。同SKU复购按整窗口订单数，不代表单日超限。',title=p+'：23SKU全明细')
tab(s,['X3礼包','USD','限购','周期','鱼饵','前置礼包','固定内容（原单位）'],[
 [r['id'],usd(r['price']),r['limit'],'每日' if 4903077<=r['id']<=4903084 else '本期',num(r['bait']),r['pre'] or '—',r['items_text']] for r in M['packs']
],note='Pack→Content→Reward逐档展开；BP礼包购买的是权益道具，275饵在付费轨，不在礼包直接Content里。')
tab(s,['鱼ID','名称（P2）','场','品质','Point','重量克Min～Max','首次返饵'],[
 [r['id'],r['name'],r['farm'],r['quality'],r['point'],str(r['min_g'])+'～'+str(r['max_g']),r['bait']] for r in M['fish']
],title='64鱼明细')
tab(s,['证据入口','内容'],[
 ['evidence/source_manifest.json','X3固定提交与逐文件SHA256；P2旧快照来源与SHA'],
 ['evidence/p2_live_manifest.json / p2_extra_manifest.json','P2本轮官方CSV读取来源；是当前配置，非历史版本冻结'],
 ['evidence/model.json','64鱼对照、16池概率、旧竿、订单、兑换、BP、条件模型'],
 ['sql/*.sql → evidence/*.json','flow / player_model / base / r_base / exchange_items / time_bounds / event_retention；含query时间与SQL哈希'],
 ['钓鱼鱼竿权益_P2调研_20261105（相邻目录）','复用sku.json / rod.json与原q_sku.sql / q_rod.sql；本轮未重新跑旧鱼竿收入'],
 ['tools/research.py / p2_sources.py / calculate.py / build_report.py','只读取证→计算→双产物渲染；可复算，不操作游戏配置'],
 ['钓鱼优化方向_讨论记录_20261105.md（上级）','用户已定范围与新机制真源；开发方字段占位另见开发目录']
])

def md_table(b):
    esc=lambda v:str(v).replace('|','\\|').replace('\n',' ')
    out=[]
    if b['title']:out.append('### '+b['title']+'\n')
    out.append('| '+' | '.join(map(esc,b['headers']))+' |')
    out.append('| '+' | '.join('---' for _ in b['headers'])+' |')
    out.extend('| '+' | '.join(map(esc,r))+' |' for r in b['rows'])
    if b['note']:out.append('\n> '+b['note'])
    return '\n'.join(out)

def main():
    md=['# 钓鱼数值摸底 · P2两期实绩 × X3现状\n',
        '> 状态：摸底完成，待对业务目标；非新方案，不含配置改动。X3基线 '+MAN['ref'][:12]+'。\n']
    body=[]
    for s in sections:
        md.extend(['## '+s['title']+'\n',s['intro']+'\n'])
        parts=['<section id="'+s['key']+'"><div class="section-no">'+str(sections.index(s)+1).zfill(2)+'</div><h2>'+html.escape(s['title'])+'</h2>',
               '<p class="intro">'+html.escape(s['intro'])+'</p>']
        for b in s['blocks']:
            if b['type']=='p':
                md.append(b['text']+'\n');parts.append('<p>'+html.escape(b['text'])+'</p>')
            elif b['type']=='table':
                md.append(md_table(b)+'\n')
                if b['title']:parts.append('<h3>'+html.escape(b['title'])+'</h3>')
                parts.append('<div class="table-wrap"><table><thead><tr>'+''.join('<th>'+html.escape(str(h))+'</th>' for h in b['headers'])+'</tr></thead><tbody>')
                for row in b['rows']:parts.append('<tr>'+''.join('<td>'+html.escape(str(v))+'</td>' for v in row)+'</tr>')
                parts.append('</tbody></table></div>')
                if b['note']:parts.append('<p class="note">'+html.escape(b['note'])+'</p>')
            else:
                md.append('**'+b['title']+'**\n')
                parts.append('<div class="vc">'+html.escape(b['title'])+'</div><div class="chart">')
                for label,v in b['rows']:
                    width=max(.3,min(100,100*v/b['max']))
                    parts.append('<div class="bar-row"><span>'+html.escape(label)+'</span><div class="track"><i style="width:'+str(width)+'%"></i></div><b>'+num(v,1)+html.escape(b['unit'])+'</b></div>')
                parts.append('</div>')
        parts.append('</section>');body.append('\n'.join(parts))
    markdown='\n'.join(md)
    (ROOT/'钓鱼数值摸底报告_20261105.md').write_text(markdown,encoding='utf-8')
    css='''
    :root{--ink:#143b40;--teal:#16776f;--line:#d3ddd4;--paper:#f5f3e9;--warm:#f5dd94}
    *{box-sizing:border-box}html{scroll-behavior:auto}body{margin:0;background:var(--paper);color:#183a3b;font:16px/1.75 "Microsoft YaHei UI","Microsoft YaHei",sans-serif}
    header{padding:54px max(32px,calc((100vw - 1340px)/2));background:var(--ink);color:#f8f5e7;border-bottom:9px solid var(--warm)}
    .eyebrow{font-size:14px;letter-spacing:3px;color:#bddbd2}h1{font:600 46px/1.2 "Microsoft YaHei",sans-serif;letter-spacing:-1px;margin:20px 0 12px}.sub{color:#d3e5d8;margin:0;font-size:18px}
    .badge{display:inline-block;margin-top:24px;border:1px solid #739b93;border-radius:3px;padding:5px 13px;font-size:14px}
    .layout{display:grid;grid-template-columns:200px minmax(0,1fr);gap:42px;max-width:1420px;padding:28px 32px 80px;margin:auto}
    nav{position:sticky;top:22px;align-self:start;border-top:2px solid var(--ink);padding-top:18px}nav a{display:block;color:#325c58;text-decoration:none;font-size:14px;padding:8px 0;border-bottom:1px solid var(--line)}nav a:hover{color:var(--teal)}
    main{min-width:0}section{position:relative;padding:30px 0 42px;border-bottom:1px solid #adbfb7;scroll-margin-top:15px}.section-no{font:italic 24px Georgia,serif;color:#78958b}
    h2{font-size:27px;line-height:1.45;letter-spacing:-.6px;margin:7px 0 16px}h3{font-size:19px;margin-top:28px;color:var(--teal)}p{margin:15px 0;overflow-wrap:anywhere}.intro{color:#51726c;border-left:3px solid var(--teal);padding-left:17px;font-size:16px}
    .table-wrap{overflow:auto;border:1px solid #cdd8cd;background:#fffef8;margin-top:18px}table{border-collapse:collapse;min-width:100%;font-size:14px;line-height:1.65}th{font-weight:600;background:#dfe8dc;text-align:left;color:#224f48;white-space:nowrap}td,th{padding:13px 14px;border-bottom:1px solid #e0e5d8;vertical-align:top}td{min-width:82px;max-width:470px}td:first-child{font-weight:600}tr:nth-child(even)td{background:#f5f6ec}.note{font-size:14px;color:#61756c;padding:0 3px}
    .vc{font-weight:600;background:#efdfac;border-left:4px solid #b58b2d;padding:14px 18px;margin-top:26px}.chart{padding:22px;background:#fdfcf5;border:1px solid #d1dcd0}.bar-row{display:grid;grid-template-columns:175px 1fr 100px;gap:16px;align-items:center;font-size:14px;margin:12px 0}.bar-row b{text-align:right;font-variant-numeric:tabular-nums}.track{background:#e0e8db;height:14px;border-radius:2px;overflow:hidden}.track i{display:block;height:100%;background:#207c71}.bar-row:nth-child(even) .track i{background:#799950}
    .bigcon{border:1px solid #c2d1bc;background:#e6edda;padding:18px 22px;line-height:1.7;margin:8px 0 25px}.bigcon a{color:var(--teal)}footer{color:#698075;padding:24px 0;font-size:14px}.small{font-size:14px}
    @media(max-width:1000px){.layout{display:block;padding:20px}nav{position:static;display:flex;overflow:auto;gap:20px;margin-bottom:16px}nav a{white-space:nowrap}h1{font-size:36px}header{padding:34px 24px}.bar-row{grid-template-columns:125px 1fr 90px;gap:8px}h2{font-size:24px}table{font-size:14px}}
    @media print{nav{display:none}.layout{display:block}header{background:white;color:#143b40}section{break-before:auto}.table-wrap{overflow:visible}table{font-size:10pt}}
    '''
    nav=''.join('<a href="#'+s['key']+'">'+str(i+1).zfill(2)+'　'+html.escape(s['title'].split('：')[0])+'</a>' for i,s in enumerate(sections))
    content='<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>钓鱼数值摸底 · 2026-11-05</title><style>'+css+'</style></head><body><header><div class="eyebrow">FISHING / NUMERICAL BASELINE</div><h1>钓鱼数值摸底</h1><p class="sub">P2 两期实绩 × X3 当前配置</p><span class="badge">摸底稿 · 待对目标 · 未改配置</span></header><div class="layout"><nav>'+nav+'</nav><main><div class="bigcon">先读 <a href="#unit-bait">单鱼饵收益</a> 与 <a href="#start">3条结论</a>，再看 <a href="#coin">每层币预算</a> 与 <a href="#questions">待对问题</a>。完整SKU、鱼种和出处见 <a href="#appendix">附表</a>。</div>'+''.join(body)+'<footer>离线单文件 · 无外部图片/脚本/字体依赖 · 配置基线 '+MAN['ref'][:12]+' · 生成 '+datetime.datetime.now().strftime('%Y-%m-%d %H:%M')+'</footer></main></div></body></html>'
    out=ROOT/'钓鱼数值摸底报告_单文件_20261105.html';out.write_text(content,encoding='utf-8')
    save(ROOT/'evidence/report_sections.json',sections)
    print(out,len(content.encode('utf-8')),'bytes',len(sections),'sections')

if __name__=='__main__':main()
