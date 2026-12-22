"""P2 OAuth恢复后，只按P2原生$100量级补齐收益，保留路线边界。"""
import json,hashlib

def apply(R):
    root=R.ROOT
    src=root/'sources/p2/value_anchor_20261106_authorized.json'
    raw=json.loads(src.read_text('utf-8'))
    assert raw['status']=='READ_SUCCESS' and raw['tab']=='道具锚点价值'
    book={r[0]:(n,r) for n,r in enumerate(raw['rows'],1) if r and r[0].isdigit()}
    def value(i):
        n,r=book[str(i)]
        q=float(r[3]);assert q>0
        return 100/q
    u=value(11111101);fish=value(11111154);t=fish/15;coin=3*u
    assert abs(value(11111156)/60-t)<1e-12
    old=json.loads((root/'evidence/per_bait_value.json').read_text('utf-8'))
    native=json.loads((root/'evidence/per_bait_native_usd.json').read_text('utf-8'))
    native['P2']['unit_values']={'universal_minute_usd':u,'training_minute_usd':t,
                                'fish_currency_usd':coin,'residual_fish_usd':fish}
    native['P2']['source']='P2原生道具锚点价值表$100量级；单价100/量级。11111101第47行=15720，11111154第91行=1048；2026-11-06 OAuth恢复后只读快照。'
    native['P2']['access_status']='AUTHORIZED_READ_SUCCESS'
    native['P2']['source_snapshot']=str(src.relative_to(root))
    native['P2']['source_sha256']=hashlib.sha256(src.read_bytes()).hexdigest()
    native['P2']['valuation_scope']='Historical all-earned-coins plus non-submitted-fish retirement route; not actual redeemed value, full event EV, or optimal finite-shop policy.'
    totals={}
    for x in native['P2']['historical']:
        original=next(y for y in old['P2_historical_aggregate'] if y['period']==x['period'])
        x.update(coin_recovery_usd_per_bait=x['coin_per_bait']*coin,
                 fish_recovery_usd_per_bait=original['non_submitted_fish']/original['bait']*fish)
        x['usd_per_bait']=x['coin_recovery_usd_per_bait']+x['fish_recovery_usd_per_bait']
        x['usd_return_ratio']=x['usd_per_bait']/(99.99/500)
        x['cost_basis']='99.99USD/500bait gross cash cost; historical mixed-player route, not buyer-specific causal ROI'
        totals[x['period']]=x
    shop=[]
    for x in R.M['exchange']:
        n,row=book[str(x['p2_item'])];price=value(x['p2_item'])
        shop.append({**x,'native_usd_per_item':price,'native_usd_per_coin':price*x['p2_quantity']/x['p2_price'],
                     'anchor_row':n,'anchor_name':row[1],'hundred_usd_quantity':float(row[3])})
    native['P2']['shop']=shop
    profitable=[z for z in shop if z['native_usd_per_coin']>coin]
    native['P2']['shop_above_recovery']=[z['p2_id'] for z in profitable]
    native['P2']['finite_shop_surplus_upper_scope']='Current full20-offer shop, same player with sufficient9040coins and all limits unused; not a historical Spring promise or a per-bait linear reward.'
    native['P2']['finite_shop_surplus_upper_usd_per_player']=sum((z['native_usd_per_item']*z['p2_quantity']-z['p2_price']*coin)*z['p2_limit'] for z in profitable)
    actual=[]
    for period in ['春节','深海']:
        gains=[z for z in R.J('exchange_items') if z['p']==period and z['change_type']=='1']
        amt=sum(value(z['asset_id'])*z['qty'] for z in gains)
        actual.append({'period':period,'actual_exchanged_items_native_usd':amt,
                       'per_bait':amt/totals[period]['bait'],
                       'scope':'shop exchanged items only, not full event; mutually exclusive with holding those coins to retirement'})
    native['P2']['actual_exchanged_items']=actual
    native['supersedes']='Earlier P2 cross-project X3 replacement values remain withdrawn. The temporary missing-native-price state is resolved using P2 own authorized anchor snapshot.'
    native['target_mechanism_user_confirmation']='2026-11-06用户确认：沿用P2同一套三目标机制，只把手动提交改为钓到自动达成；本句不擅自推导奖励金额、鱼消耗或回收规则。'
    native['comparison_limit']='P2 historical currency already contains old submission rewards. X3 displayed values include only direct Point currency and assumed residual-fish retirement, excluding automatic three-target rewards; these are not like-for-like full unit returns.'
    (root/'evidence/per_bait_native_usd.json').write_text(json.dumps(native,ensure_ascii=False,indent=2),'utf-8')
    manifest={'source':raw['source'],'tab':raw['tab'],'range':raw['range'],'captured_utc':raw['captured_utc'],
              'local':str(src.relative_to(root)),'sha256':native['P2']['source_sha256'],
              'unit_anchors':[{'item':i,'row':book[str(i)][0],'raw':book[str(i)][1],'usd':value(i)} for i in [11111101,11111154,11111156]]}
    (root/'evidence/p2_native_usd_source_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),'utf-8')
    f=R.num
    usd=lambda x:'$'+f(x,6)
    s=next(x for x in R.sections if x['key']=='unit-bait')
    s['intro']='统一看美元：P2、X3分别按各自道具美元价值表估值，不共用钻石换算率或跨项目物品单价。P2历史：春节2026-01-20～01-27（147观察服）、深海2026-06-24～07-01（143观察服）；P2美元锚2026-11-06授权后读取。'
    s['blocks'][0]['text']='P2按自己的美元锚，历史“留币及余鱼回收”路线为每饵$0.410907～$0.433788；X3已定改版保留旧回收的基础收益为每饵$0.576～$0.650。两项均未包含图鉴/阶段/BP/排名等条件奖励，P2历史混合竿与X3等级截面也不是同一状态，不能当完整活动返还排序。前版P2套X3价本的绝对值现撤回作为跨项目价值结论。'
    s['blocks'][1]['text']='P2美元表已恢复读取：1分钟通用加速11111101的$100量级为15,720，单价$0.006361323；15分钟训练加速11111154为1,048，单价$0.095419847。故P2每币回收3分钟通用加速值$0.019083969，每条剩鱼回收值$0.095419847。X3同类产出用X3自己价本，绝不借这些单价；美元均指游戏内物资估值，非可提现收益。'
    for b in s['blocks']:
        if b['type']!='table':continue
        h=b['headers']
        if h[0]=='每实际耗用1饵':
            for row in b['rows']:
                if row[0]=='币的最终物资':row[1]='每币3分钟通用加速；P2本项目值'+usd(coin)
                if row[0]=='已核美元合计':row[1]='春'+usd(totals['春节']['usd_per_bait'])+' / 海'+usd(totals['深海']['usd_per_bait'])+'（留币+余鱼回收路线）'
            b['note']+=' P2当前美元表中部分卡包/涂饰/装饰兑换效率高于回收但有限购，未加在此路线里；因此该值不是P2最优兑换或完整玩法EV。'
        elif h[0]=='P2历史路线':
            for row in b['rows']:row[-1]+=' = '+usd(totals[row[0]]['usd_per_bait'])
            b['note']='U=P2通用分钟美元价$0.006361323，T=P2训练分钟美元价$0.006361323，分别由11111101和11111154独立锚核实。公式只针对该物理回收路线，不能用X3单价代入。'
        elif h[0]=='X3 / P2礼包':
            h[-1]='P2回收路线收益/成本：春 / 海'
            for row in b['rows']:
                pid=int(row[0].split('/')[0].strip());tpl=str(pid-4903063+2013450053)
                row[-1]=' / '.join(f(totals[q]['usd_per_bait']/next(z['gross_usd_per_bait'] for z in old['pack_costs'] if z['game']=='P2' and z['period']==q and z['pack']==tpl),3)+'×' for q in ['春节','深海'])
            b['note']+=' P2为同一历史回收路线除该包毛成本，非该包买家的因果ROI。'
        elif h[0]=='同口径单次玩法':
            for q in ['春节','深海']:
                x=totals[q]
                b['rows'].append(['P2历史'+q+'：回收路线',usd(x['fish_recovery_usd_per_bait']),usd(x['coin_recovery_usd_per_bait']),usd(x['usd_per_bait']),usd(99.99/500),f(x['usd_return_ratio'],3)+'×',R.pct(1/x['usd_return_ratio'])])
            b['note']='所有行均以美元显示，各项目使用自己的单价。福箱/老虎机/钓鱼前四行为X3；后两行P2为历史留币+余鱼回收路线，未优化有限商店，不代表完整事件EV。福箱1521钥匙$99.99/400，老虎机11-05修正参考币$99.99/500，P2/X3补给饵$99.99/500。零初始币的X3有限商店用E[f(C)]；均不含购买附赠/阶段/BP/图鉴/排名。福箱有未估值皮肤5304702，仅已知材料下界；老虎机修正参考非上线声明。'
    R.paragraph(s,'P2与X3的商店结论不同：P2币回收约$0.019084/币；P2白色卡包约$0.045/币（12币、限20），涂饰约$0.032/币（125币、限60），装饰约$0.025/币（800币、限1），绿色卡包约$0.0216/币（25币、限20），均高于回收。能否买、已买多少及剩余预算决定额外价值，不能用最高单价乘全期所有币，更不能把已兑物再加回同一币的回收路线。')
    a=next(x for x in R.sections if x['key']=='bait-appendix')
    for b in a['blocks']:
        if b['type']!='table':continue
        if b['headers'][0]=='项目/状态':
            for row in b['rows']:
                if row[0]=='P2待核':row[:]=['P2已核',native['P2']['source']+'认证快照sources/p2/value_anchor_20261106_authorized.json；旧401仅保留排障历史，不代表当前访问状态。']
                elif row[0]=='新结果真源':row[1]='evidence/per_bait_native_usd.json；P2单价、历史路线合计及返还已按P2自身锚补齐。原先null为授权恢复前的阶段状态，现已解除。'
                elif row[0]=='成本':row[1]='毛现金成本=包现金/直接饵；收益/成本与其倒数分别列。附赠只在含附赠一列加一次；P2本表未展开附赠，不将其重复抵扣成本。'
        elif b['headers'][0]=='P2历史最高已购竿':
            b['headers'][-1]='仅币回收USD/饵：春 / 海'
            for row in b['rows']:
                row[-1]=' / '.join(usd(next(z['coin_per_bait'] for z in old['P2_historical_by_rod'] if z['p']==q and z['rod']==row[0])*coin) for q in ['春节','深海'])
            b['note']+=' 本表仅币路线，未加组内余鱼、条件奖励或更优兑换。'
        elif b['headers'][0]=='游戏/期次':
            for row,x in zip(b['rows'],old['pack_costs']):
                if x['game']=='P2':
                    row[6]=f(totals[x['period']]['usd_per_bait']/x['gross_usd_per_bait'],4)+'×（回收路线）'
                    row[7]='本表未展开附赠';row[8]='本表未展开附赠'
        elif b['headers'][0]=='复算证据':
            for row in b['rows']:
                if row[0]=='evidence/per_bait_native_usd.json':row[1]='最新独立美元口径；P2已由本项目$100量级补齐。'
                if row[0]=='evidence/p2_usd_anchor_access_20261106.json':row[1]='授权恢复前401的排障记录；当前已成功读取，见p2_native_usd_source_manifest.json。'
    R.tab(a,['P2商店ID','P2道具','数量 / 币','限购','P2单物USD','P2 USD/币','是否高于币回收','原锚表行'],[
        [z['p2_id'],z['anchor_name'],str(z['p2_quantity'])+' / '+str(z['p2_price']),z['p2_limit'],usd(z['native_usd_per_item']),usd(z['native_usd_per_coin']),'是' if z['native_usd_per_coin']>coin else '否',z['anchor_row']] for z in shop
    ],note='P2原生$100量级直接估价，未套X3单价。商店为当前源表，非历史两期版本冻结；有限额度的优惠不能按最高价线性外推。回收路线仍是可复查基础路线，非最优全事件收益。')
    R.tab(a,['P2期次','历史实际已兑物USD','按耗饵摊USD/饵','是否再加到留币回收'],[
        [z['period'],usd(z['actual_exchanged_items_native_usd']),usd(z['per_bait']),'否，同一币的互斥去向'] for z in actual
    ],note='实际已兑物按P2当前原生锚表复估，包含该表已标价的外显/自选箱；只是商店出口，不含全部活动奖励，也不代表所有币留存回收价值。')

    # 用户澄清：三目标继承P2；让读者先看懂这行只是回收估值。
    R.paragraph(s,'三目标机制已确认：沿用P2同一套三目标，只把“手动提交”改为“钓到自动达成”。此前把它说成P2没有的新三目标不准确，现修正。当前P2历史币已经含旧交单收入，X3展示值却尚未计入自动三目标奖励，所以这两列还不是同范围的完整单饵收益，不能直接据此判断哪边更划算。')
    s['blocks'].insert(2,{'type':'table','title':'“回收路线估值”怎么相加','headers':['例子','鱼币回收价值','剩鱼回收价值','每饵相加约为'],
        'rows':[['X3等级1','2.2币 × $0.080/币 ≈ $0.176','假设1条鱼保留并回收 × $0.400/条 = $0.400','$0.576'],
                ['X3等级8','3.125币 × $0.080/币 ≈ $0.250','同上 $0.400','$0.650'],
                ['P2春节历史平均','21.448924币 × $0.019084/币 ≈ $0.4093','未交单鱼平均约0.256315条 × $0.095420/条 ≈ $0.0245','$0.4338']],
        'note':'算的是“实物数量×该项目美元单价”，没有扣鱼饵购买成本。X3每鱼$0.400依赖鱼仍保留且可回收；取消提交按钮本身不能证明这项必然保留。X3自动三目标奖励尚未计入本表。'})
    for b in s['blocks']:
        if b['type']!='table' or b['headers'][0]!='每实际耗用1饵':continue
        for row in b['rows']:
            if row[0]=='已核美元合计':row[0]='仅回收路线估值/饵'
            elif row[0]=='目标鱼':
                row[1]='P2原有三目标，手动提交结算；历史交单币已反映其收入'
                row[2]='沿用P2三目标，钓到自动达成；对应奖励尚未纳入当前展示值'
            elif row[0]=='鱼':row[2]='取消手动提交；当前估值假设鱼仍保留、可回收，实际自动结算的鱼消耗需与实现一致'
    q=next(z for z in R.sections if z['key']=='questions')
    for b in q['blocks']:
        if b['type']!='table':continue
        for row in b['rows']:
            if row[0]==4:
                row[1]='已确认三目标沿用P2，只改成钓到自动达成；按P2原规则核对抽取与刷新'
                row[2]='属于继承核对，不再当新机制要求用户重定；计算时要把自动三目标奖励补入'
