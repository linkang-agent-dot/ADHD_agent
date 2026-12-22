"""2026-11-06：跨项目各自美元锚，禁止把P2套入X3价本再换标签。"""
import json,hashlib,datetime

def apply(R):
    root=R.ROOT
    v=json.loads((root/'evidence/per_bait_value.json').read_text('utf-8'))
    old=next(s for s in R.sections if s['key']=='bait-appendix')
    fish_table=next(b for b in old['blocks'] if b['type']=='table' and b['headers'][0]=='鱼ID')
    unit_x3={'universal_minute_usd':v['unit_minute']/v['GPU'],
             'training_minute_usd':v['fish_15min_training_value']/15/v['GPU'],
             'fish_currency_usd':v['unit_coin_recovery']/v['GPU'],
             'residual_fish_usd':v['fish_15min_training_value']/v['GPU']}
    p2=[]
    for x in v['P2_historical_aggregate']:
        p2.append({'period':x['period'],'bait':x['bait'],'coin_per_bait':x['coin_per_bait'],
                   'universal_speed_minutes_per_bait':x['coin_per_bait']*3,
                   'training_speed_minutes_per_bait':x['non_submitted_fish']/x['bait']*15,
                   'usd_per_bait':None,'usd_return_ratio':None,
                   'native_formula':'universal_speed_minutes_per_bait * P2_universal_USD_per_min + training_speed_minutes_per_bait * P2_training_USD_per_min'})
    native={'as_of':'2026-11-06','presentation_currency':'USD',
            'rule':'Each project uses its OWN USD valuation source. Never apply X3 prices or exchange rate to P2.',
            'X3':{'unit_values':unit_x3,'levels':[{'level':x['level'],'point_per_bait':x['point_per_bait'],'usd_per_bait':x['known_loop_usd']} for x in v['level_EV']],
                  'source':'X3 official face-value book frozen with box/slot comparison, X3-only 500 gems/USD internal conversion; not a shared P2 conversion.'},
            'P2':{'unit_values':{'universal_minute_usd':None,'training_minute_usd':None},'historical':p2,
                  'source':'P2 native 道具锚点价值表 ($100量级), native price=100/quantity; authenticated read failed with401 invalid_grant on2026-11-06.',
                  'access_evidence':'evidence/p2_usd_anchor_access_20261106.json'},
            'supersedes':'P2 861–909 gems and $1.72–1.82 were X3 replacement equivalents, NOT P2 native USD; withdraw them as cross-project value/ROI conclusions.'}
    (root/'evidence/per_bait_native_usd.json').write_text(json.dumps(native,ensure_ascii=False,indent=2),'utf-8')
    f=R.num;pct=R.pct
    usd=lambda x:'$'+f(x,6)
    s=next(z for z in R.sections if z['key']=='unit-bait')
    s.update(title='单鱼饵收益（美元）',intro='统一看美元：P2、X3分别按各自道具美元价值表估值，不能共用钻石换算率，也不能共用同一物品的跨项目单价。P2历史窗口：春节2026-01-20～01-27（147观察服）、深海2026-06-24～07-01（143观察服）。',blocks=[])
    R.paragraph(s,'X3已定改版方向保留旧回收时，每个实际耗用鱼饵的已知基础收益为$0.576～$0.650；P2自身美元收益目前待核。旧版P2“861～909钻、约$1.72～$1.82”的说法只是拿P2产出套X3价本的替代等价，现撤回作为跨项目价值结论，不能据此判断P2比X3返还高。')
    R.paragraph(s,'P2的美元锚点表目前返回401 invalid_grant（授权过期/撤销），无法确认每分钟通用加速和训练加速各值多少美元，不能仅把旧钻数除500后改标签。X3以下使用已核X3官方面值价本的美元值；这些是游戏内物资估值，均非可提现收益。')
    R.tab(s,['每实际耗用1饵','P2旧制：两期历史','X3已定改版基础'],[
        ['鱼','成功1条；旧交单会消耗鱼，交单鱼不能再回收','成功1条；取消交单后留下鱼，可到期回收15分钟训练加速'],
        ['鱼种概率 / Point','原鱼池与X3对应表一致，按等级；逐鱼概率见末节','L1白90%×2+绿10%×4=2.2；L8白70.3125%×2+绿23.4375%×4+紫5.8594%×10+橙0.390625%×50=3.125'],
        ['鱼币','春节21.448924、深海20.387073币/饵，含历史混合竿、交单选择及未交单鱼','鱼币=Point，2.2～3.125币/饵；旧配置仍是交单制，此为改版条件值'],
        ['币的最终物资','每币回收3分钟通用加速；P2美元单价待核','每币回收3分钟通用加速，X3估值$0.0799998；已知材料兑换均低于此回收效率'],
        ['剩鱼最终物资','全部未交单鱼按每条15分钟训练回收；每饵约3.844726分钟（春）/3.433356分钟（海）','每饵15分钟训练加速，X3估值$0.400000'],
        ['总榜积分','Point×旧竿1～2倍，独立于旧交单币','累计获得币即排行积分，基础2.2～3.125分；同一份币不重复估值'],
        ['等级经验','每成功鱼+1；0/20/70/170/320/520/820/1320门槛','同左；只改变后续鱼池，不单独按美元再加一次'],
        ['图鉴首次返饵','每种首次3/5/10/20饵，重复不返；全64种最多392饵','保留旧图鉴时相同；固定池全未激活单抽L1期望3.2饵/L8 3.945313饵，非每次重复收益'],
        ['存钱罐 / BP / 榜奖','每鱼罐+2至40解锁$2.99买50饵，非免费2.5饵/鱼；BP/榜奖按达成门槛计','是否保留最终待定；不把付费资格、经验或争夺榜奖摊成固定每饵美元'],
        ['目标鱼','旧制没有本轮新三目标奖励','目标鱼奖励尚未定，未包含在基础值'],
        ['已核美元合计','待P2本项目美元锚，暂不报绝对值和返还率','$0.576～$0.650；不含图鉴/目标/阶段/BP/排名/购买礼包附赠']
    ],note='P2币与全部未交单鱼是“全部产出币留到期、未交单鱼最终回收”的路线；与已兑换奖励互斥，不能叠加。X3基础值是假设保留旧回收的改版条件模型，不是新机制已上线。')
    R.tab(s,['P2历史路线','每饵鱼币','币回收：通用分钟/饵','余鱼回收：训练分钟/饵','本项目美元收益公式'],[
        [x['period'],f(x['coin_per_bait'],6),f(x['universal_speed_minutes_per_bait'],6),f(x['training_speed_minutes_per_bait'],6),f(x['universal_speed_minutes_per_bait'],6)+' × U + '+f(x['training_speed_minutes_per_bait'],6)+' × T'] for x in p2
    ],note='U=P2每分钟通用加速的美元价，T=P2每分钟训练加速的美元价，均待P2锚点表确认；不能用X3的U/T代入。这样既保留已核产量，也明确缺的是单价。')
    R.tab(s,['等级','累计成功鱼门槛','期望Point=新币','币回收USD','鱼回收USD','基础合计USD/饵'],[
        [x['level'],x['threshold'],f(x['point_per_bait'],6),usd(x['coin_terminal_gems']/v['GPU']),usd(x['fish_terminal_gems']/v['GPU']),usd(x['known_loop_usd'])] for x in v['level_EV']
    ],note='仅X3本项目估值；不同等级是池状态条件，不能将L8直接用到开局全部鱼。已知鱼币路线约$0.176～$0.250，再加剩鱼$0.400。')
    R.tab(s,['X3档位','每批最大耗饵','判定区','币/积分/重量加成','L1 / L8每饵基础USD'],[
        ['无付费竿',1,'30%','均0','$0.576 / $0.650'],['$4.99 ×5',5,'30%','均0','$0.576 / $0.650'],
        ['$19.99 ×10',10,'30%','均0','$0.576 / $0.650'],['$49.99 自动','min(剩饵,50)','跳动画','均0','$0.576 / $0.650']
    ],note='新竿卖操作便利，不提高每饵基础收益；全购$49.99及新赠饵待最终内容。自动档手动仍上限10。图鉴去重及目标鱼按批结算可改变条件增量，不能把批量当每饵倍率。P2没有×5档，旧六档批量1/2/4/10/20/50。')
    R.paragraph(s,'失败事实：当前P2和X3代码均在成功领取/自动钓时扣饵，手动失败不扣饵；因此每实际耗用1饵的产出不再乘一次失败率。失败影响时间与完成次数。若未来改成失败白扣整批，须另用反事实敏感性；真人操作成功率未实测，30%判定区不是整局30%胜率。')
    R.tab(s,['失败也扣整批的反事实：L8','每点击命中假设','最终整批成功率','每尝试1饵USD'],[
        [x['rod'],pct(x['per_click_hit_assumption']),pct(x['batch_success_probability']),usd(x['known_gems_per_attempted_bait_if_failure_costs']/v['GPU'])]
        for x in v['failure_if_costs_scenarios'] if x['level']==8 and x['per_click_hit_assumption'] in [.3,.7]
    ],note='30%为随机点按情景、70%为敏感性情景，均不是实测真人数据。按批最高品质和Point联合计算，不丢失相关性。')
    packrows=[]
    for pid in range(4903077,4903085):
        x=next(z for z in v['pack_costs'] if z['game']=='X3' and z['pack']==pid)
        ys=[next(z for z in v['pack_costs'] if z['game']=='P2' and z['period']==period and z['pack']==str(pid-4903063+2013450053)) for period in ['春节','深海']]
        packrows.append([str(pid)+' / '+str(pid-4903063+2013450053),R.usd(x['usd']),f(x['bait'],2)+' / '+' / '.join(f(y['bait'],2) for y in ys),f(x['bait_per_usd'],3)+' / '+' / '.join(f(y['bait_per_usd'],3) for y in ys),usd(x['gross_usd_per_bait'])+' / '+' / '.join(usd(y['gross_usd_per_bait']) for y in ys),f(x['pure_loop_roi_L1'],3)+'～'+f(x['pure_loop_roi_L8'],3)+'×','P2待原生美元价'])
    R.tab(s,['X3 / P2礼包','售价USD','每包饵：X3 / 春 / 海','饵/USD：同序','毛成本USD/饵：同序','X3基础收益/成本','P2收益/成本'],packrows,
        note='81/71=$99.99补给：500饵，毛成本$0.199980/饵，X3纯基础返还2.880～3.250倍，成本/收益34.72%～30.77%。补给77～80每日各1、81每日10；82～84为X3固定/P2随机量，P2按历史到账均量。成本=整包现金÷直接鱼饵，不能先扣附赠美元再把附赠计入产出。')
    R.tab(s,['同口径单次玩法','鱼/直接材料USD','币兑换或回收USD','已知收益USD','现金毛成本USD','收益/成本','成本/收益'],[
        [x['game'],usd(x['direct_gems']/v['GPU']),usd(x['exchange_gems']/v['GPU']),usd(x['known_total_usd']),usd(x['cost_usd_per_entry']),f(x['pure_loop_return'],3)+'×',pct(x['cost_over_return'])] for x in v['one_entry_comparison']
    ],note='此表四行均为X3，用X3自己的同一美元价本；P2尚无可比绝对值。福箱1521钥匙$99.99/400、老虎机11-05修正参考币$99.99/500、钓鱼旧补给饵$99.99/500。零初始币、有限商店E[f(C)]，不含购买附赠/阶段/BP/图鉴/排名。福箱有未估值皮肤5304702，故仅已知材料下界；老虎机为修正参考，非已上线。')
    R.paragraph(s,'X3鱼币不只按一个货架倒推：技能书档约$0.064/币，金头优惠约$0.033333/币，一小时加速约$0.026667/币，已知最高硬木优惠约$0.066665/币；旧回收每币3分钟通用加速约$0.080/币。因此已知材料范围内留币回收更优。专属主城/装饰缺价保留未知，不按0，也不声称回收优于所有专属效用。')

    a=next(z for z in R.sections if z['key']=='bait-appendix')
    a.update(title='单鱼饵收益：美元口径与算法附录',intro='跨项目结论只采用各项目独立美元锚。原有X3内部钻值计算保留在原始证据文件供审计，不再作为P2/X3共同价值单位。',blocks=[])
    R.tab(a,['项目/状态','估值源与公式'],[
        ['X3已核','sources/per_bait/整活动价值复核.json及官方完整道具价值摘录.json；仅在X3内部按其官方换算转美元。通用分钟$0.0266666，训练分钟$0.0266667；币$0.0799998，鱼$0.4。'],
        ['P2待核','P2手册规定道具锚点价值表“$100量级”：单价=100/对应数量。表ID11_Lt3X-HPcuS9U9VQKbYMHDJkB7ROwXw5Xpgi5uMkwk，道具锚点价值页。2026-11-06认证读取401 invalid_grant；空返回不是价值0。'],
        ['旧跨项目绝对值撤回','前版P2 861～909钻及据此折算美元、P2返还率均是X3替代价值，撤回为P2自身美元结论；evidence/per_bait_value.json保留为旧模型及X3计算底稿，不作为新的P2估值真源。'],
        ['新结果真源','evidence/per_bait_native_usd.json；P2美元单价、总值、返还率均为null，明确不拿X3价格回填。tools/usd_report.py在render_final最后应用，防止重渲染恢复旧结论。'],
        ['各鱼概率','p_i=对应池权重/总权重；E[Point]=Σp_iPoint_i；旧制交单币依赖订单匹配和旧竿，不等于逐鱼Point。逐鱼概率表如下。'],
        ['新基础USD','X3每饵=每鱼15分钟训练的美元价值+E[Point]×每币3分钟通用加速的美元价值。P2同理先回到其物理产出，再代P2各自U/T。'],
        ['资产互斥','旧交单鱼消失，不能再回收。全部未交单鱼是最终鱼回收上限路线；已兑币奖励与留币回收互斥，不能加两遍。'],
        ['图鉴','未激活集合U、固定池批量N：返饵/饵=Σ[1−(1−p_i)^N]×首次返饵_i/N。条件增量；若按未用饵回收价值计，不再追加这些饵钓鱼的二次收益。'],
        ['失败情景','现有代码失败不扣饵。反事实扣整批时S(h,k)=1/[1+((1−h)/h)^k]，h=.5时S=.5，k=整批最高品质+1。按最高品质与Point联合分布计算，不用均值乘均值。'],
        ['有限兑换','对每个实际币数c分别求有限商店最优整数兑换及余币回收f(c)，再求E[f(C)]，不是f(E[C])；未知物不当0，已知材料下界单列。'],
        ['成本','毛现金成本=包现金/直接饵；收益/成本与其倒数分别列。附赠只在含附赠一列加一次，P2附赠缺本项目单价仍待核。']
    ])
    R.tab(a,['P2历史最高已购竿','每批上限','币/分倍率','春节币/饵','深海币/饵','美元/饵'],[
        [i,int(R.M['rods'][i-1]['MaxCatchCount']),f(R.M['rods'][i-1]['coin_per_order_factor'],1),*[f(next(z for z in v['P2_historical_by_rod'] if z['p']==q and z['rod']==i)['coin_per_bait'],6) for q in ['春节','深海']],'待P2美元价'] for i in range(1,7)
    ],note='按全窗口最高已购竿归群，包含购买前行为，不是使用这根竿的因果收益。旧判定区30/35/40/45/50/60%，币与积分倍率1/1.2/1.4/1.6/1.8/2，重量下限提升0/3/6/9/12/15%。日期服段见首节。')
    R.tab(a,['P2期次','产鱼=耗饵','交单消耗鱼','窗内已回收鱼','全部未交单鱼','已兑物可再加到留币路线？'],[
        [x['period'],x['fish_produced'],x['fish_submitted'],x['fish_recycled_in_window'],x['non_submitted_fish'],'不可，同一币的互斥去向'] for x in v['P2_historical_aggregate']
    ])
    R.tab(a,['X3商店','实物','数量 / 币','限购','实物单价USD','每币USD'],[
        [x['id'],x['x3_name'],str(x['x3_quantity'])+' / '+str(x['x3_price']),x['x3_limit'],'待估' if x['known_unit_gems'] is None else usd(x['known_unit_gems']/v['GPU']),'待估' if x['gems_per_coin'] is None else usd(x['gems_per_coin']/v['GPU'])] for x in v['fish_shop']
    ],note='此表只用于X3。回收约$0.08/币高于所有已知材料档；不能把这些X3美元价复制给P2。')
    R.tab(a,['游戏/期次','礼包','直接饵','现金USD','饵/USD','毛成本USD/饵','纯玩法返还','附赠已知USD','X3 L8含附赠返还'],[
        [x['game']+'/'+x['period'],x['pack'],f(x['bait'],3),R.usd(x['usd']),f(x['bait_per_usd'],5),usd(x['gross_usd_per_bait']),f(x['pure_loop_roi_L1'],4)+'～'+f(x['pure_loop_roi_L8'],4)+'×' if x['game']=='X3' else '待P2美元价',usd(x['direct_package_known_gems']/v['GPU']) if x['game']=='X3' else '待P2美元价',f(x['package_plus_loop_roi_L8'],4)+'×' if x['game']=='X3' else '待P2美元价'] for x in v['pack_costs']
    ],note='旧等级包有等级门槛、旧买竿包同时卖权益、存钱罐有解锁门槛，不是无限纯饵折扣。BP付费增量275饵需2000XP全达成，$9.99/275=$0.036327/增量饵；免费50不并入付费数量。')
    a['blocks'].append(fish_table)
    R.tab(a,['复算证据','内容'],[
        ['evidence/per_bait_native_usd.json','最新独立美元口径，P2缺价null，不用X3换算回填'],
        ['evidence/p2_usd_anchor_access_20261106.json','P2本次锚点表认证401证据；不是认为表空或物品值0'],
        ['tools/per_bait_value.py、evidence/per_bait_value.json','原始产量和X3价本计算底稿；旧P2美元推断已撤回'],
        ['tools/render_final.py → usd_report.py','MD/HTML同源最终渲染，主展示USD；内部钻价只留证据账'],
        ['evidence/单鱼饵收益_美元修订验收.json','本轮美元修订独立验收，替代前版跨项目价本结论']
    ])
