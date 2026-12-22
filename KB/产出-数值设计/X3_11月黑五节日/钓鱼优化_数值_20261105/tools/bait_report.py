"""把单位消耗收益放在报告第一节；所有数取自可复算JSON。"""
import json

def add(R):
    V=json.loads((R.ROOT/'evidence/per_bait_value.json').read_text('utf-8'))
    M=R.M; f=R.num; u=R.usd; p=R.pct
    s=R.section('unit-bait','单鱼饵收益',
        '受众最关心：花一个鱼饵到底拿到什么、折多少钱，以及改版相对P2少在哪里。统一采用11-05福箱/老虎机整活动复核的官方面值价本，500钻=$1；美元是游戏内投放等价，不是可提现金额。P2历史窗口：春节2026-01-20～01-27（147观察服）、深海2026-06-24～07-01（143观察服）。')
    R.sections.remove(s);R.sections.insert(0,s)
    R.paragraph(s,'一句话结论：已定X3改版方向在保留旧回收规则时，1个实际耗用鱼饵的已知基础收益约288～325钻（$0.576～$0.650）；P2两期历史交单币折合815～858钻/饵，另有未交单鱼约46～51钻/饵，共861～909钻/饵的留币及余鱼回收路线等价；主要差在旧交单和旧竿产出加成，不能把批钓×5/×10当每饵奖励倍率。X3目标鱼奖励尚未定，完整改版收益仍待补齐。')
    R.paragraph(s,'版本边界：本报告的实际X3配置基线114838bf63f仍是旧交单制，下面同时给出旧制条件模型和用户已定改版方向；288～325钻不是“线上现版本已发放”的声明。P2采用两期历史流水及当前源表核对，P2专属奖没有擅自套X3同名价格。')
    totals=V['P2_historical_aggregate']
    R.tab(s,['每消耗1饵','P2旧制：历史实绩/条件','X3旧配置：条件模型','X3已定改版方向：基础模型'],[
        ['鱼与概率','成功得1条；鱼池/Point与X3对应表相同，逐鱼概率见末尾附录','同P2；鱼等级决定池，不由付费竿改变鱼种概率','同一池成功得1条；L1白90%/绿10%，L8白70.3125%/绿23.4375%/紫5.8594%/橙0.3906%'],
        ['鱼币','春节21.448924、深海20.387073币/饵（已含实际交单选择、混合竿与未交单鱼）','旧订单3鱼/单；按不同匹配策略约7.5/15.7303/33.75币/交单鱼，再乘旧竿1～2；不是所有钓到鱼都交单','鱼币=Point：L1 2.2，L8 3.125币/饵；无付费竿产出倍率'],
        ['鱼币折价','同物3分钟通用加速/币，按共同X3价本约40钻/币','同左；已知商店材料效率低于留币到期回收','同左；基础币约88～125钻/饵'],
        ['剩鱼回收','交单鱼已消失，不能再回收；两期余鱼路线约51.263/45.778钻/饵','若不交单，每鱼可回收15分钟训练加速=200钻；交单与这一鱼200钻互斥','去交单后鱼仍留下，每条鱼到期回收15分钟训练加速=200钻；可与Point直接币相加'],
        ['总榜积分','基础Point×旧竿积分倍率；与交单币不是同一数','每饵2.2～3.125×1～2；这是排名分，不再另算一个物资价值','累计获得鱼币计榜，基础2.2～3.125分；花币不倒扣；同一份币不再加一遍钻价'],
        ['钓鱼等级经验','成功每鱼+1；阈值0/20/70/170/320/520/820/1320','同左；升等级改变后续鱼池，不把等级经验另按钻相加','同左'],
        ['图鉴首次激活返饵','每种鱼首次3/5/10/20饵，重复鱼不返','64种最多392饵；不是每次钓鱼固定返3～20饵','保留旧图鉴时同左；当前全未激活的单抽L1期望3.2饵、L8 3.9453饵；只作有限一次增量'],
        ['存钱罐','每成功鱼+2，封顶40；钓20条后解锁$2.99购买50饵','同左；不是每鱼免费送2.5饵','是否保留及新包内容尚待最终方案；保留旧配置时仍是付费资格'],
        ['BP/榜奖/阶段奖','跨门槛、受限购或名次影响，按实际达成再计','BP每日钓鱼1/5/10/20对应经验10/50/100/200；不可把360/20当无限线性收益','同左；三目标鱼命中奖励、集齐奖励、刷新规则待定，不填假数'],
        ['已知回收路线合计','春节909.218钻=$1.8184；深海861.259钻=$1.7225（历史产出全部币留存+未交单鱼的反事实路线）','没有单一常数：取决于交单策略及余鱼。订单折价和整鱼回收必须互斥','L1～L8约288～325钻=$0.576～$0.650；未含图鉴返饵/目标鱼/阶段/排名/BP/买包附赠']
    ],note='P2历史总币不是已兑换物实际价值：玩家若已兑换，不能再把同一币回收；861～909为“若所有产出币留存到期、所有未交单鱼最终回收”的可比路线等价。历史实际已兑通用材料只覆盖春节83.141/深海46.707钻/饵，实际窗口内鱼回收另44.171/38.252钻/饵，专属奖未完整估值。不能把这些实际兑物再叠在留币等价上。')
    R.tab(s,['鱼等级','累计成功鱼门槛','白概率×2','绿概率×4','紫概率×10','橙概率×50','期望Point=新币','币回收钻','鱼回收钻','基础合计钻 / 等价USD'],[
        [r['level'],r['threshold'],*[p(r['quality_probability'][str(q)])+'×'+str([2,4,10,50][q-1]) for q in range(1,5)],f(r['point_per_bait'],6),f(r['coin_terminal_gems'],3),200,f(r['known_loop_gems'],3)+' / '+u(r['known_loop_usd'])] for r in V['level_EV']
    ],note='这是第一渔场逐级池；第二渔场同等级品质权重与Point等价，具体鱼种在附录逐条列。鱼等级是状态条件，不是把L8收益用到开局所有鱼。图鉴经验、币、排名之间没有多算为多份财产。')
    R.tab(s,['档位','每批耗饵上限','判定区','币/积分加成','重量下限加成','L1/L8每饵基础钻','是否改变每饵基础产出'],[
        ['无付费竿',1,'30%','0','0','288 / 325','否'],['$4.99 ×5',5,'30%','0','0','288 / 325','否'],
        ['$19.99 ×10',10,'30%','0','0','288 / 325','否'],['$49.99 自动','min(剩饵,50)','跳动画','0','0','288 / 325','基础否；图鉴去重及目标鱼按批结算另受批量影响']
    ],note='全购$49.99与单买档位卖的是权益；新赠饵尚未定，不把旧竿包赠饵直接移植。自动档手动仍上限10；自动50不是每饵50倍。P2没有×5档：旧六档批量1/2/4/10/20/50、判定区30/35/40/45/50/60%、币与积分倍率1/1.2/1.4/1.6/1.8/2、重量下限提升0/3/6/9/12/15%。')
    R.paragraph(s,'失败必须先对清事实：当前P2与X3代码均在成功领取/自动钓时扣饵，手动失败不扣；预览只检查余额。因此实际“每耗用1饵”不会再乘一次失败率；失败影响耗时和完成次数。用户提法“失败白扣”与当前源证据冲突，下面另算失败扣整批鱼饵的反事实敏感性；尚无真实人类操作成功率，不能把30%判定区直接当30%整局胜率。')
    R.tab(s,['若改成失败也扣整批：L8','每次点击命中假设h','整批最终成功率','每尝试1饵币','每尝试1饵已知钻'],[
        [r['rod'],p(r['per_click_hit_assumption']),p(r['batch_success_probability']),f(r['coin_per_attempted_bait_if_failure_costs'],4),f(r['known_gems_per_attempted_bait_if_failure_costs'],3)]
        for r in V['failure_if_costs_scenarios'] if r['level']==8 and r['per_click_hit_assumption'] in [.3,.7]
    ],note='h=30%仅代表随机独立时机点按；h=70%仅敏感性情景，不代表实测玩家。点中+1/点空−1，从0到±k，k=品质+1且整批用最高品质；已计算最高品质与Point相关性，不能简单用平均Point×平均胜率。新机制是否改扣费时点须由代码方落实。')
    R.tab(s,['P2历史最高已购旧竿','单批上限','币/积分倍率','春节币/饵 → 回收钻','深海币/饵 → 回收钻'],[
        [i,int(M['rods'][i-1]['MaxCatchCount']),f(M['rods'][i-1]['coin_per_order_factor'],1),
         f(next(r for r in V['P2_historical_by_rod'] if r['p']=='春节' and r['rod']==i)['coin_per_bait'],4)+' → '+f(next(r for r in V['P2_historical_by_rod'] if r['p']=='春节' and r['rod']==i)['coin_recovery_equivalent_gems_per_bait'],2),
         f(next(r for r in V['P2_historical_by_rod'] if r['p']=='深海' and r['rod']==i)['coin_per_bait'],4)+' → '+f(next(r for r in V['P2_historical_by_rod'] if r['p']=='深海' and r['rod']==i)['coin_recovery_equivalent_gems_per_bait'],2)] for i in range(1,7)
    ],note='春节N=12,270名耗饵者、1,950,697饵；深海N=9,622名、1,608,320饵。按全窗口最高已购竿归群，包含购买前行为，混有等级和订单策略差异，绝不是这根竿使单位收益提高的因果估计；这里只列币路线，未加未交单鱼/阶段奖。')
    R.paragraph(s,'购买成本按现金全额÷直接鱼饵，不从现金里扣钻石或VIP价值；“鱼饵返还率”采用收益÷成本，倒数成本÷收益另列。否则附赠钻石一扣可能变成负成本，无法与钥匙/老虎机公平比较。$99.99补给旧包给500饵，毛成本$0.19998/饵≈99.99钻；X3改版基础返还2.880～3.250倍，成本/收益34.72%～30.77%。这不含购买礼包本身的钻石/VIP附赠。')
    # Main bait-only cash packs and random ones. Full packs are in the appendix.
    packrows=[]
    for pid in range(4903077,4903085):
        x=next(r for r in V['pack_costs'] if r['game']=='X3' and r['pack']==pid)
        old=[next(r for r in V['pack_costs'] if r['game']=='P2' and r['period']==z and r['pack']==str(pid-4903063+2013450053)) for z in ['春节','深海']]
        packrows.append([str(pid)+' / '+str(pid-4903063+2013450053),u(x['usd']),f(x['bait'],0)+' / '+' / '.join(f(r['bait'],2) for r in old),
            f(x['bait_per_usd'],3)+' / '+' / '.join(f(r['bait_per_usd'],3) for r in old),
            '$'+f(x['gross_usd_per_bait'],5)+' / '+' / '.join('$'+f(r['gross_usd_per_bait'],5) for r in old),
            f(x['pure_loop_roi_L1'],3)+'～'+f(x['pure_loop_roi_L8'],3)+'×',
            ' / '.join(f(r['coin_route_only_historical_ratio'],3)+'×' for r in old)])
    R.tab(s,['X3 / P2礼包ID','USD/包','每包饵：X3 / P2春节 / 深海','每USD饵：同序','每饵毛成本USD：同序','X3基础返还L1～L8','P2币路线历史等价/成本：春/海'],packrows,
        note='4903077～81为补给（81=$99.99、每日上限10）；82～84为X3固定量、P2随机量礼包。P2数量是实际到账平均，非单次保证；两期源数据窗口同历史。P2最后一列只用混合玩家历史交单币路线，不是本包购买者的因果ROI，也不含余鱼/专属奖。全部直接含饵包及附赠另见附录。')
    R.tab(s,['同口径单次投入','直接物/鱼回收钻','币可兑/回收期望钻','已知合计钻','等价USD','毛成本USD','纯玩法返还率','成本/收益'],[
        [r['game'],f(r['direct_gems'],3),f(r['exchange_gems'],3),f(r['known_total_gems'],3),'$'+f(r['known_total_usd'],4),'$'+f(r['cost_usd_per_entry'],5),f(r['pure_loop_return'],3)+'×',p(r['cost_over_return'])] for r in V['one_entry_comparison']
    ],note='福箱=1521，标准钥匙包130113 $99.99/400；老虎机=11-05修正参考（4302保护液箱→11004加速），$99.99/500币；钓鱼=旧补给4903081 $99.99/500饵＋已定新玩法基础。统一零初始币、一次随机收益中的已估材料、有限商店可估物最优整数兑换或余币回收；不含购买附赠、阶段/BP/图鉴/排名、免费来源。福箱池内另有未估值皮肤5304702，未按0估值，本表仅已知材料下界。不是整活动ROI，也不是“老虎机改版已上线”声明。')
    R.paragraph(s,'货币反推不能只挑一个商店格子：钓鱼1币换4/125本传奇技能书约32钻/币，金头300币/个约16.667钻/币，一小时加速60币约13.333钻/币，已知最高硬木优惠约33.3325钻/币；到期回收却是3分钟通用加速≈40钻/币。因此在当前可估材料范围内，全部留币回收严格优于任何这些兑换，且不限商店容量。主城、装饰及缺价道具仍是未知效用，没有按0估值；40钻是可执行的已知物资路线，不声称胜过所有专属奖励。')
    R.paragraph(s,'保留回收与否是这轮的实际数值风险：新机制保留每鱼200钻回收会把L1币收益88钻抬到288钻；若开发打算移除鱼或回收，必须作为明确业务改动另定，不能在本报告暗中假设消失。新目标币每额外1币约再加40钻，集齐奖须按概率及批次规则另算。')

    a=R.section('bait-appendix','单鱼饵收益：算法与数据附录',
        '复算主入口tools/per_bait_value.py；原始结果evidence/per_bait_value.json。以下固定口径适用于本节单次比较，不覆盖旧报告已列的收入/ARPU分母。')
    R.tab(a,['步骤','算法/证据'],[
        ['统一价本','memory reference_x3_roi_valuation.md §23：与具体历史数值稿对比时使用该稿价本。本轮统一用11-05整活动价值复核官方面值+钻石商店补价，500钻/USD；禁止混入交易UNIT的金头50/技能书125/神秘金属1000钻口径。'],
        ['关键单位值','11001=13.3333钻/分钟通用；11024=800钻/小时训练；19003=1000钻/本，52003=5000钻/个，55100=300、55101=600。Value(币)=max(已知商店可换物及回收)=3×13.3333=39.9999钻。'],
        ['鱼回收证明','ActvFishingGameRetake各鱼→9201007；Item9201007与11024的Type/SubType/UseType/UseEffect相同，UseParameter900 vs3600，故为15分钟训练=200钻。P2对应11111154为15分钟训练加速；币11112840→11111101×3。'],
        ['每种鱼','p_i=该等级该场Drop.Weight_i / ΣWeight；E[Point]=Σp_i×Point_i；鱼种数与品质合并期望不可混淆。表中0概率代表未解锁。'],
        ['新基础','E[V|等级]=200+39.9999×Σp_i Point_i；每饵1经验，累计排行同一份币。鱼/币均按最终回收物估值，没有把原资产及回收物再各算一遍。'],
        ['旧订单策略','任务品质权重100:50:10；不保证/仅1匹配的单价期望15/30/60（按品质），2匹配31.460674/62.921348/125.842697，3匹配67.5/135/270；按品质加权后÷3鱼×旧竿币倍率。这里只是固定策略对照，不是玩家实测策略占比。'],
        ['P2历史','Σfishing_trade获得11112840 / Σ成功耗饵；取全窗口最高已购竿分组。用同一X3物理加速价本换算跨项目等价，不声称P2原生商城钻价或专属物完整价值。'],
        ['P2防双算','余鱼=fish_drop产出−fishing_trade消耗；期末已知路线=(全部产出币×39.9999+余鱼×200)/饵。窗口内已回收鱼仅是余鱼子集，已兑币奖励仅是币另一去向，两者不再叠加到期末路线。'],
        ['图鉴增量','未激活集合U，固定池批量N时每饵返饵期望=Σ(i∈U)[1−(1−p_i)^N]×首次返饵_i/N；满图鉴后为0。若返饵按13.3333钻未用回收计值，就不能又追加它再钓出的收益；真正连钓要状态递推重算。'],
        ['失败事实','UIActivityFishGame.cs只有mHits>=阈值才ReqFishingGameClaim，失败只刷UI；Catch.cs Preview检查余额，ApplyFishingCatch才扣catches.Count。P2 fishing.go预览CheckDecAsset，ReceiveFishPreview/Auto才DecAsset。没有实测真人点击h。'],
        ['反事实失败扣饵','单点成功h，阈值±k、起点0：S=1/[1+((1−h)/h)^k]，h=0.5时S=0.5。最高品质q的批次质量Fq^N−F(q−1)^N；Point加权质量Aq×Fq^(N−1)−A(q−1)×F(q−1)^(N−1)，Aq=Σ(j≤q)p_jPoint_j。分别乘S(h,q+1)再合计，保留成功与Point协方差。'],
        ['福箱/老虎机','先展开每种随机输出币数量分布，再对每个币数c求f(c)=有限商店整数兑换价值+剩余币回收；求E[f(C)]，不是f(E[C])。用有界背包、零初始币、各格限量、回收13.3333钻/剩币；未估道具不进入已知最优政策。'],
        ['老虎机冻结原案与修正案','原冻结稿直接材料773.9钻＋同一兑换期望218.583825钻=992.483825钻/币；本次主表使用11-05修正后直接材料220.171钻，因此合计438.754825钻。两版不能混称同一个已生效版本。'],
        ['现金/返还','毛成本=包现金÷直接鱼饵；返还=玩法已知收益/(毛成本×500)；成本/收益=倒数。附赠物只在“含附赠”另列，不能既减成本又加产出。']
    ],note='取证均为只读；本轮没有写游戏配置、提交代码、上活动或导表。原价本官方文件与对比配置的SHA清单见evidence/per_bait_source_manifest.json。')
    R.tab(a,['期次','成功产鱼=耗饵','交单消耗鱼','窗口内回收鱼','全部未交单鱼','币折价钻/饵','余鱼终值钻/饵','合计路线钻/饵'],[
        [r['period'],r['fish_produced'],r['fish_submitted'],r['fish_recycled_in_window'],r['non_submitted_fish'],f(r['coin_recovery_equivalent_gems_per_bait'],6),f(r['residual_fish_terminal_gems_per_bait'],6),f(r['known_hold_coin_and_residual_fish_route_gems_per_bait'],6)] for r in totals
    ],note='鱼流证据：per_bait_fish_use.sql/json；币与耗饵分组：per_bait_rod.sql/json。全窗口历史，并非每名玩家持币未兑的现实资产余额。')
    R.tab(a,['X3商店ID','实物','数量 / 鱼币','限购','单位实物钻价','钻/币'],[
        [r['id'],r['x3_name'],str(r['x3_quantity'])+' / '+str(r['x3_price']),r['x3_limit'],'未知' if r['known_unit_gems'] is None else f(r['known_unit_gems'],4),'未知' if r['gems_per_coin'] is None else f(r['gems_per_coin'],6)] for r in V['fish_shop']
    ],note='未知不填0；可开启固定内容的包沿Item→Reward递归拆实物；回收40钻/币高于此表所有已知选项。')
    R.tab(a,['等级','批次','一次全未激活首批：返饵/饵','若返饵留存回收：额外钻/饵'],[
        [r['level'],r['rod'],f(r['new_unseen_activation_bait_per_bait'],6),f(r['unseen_activation_terminal_gems_per_bait'],6)] for r in V['new_rod_EV']
    ],note='只取当前U为全部鱼、批次中不升级的固定池截面；实际开局批钓可能越过升级阈值，完整路径须按服务端批次生效顺序递推。小批与大批“每饵首次返饵”不同来自去重，不是基础鱼币加成。')
    R.tab(a,['游戏/期次','礼包ID','直接饵','USD','饵/USD','毛成本USD/饵','基础返还L1 / L8或P2历史币','包附赠已知钻','L8含附赠返还'],[
        [r['game']+'/'+r['period'],r['pack'],f(r['bait'],3),u(r['usd']),f(r['bait_per_usd'],5),'$'+f(r['gross_usd_per_bait'],6),
         (f(r['pure_loop_roi_L1'],4)+' / '+f(r['pure_loop_roi_L8'],4)+'×') if r['game']=='X3' else f(r['coin_route_only_historical_ratio'],4)+'×',
         f(r['direct_package_known_gems'],3) if r['game']=='X3' else '未在本表计',f(r['package_plus_loop_roi_L8'],4)+'×' if r['game']=='X3' else '未在本表计'] for r in V['pack_costs']
    ],note='旧等级包4903063～70有等级门槛、买竿包71～75同时卖竿权益、存钱罐76有解锁门槛，因此不能当不限量纯饵折扣。BP275为付费轨增量，完成2000XP才全拿到，$9.99/275=$0.036327/增量饵，只是全达成条件成本；免费50不能并入付费数量。附赠X3钻石/VIP用1002/2022计，鱼竿权益没有虚构钻价；未来新包未定。')
    # Every individual species at every level, rather than probabilities inferred from quality alone.
    drops=R.x3('ActvFishingGameDrop__ActvFishingGameDrop')
    rows=[]
    for fish in M['fish']:
        ls=sorted([z for z in M['pool_model'] if z['farm']==fish['farm']],key=lambda z:z['level'])
        probs=[]
        for lev in ls:
            ds=[d for d in drops if int(d['PoolID'])==lev['pool']]
            probs.append(sum(int(d['Weight']) for d in ds if int(d['FishID'])==fish['id'])/sum(int(d['Weight']) for d in ds))
        rows.append([fish['id'],fish['name'],fish['point'],*[f(v*100,6)+'%' for v in probs],f(probs[0]*fish['point'],6),f(probs[-1]*fish['point'],6)])
    R.tab(a,['鱼ID','鱼种','Point / 新币',*['L'+str(i)+'概率' for i in range(1,9)],'L1期望分贡献','L8期望分贡献'],rows,
        note='X3基线源鱼池与P2表已逐条一致校验（模型fish_comparison_errors/drop_comparison_errors为空）；每个渔场每等级概率合计1。旧制排行再乘竿积分倍率，旧交单币取决于订单匹配而非逐鱼Point。逐鱼新币期望贡献=该列概率×本行Point。')
    R.tab(a,['复算/出处','说明'],[
        ['tools/per_bait_value.py → evidence/per_bait_value.json','本节全部数值、价值函数、失败敏感性及礼包单位成本'],
        ['sources/per_bait/整活动价值复核.json、官方完整道具价值摘录.json','对比福箱/老虎机唯一共同价本；对比配置df10a675fe42，与钓鱼基线不同，明确版本标签'],
        ['evidence/per_bait_source_manifest.json、per_bait_additional_sources.json','逐文件SHA256与源码行，含新增P2回收表与失败扣费证明'],
        ['sql/per_bait_rod.sql、per_bait_fish_use.sql → evidence同名JSON','P2每档历史分组、全部鱼产出/交单/回收量；SQL SHA与查询时间'],
        ['tools/verify_bait.py、evidence/per_bait_verification.json','单位收益专门验算；主verify和HTML渲染另有报告'],
        ['evidence/单鱼饵收益_独立验收.json','独立验收结论；若有未知列仍保留，不把未知当0补齐']
    ])
