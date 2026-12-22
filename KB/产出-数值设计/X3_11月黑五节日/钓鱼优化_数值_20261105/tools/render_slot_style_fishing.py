"""正式报告当前入口：礼包单价→单饵EV/返还→福箱老虎机→路径→分配/体验→BP与交接。"""
from pathlib import Path
import json,hashlib,ast,html,re
import markdown
from bs4 import BeautifulSoup
from token_value_basis import coin_reference_usd,legacy_speedup_valuation
from free_paid_experience_report import md_section as experience_text
from shop_roi_20261109 import enrich,md_section as shop_roi_text
from shop_benchmark_20261109 import enrich as enrich_benchmark,md_section as benchmark_text,render_review
from shop_uniform_20261109 import enrich as enrich_uniform,md_section as uniform_text,render_piece

ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'收口_20261109/按老虎机重组_1749'

def report(d):
    price=d['bait_cash_benchmark']['cost'];ref=d['currency']['pro_rata_usd_per_coin'];parts=[]
    def table(head,rows):
        s=['| '+' | '.join(head)+' |','| '+' | '.join(['---']*len(head))+' |']
        s += ['| '+' | '.join(str(x).replace('|','／').replace('\n','；') for x in row)+' |' for row in rows]
        return '\n'.join(s)+'\n\n'
    def section(key,label,title,body):parts.append({'key':key,'label':label,'title':title,'md':'## '+title+'\n\n'+body})
    b='鱼饵9201070是入场物，对应老虎机入场币；鱼币9201077是钓后兑换币，对应勋章。当前礼包直接给鱼饵，不直接给鱼币。下面先列真实毛采购价，第二节再按产出反推每饵期望价值，最后算返还率。\n\n'
    b+='每组前缀是一条独立例子，7日登录14＋BP免费50只计一次；64饵是整期可领基础，不是D1预领。静态表不计状态相关的首次图鉴返饵；它只在实际路径累计成本里计。整包还含钻石/VIP/权益，毛成本不减赠品，也不是鱼饵独立标价。\n\n'
    for group in d['ledgers']:
        b+='### '+group['title']+'\n\n'
        b+=table(['礼包ID／当次','当档实付','鱼饵数量','饵／美元','边际毛成本／饵','合法累计前缀：实付／总饵','含免费部分的累计均价／饵'],[
            [r['sku']+'／'+r['name'],f"${r['cents']/100:.2f}",r['bait'],'免费领取' if r['units_per_usd'] is None else f"{r['units_per_usd']:.5f}",f"${r['marginal_cost']:.6f}",f"${r['prefix_cash']:.2f}／{r['prefix_bait']}饵",f"${r['prefix_average']:.6f}"] for r in group['rows']])
        if group['key']=='achievement':b+='成就每档需先成功20／70／170／320／820／1320鱼。上述前缀在不借首次返饵的保守条件下，真实插入补给并计现金，保证累计可用饵足够到门槛；补给并非免费。此为可执行例子，不是最低现金攻略。\n\n'
        if group['key']=='bp_pig':b+='BP的275饵按等级领取，表中为期末满级累计；存罐需先成功20鱼。两项均付费，BP免费50已在64里，不能再加一次。\n\n'
    b+='### 全来源实际累计均价：免费、首返和付费一起对账\n\n'
    b+=table(['路径','实付USD','免费基础饵','首次返饵均值','付费到账饵','实际钓鱼数','累计实付／实际消耗饵','累计饵／美元'],[
        [z['label'],f"${z['cash_cents']/100:.2f}",64,f"{z['rebate_bait']:.3f}",f"{z['paid_bait']:.3f}",f"{z['fish']:.3f}",f"${z['gross_cost_per_consumed_bait']:.6f}",'免费来源' if z['bait_per_usd'] is None else f"{z['bait_per_usd']:.5f}"] for z in d['paths'].values()])
    b+='各行实际现金含鱼竿/BP/罐/成就/补给；首次返饵已用于再钓，不再追加“未用返饵回收值”。各组前缀互为备选，不能把多组的64免费叠加。\n\n'
    b+='### 统一美元标尺和其他代币\n\n'
    b+=table(['对象','本稿统一口径','来源/边界'],[
        ['鱼币9201077',f"共同金属标尺：${ref:.6f}/币＝16.32钻/币",'钓鱼850106：1250币换34金属，金属600钻/个；限38份'],
        ['老虎机/福箱兑换勋章','$0.048/枚＝24钻/枚','3791010/135710：25枚换1金属600钻，限100；同款物品同价本，不把两种币说成互通'],
        ['鱼饵9201070',f"首档额外采购毛价${price:.6f}/饵；内在期望随等级/竿/目标状态而变，见第2节",'4903077=$4.99/25饵；不能拿现金价替代期望产出价值'],
        ['鱼币其他出口',f"通用加速参考${d['alternative_speedup_anchor']['pro_rata_usd_per_coin']:.6f}/币；回收${d['coin_recovery_usd']:.6f}/币",'本次主横比改用同款金属；其他出口不混入主表'],
        ['未用鱼饵回收',f"1钻=${d['unused_bait_recovery_usd']:.3f}/饵",'已用饵不再回收；鱼本身无回收奖励；币回收1冒险阅历'],
        ['定向辅助9201071','无独立价；礼包现金不强拆给它','替换一条鱼仍耗饵，实际路径含辅助，固定等级对照无辅助'],
        ['纪念卡/皮肤互动道具',f"320/800/2800币的金属用途成本等值${320*ref:.4f}/${800*ref:.4f}/${2800*ref:.4f}",'独立资产价/互动效果未核，单列兑换成本，不当成材料价加入主池'],
        ['鱼竿/英雄皮肤','三档$4.99/$19.99/$49.99，全购$49.99，逐档合$74.97','渠道整包价，不是皮肤/竿单品独立价；最高竿/全购附皮肤'],
        ['BP经验/累计积分','进度或排行值，不是第二份兑换币','2000XP满BP；获得币同额计累计分，兑换不扣分，不重复计资产']])
    b+='统一价本为500钻/$，金属55101按已核钻店30023的600钻，技能书19003=1000钻、信物52003=5000钻、小时加速11004=800钻。金属按整份及限购兑现，16.32钻是主玩法横比标尺，不是全钱包无限兑换价。\n\n'
    section('price','代币单价','1. 代币单价：每档毛价与合法累计均价',b)
    b='**主玩法单饵期望＝普通鱼币价值＋单目标基础奖价值＋集齐奖价值；主玩法返还率＝单饵期望美元÷第1节所选毛采购成本。**单次单位是1鱼饵，不是点一次×50按钮；一批期望另列。\n\n'
    b+='固定等级锁池，三目标不重复、每种一批只算一次、一批最多完成一轮；新命中目标扣一条普通售价。用完整循环求平均，精确处理整批取整（1.2/1.6倍率用模5分布）；不把轮均值直接平分成每条固定发奖。下表假设已拥有对应鱼竿、无辅助、100%成功，不用判定区当真人成功率。\n\n'
    b+='主表含普通和三目标币；不含图鉴首返、图鉴/阶段卡与信物、皮肤、BP实物、礼包钻石/VIP、累充及榜奖。首次返饵只进入全来源可消耗饵数，不能再折回收价值加在这里。**这与老虎机“主池材料返还率”对应，不是完整礼包或整活动ROI。**\n\n'
    b+=table(['等级／模式','普通币/饵','基础奖币/饵','集齐币/饵','总币/饵','单饵期望USD','一批期望USD','毛成本/饵','主玩法返还率'],[
        [str(z['level'])+'级／'+z['mode'],f"{z['ordinary_coin_per_bait']:.4f}",f"{z['base_coin_per_bait']:.4f}",f"{z['completion_coin_per_bait']:.4f}",f"{z['total_coin_per_bait']:.4f}",f"${z['expected_usd']:.6f}",f"${z['expected_usd']*z['batch']:.6f}",f"${price:.6f}",f"{z['main_return']:.2%}"] for z in d['pool_ev']])
    b+='固定等级是机制横比，不代表玩家一直停在该级；真实7日路径会跨级、用辅助，并可能在未集齐的一轮结束，因此用第4节的实际账，不能直接拿本表乘一期鱼饵。鱼竿购买现金未放进本表额外买饵的单位价，已全额进入第4节实付。\n\n'
    b+='### 与未用鱼饵回收面值放一起看\n\n'
    selected=[z for z in d['pool_ev'] if z['level']==1 and z['mode'] in ['免费竿·单条','最高竿·手动单条','最高竿·50条']]
    b+=table(['1级情景','使用1饵主玩法材料期望','不使用而回收的钻石面值','材料层面差额'],[
        [z['mode'],f"${z['expected_usd']:.6f}",f"${d['unused_bait_recovery_usd']:.3f}",f"${z['expected_usd']-d['unused_bait_recovery_usd']:+.6f}"] for z in selected])
    b+='未用饵终值现为$0.002，旧“部分玩法低于$0.40回收”的判断作废；图鉴、皮肤、卡和操作便利另有未完全定价的效用。20:38用户已将未用饵终值改为1钻（R2100），旧200钻作废。\n\n'
    section('ev','单饵期望与返还','2. 单饵期望与主玩法返还率',b)
    base=next(z for z in d['pool_ev'] if z['level']==1 and z['mode']=='免费竿·单条')
    b='按参考原稿的同款神秘金属标尺，三边都用600钻/金属、500钻/$。兑换数量/价格不同，所以鱼币是16.32钻/币，另两边勋章是24钻/枚；不是给三种不同货币硬套同一单价。\n\n'
    b+=table(['玩法/版本','单次主玩法材料期望USD','首档实付／入场物','毛成本/次','主玩法返还率','状态'],[
        ['钓鱼·1级免费竿单条',f"${base['expected_usd']:.6f}",'$4.99／25饵',f"${price:.6f}",f"{base['main_return']:.2%}",'固定等级完整三目标循环，100%成功'],
        *[[z['name'],f"${z['ev_usd']:.6f}",f"${z['cash']:.2f}／{z['quantity']}枚",f"${z['cost']:.6f}",f"{z['main_return']:.2%}",z['status']] for z in d['benchmarks']]])
    b+=table(['对照基准','钓鱼每次期望美元差额','返还率差（百分点）','返还率相对差'],[
        [z['name'],f"${z['fishing_ev_difference']:+.6f}",f"{z['fishing_return_difference_pp']:+.2f}",f"{z['fishing_return_relative_difference']:+.2%}"] for z in d['benchmarks'][:2]])
    b+='结论带条件：以上1级单条钓鱼比两者更紧；高档竿手动、批量和后期等级的差异见第2节。只把同一整轮总奖分成基础50%/集齐50%，不会显著提高完整循环返还率；改变总盘需要用户另定。老虎机当前主链25币，不用已废弃的80%削币案作“现行”比较；抢购30是v3推荐，未落配置。\n\n'
    b+='### 同类兑换物逐档对照\n\n'
    b+=table(['同款物品','钓鱼：数量／价／限购','老虎机/福箱：数量／价／限购','用途'],[
        ['神秘金属55101','34／1250鱼币／38','1／25勋章／100','本稿共同物品标尺，单位美元相同'],
        ['传奇技能书19003','4／125鱼币／60；8／250鱼币／50','1／20勋章／300','不能只比较币数，币的产速与兑换数量也不同'],
        ['万能传奇信物52003','1／300鱼币／30；1／400鱼币／100','1／100勋章／5；1／200勋章／100','折扣与常规档、限购分开']])
    b+='老虎机$0.70330736含主池与两种箱展开后的实物；福箱$0.779393581含每开一次固定1勋章。均不再加箱体本身，不含阶段/皮肤/BP/榜奖。采用参考稿当前详细对照证据，不沿用旧漏固定勋章或旧直接材料版本；历史4.25倍完整礼包面值也不当主玩法返还率硬上限。\n\n'
    section('compare','福箱/老虎机对照','3. 与老虎机、福箱按同一口径对照',b)
    current={'cases':d['paths'],'order':d['path_order'],'proposal':d['proposal'],'normal':d['normal'],'conditions':d['conditions']}
    exp=experience_text(current).replace('第0节','第1节')
    a=exp.index('### 总表：');c=exp.index('### 四、');e=exp.index('### 五、');s=exp.index('### 六、');end=exp.index('### 结论：')
    b='四条都是7日条件情景，100%成功、任务做满；付费增量相对同口径免费，不是真实X3订单均值。一般/优化都含所有购买现金，前置购竿和操作方式不同，不能把所有差异归因于奖励占比。\n\n'
    b+=table(['路径','实际现金','主玩法材料USD','实际累计毛价/饵','实际主玩法收益/饵','全来源主玩法返还率'],[
        [z['label'],f"${z['cash_cents']/100:.2f}",f"${z['gameplay_usd']:.4f}",f"${z['gross_cost_per_consumed_bait']:.6f}",f"${z['expected_gameplay_usd_per_bait']:.6f}",'免费无付费分母' if z['gameplay_return'] is None else f"{z['gameplay_return']:.2%}"] for z in d['paths'].values()])
    b+=exp[a:c]
    b+='### 兑换门槛预计美元：同一路线首次够币时已付多少\n\n'
    b+='先使用当日已解锁的免费饵、BP和实际首次返饵，再按第4节购包规则补缺口；不是拿币数乘单价当实付。下表为当前50%建议下已达门槛样本的平均现金，同时列到达率；未达样本不记作0美元。优化列沿102候选中整期总币最多的策略，不冒称各目标全局最低价。买别的商品后须扣同一余额，不能同时相加。\n\n'
    goals={320:'第一张低价卡',800:'800币档单件（独立选择）',2800:'互动道具单件',4960:'累计8张商店卡',6560:'累计10张商店卡',7760:'8张卡＋互动',9360:'10张卡＋互动'}
    goalrows=[]
    for goal,label in goals.items():
        cells=[]
        for key in ['optimal','general']:
            z=next(x for x in d['paths'][key]['cash_to_coin_goals'] if x['coin_goal']==goal)
            cells.append('本期未达' if z['mean_cash_usd_among_reached'] is None else f"${z['mean_cash_usd_among_reached']:.2f}；到达{z['reach_rate']:.2%}")
        goalrows.append([label,goal,*cells])
    b+=table(['兑换目标','累计需要鱼币','收益优化路线首次够币实付','一般路线首次够币实付'],goalrows)
    b+='两列均按上方具体购包顺序，免费已随时间和实际产出先计入；三目标定稿后再重算正式最低报价，旧17:18美元不套用。其他材料可兑档位见第7节完整货架，不以用途等值冒充实际采购报价。\n\n'
    section('paths','免费/付费路径','4. 免费、小额与中大额付费路径',b)
    section('experience','逐日体验曲线','5. 每日节奏、命中等待与逐批体验',exp[c:e].replace('### 四、四条路径的每日节奏、命中位置和逐批曲线','### 四种路径的逐日供给与首日曲线')+exp[end:exp.index('<details>')])
    b='每轮给3种不重复的目标鱼，钓到一种就自动打勾，给一次基础鱼币奖励。同一种鱼在同一批只算一次；其他普通鱼照常按Point给鱼币，推进目标的那条不再重复出售。集齐3种时，再给一份集齐大奖并刷新下一轮；一批最多完成一轮，新目标从下一批开始算。先看前一节的命中位置和收益曲线，再判断下面的奖励数量是否合适。\n\n'
    b+='用户已定基础三条合计50%、集齐另50%；数量仍供体验评审。奖励按本轮档位，而不是目标鱼自身品质。\n\n'
    p=d['proposal'];b+=table(['轮档/权重','第1基础','第2基础','第3基础','集齐另奖','整轮','基础/集齐比例','整轮金属参考USD'],[
        [name+'/'+str(w),p['first_two'][i],p['first_two'][i],p['last_base'][i],p['completion_extra'][i],p['round_total'][i],f"{p['base_total'][i]/p['round_total'][i]:.2%}／{p['completion_extra'][i]/p['round_total'][i]:.2%}",f"${p['round_total'][i]*ref:.6f}"] for i,(name,w) in enumerate([('稀有',100),('史诗',50),('传说',10)])])
    b+=exp[s:end].replace('### 六、看完体验，再评审50%建议','### 基础与集齐的等效普通鱼条数')
    b+='稀有例：海蚌11币、海星11币、鲭鱼基础12＋集齐34＝46币，整轮68；倍率前金属参考价值为'+f"${68*ref:.6f}。第三种1币尾差属于基础奖；史诗135不能整数精确对半，67/68待用户确认。\n\n"
    section('targets','三目标50%分配','6. 三目标：50%基础与50%集齐建议',b)
    b='### BP逐级：本档与累计分开\n\n当前20级、2000XP；免费0美元、付费9.99美元，按已达等级领，不把购买当成马上发275饵。每天其他任务290XP，钓1/5/10/20条另给10/50/100/200XP；不按每饵固定经验计算。\n\n'
    b+=table(['等级/累计XP','本档免费饵','免费累计饵','本档付费饵/辅助','付费累计饵/辅助','本档免费1h加速'],[
        [str(z['level'])+'/'+str(z['xp']),z['free_bait'],z['free_total'],str(z['paid_bait'])+'/'+str(z['paid_assist']),str(z['paid_total'])+'/'+str(z['assist_total']),z['free_accel_hour']] for z in d['bp_rows']])
    b+='免费50饵、付费275饵＋5辅助；免费另有10小时加速，属于BP实物，不再算主玩法单饵EV。存罐为成功20鱼后付费$2.99换50饵＋1503钻＋15个100VIP点数道具。六档成就是付费，不能算免费任务奖。\n\n'
    b+='### 累充：只计已核渠道\n\n钓鱼W2同窗累充、AO和礼包白名单尚待98/leader核实，当前不给它假设额外鱼饵/鱼币。旧100652/629钥匙模板只留历史，不放进本次主池或付费路径；对照老虎机v3时学习“本档/累计、白名单、BP付费计一次”的写法，不复制它的专属币数量或门槛。\n\n'
    b=benchmark_text(d['shop_benchmark'],uniform_text(d['shop_uniform']))+'\n\n'+shop_roi_text(d['shop_roi'])+'\n\n'+b
    b+='卡与互动各自独立资产价未核，不按0美元加进材料合计；完整货架有限总币容量为1,147,700币，不代表玩家都有需求。\n\n'
    b+='### 已定投放与实施边界\n\n'
    b+=table(['项目','沿已定稿的规则'],[
        ['鱼竿','4.99/19.99/49.99；判定区35/45/60%，币分×1.2/1.6/2，重量下限+3/9/15%；最高手动最多10、自动min(余饵,50)；只取最高不叠加'],
        ['纪念卡','成就6＋图鉴6＋商店10，上限22，升级20；商店320×3＋800×7，满级后不可兑换；不扩大成库存够升级就禁兑'],
        ['皮肤/互动','英雄皮肤只最高竿/全购；2800币限1位为新皮肤互动道具，正式ID、效果及前置由内容窗口交付'],
        ['图鉴/渔场','只保留21760001；32鱼种，图鉴10档到28种；移除30/32两档后不新增奖励线'],
        ['回收','未用饵1钻（R2100）；鱼无回收；鱼币→1008冒险阅历1；不要沿用旧每鱼200钻/鱼币3分钟加速'],
        ['程序/配置','币和累计分一次最高竿倍率；总榜不因兑换减分；满级禁兑服务端先拦扣币；GuildGift四竿包保持空']])
    b+='价格、数量和已定权益本次没有更改；三目标建议仍未落配置。98实施后在本人WT跑官方本地导表、核真实链路，数值/配置/运行状态分别验。完整活动ROI仍含未知资产效用与同窗未核，本报告只完成已知主玩法横比，不放行发布。\n\n'
    archived=(OUT/'历史_1748/正式值_给98_20261109.md').read_text(encoding='utf-8')
    fields=archived.split('## 1.',1)[1].split('## 2.',1)[0]
    fields=fields.split('\n',1)[1]
    b+='### 给98的已定字段完整对照\n\n'+fields+'\n\n'
    b+='### 来源和版本\n\n参考三份用户指定原稿：老虎机主文档的合法前缀/单抽EV、BP累充v3的本档累计写法、当前宝箱与福箱逐物对照。当前老虎机主链25币，v3推荐抢购30币未落；不用旧80%削币案。来源SHA和全部40行精算在本目录数值模型JSON，既有8192轨迹总账仍在免费付费体验_1722。\n\n'
    section('handoff','兑换ROI/BP/交接','7. 兑换货架ROI、BP与实施交接',b)
    return parts

def main():
    active=ROOT/'收口_20261109/ACTIVE_NUMERIC_POLICY.json'
    if active.exists() and json.loads(active.read_text(encoding='utf-8')).get('policy')=='COPY_BOX16_1754':
        from render_medal_alignment_20261109 import main as render_current
        return render_current()
    d=enrich_uniform(enrich_benchmark(enrich(json.loads((OUT/'数值模型.json').read_text(encoding='utf-8')))))
    render_review(d['shop_benchmark'],uniform_text(d['shop_uniform']))
    render_piece(d['shop_uniform'])
    (OUT/'数值模型.json').write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
    parts=report(d)
    title='# 钓鱼数值｜按老虎机口径重组 · 2026-11-09\n\n先看每档买入价，再看单饵期望与主玩法返还率；免费/付费、体验曲线和三目标建议共用第1节标尺。当前为用户评审稿，未改游戏配置。\n\n'
    md=title+'\n\n'.join(p['md'] for p in parts)
    (ROOT/'正式值_给98_20261109.md').write_text(md,encoding='utf-8')
    # Reuse the already approved slot-inspired paper/nav visual system, not old business sections.
    tree=ast.parse((ROOT/'tools/render_fishing_dashboard.py').read_text(encoding='utf-8'))
    css=next(ast.literal_eval(n.value) for n in ast.walk(tree) if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='css' for t in n.targets))
    css+='\n[hidden]{display:none!important}.tabs{scrollbar-width:thin}.stamp{max-width:none}svg text{font-family:Microsoft YaHei,sans-serif}@media print{[hidden]{display:block!important}.tabs{display:none!important}}'
    css+='\n.shop-roi-table{table-layout:auto;min-width:1200px}.shop-roi-table th:nth-child(n+2):nth-child(-n+7),.shop-roi-table td:nth-child(2),.shop-roi-table td:nth-child(3),.shop-roi-table td:nth-child(4),.shop-roi-table td:nth-child(6){white-space:nowrap}.shop-roi-table td:first-child{min-width:185px}.shop-roi-table td:last-child{min-width:260px}'
    buttons=''.join(f'<button type="button" role="tab" id="tab-{p["key"]}" aria-controls="panel-{p["key"]}" aria-selected="false">{html.escape(p["label"])}</button>' for p in parts)
    articles=[]
    for p in parts:
        soup=BeautifulSoup(markdown.markdown(p['md'],extensions=['tables','fenced_code']),'html.parser')
        for t in soup.find_all('table'):
            if any(h.get_text(strip=True)=='兑换ROI' for h in t.find_all('th')):t['class']=['shop-roi-table']
            if t.find('th') and t.find('th').get_text(strip=True)=='道具':t['style']='min-width:1100px;table-layout:auto'
            if 'table-wrap' not in t.parent.get('class',[]):t.wrap(soup.new_tag('div',attrs={'class':'table-wrap'}))
        articles.append(f'<article id="panel-{p["key"]}" role="tabpanel" aria-labelledby="tab-{p["key"]}" hidden>'+str(soup)+'</article>')
    js='''const tabs=[...document.querySelectorAll('[role=tab]')],panels=[...document.querySelectorAll('[role=tabpanel]')];
function show(i,hash=false){tabs.forEach((t,j)=>{t.setAttribute('aria-selected',String(i===j));t.tabIndex=i===j?0:-1;panels[j].hidden=i!==j;});if(hash)history.replaceState(null,'','#'+tabs[i].id.slice(4));}
tabs.forEach((t,i)=>{t.onclick=()=>show(i,true);t.onkeydown=e=>{let n=i;if(e.key==='ArrowRight')n=(i+1)%tabs.length;else if(e.key==='ArrowLeft')n=(i+tabs.length-1)%tabs.length;else if(e.key==='Home')n=0;else if(e.key==='End')n=tabs.length-1;else return;e.preventDefault();show(n,true);tabs[n].focus();};});
function route(){const i=tabs.findIndex(t=>t.id==='tab-'+location.hash.slice(1));show(i<0?0:i);}route();addEventListener('hashchange',route);
document.querySelector('#print-report').onclick=()=>print();let saved=[];addEventListener('beforeprint',()=>{saved=panels.map(p=>p.hidden);panels.forEach(p=>p.hidden=false);});addEventListener('afterprint',()=>panels.forEach((p,i)=>p.hidden=saved[i]));'''
    ev=d['pool_ev'][0];model=json.dumps(d,ensure_ascii=False).replace('</',r'<\/')
    content='<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>钓鱼数值 · 单价、期望与返还</title><style>'+css+'</style></head><body>'
    content+='<header><button class="print" id="print-report">打印全部</button><div class="eyebrow">X3 / FISHING / SLOT METHOD</div><h1>钓鱼数值<br>单价 → 期望 → 返还</h1><div class="stamp">同款金属统一标尺 · 50%为建议 · 配置未改</div><p>主玩法材料返还率与完整礼包ROI分开；入场鱼饵与兑换鱼币分开。先读价表，再看结论。</p><div class="header-metrics"><div><b>$'+f'{d["bait_cash_benchmark"]["cost"]:.4f}'+'</b><span>首档额外鱼饵毛成本/饵</span></div><div><b>$'+f'{ev["expected_usd"]:.6f}'+'</b><span>1级单条·主玩法期望/饵</span></div><div><b>'+f'{ev["main_return"]:.2%}'+'</b><span>同口径主玩法返还率</span></div></div></header>'
    content+='<main class="content"><nav class="tabs" role="tablist">'+buttons+'</nav>'+''.join(articles)+'<footer>参考老虎机主稿、BP累充v3与当前福箱展开；奖励数量仍待体验评审。全部单文件自包含。</footer></main><script id="slot-fishing-model" type="application/json">'+model+'</script><script>'+js+'</script></body></html>'
    target=ROOT/'正式值_给98_20261109.html';target.write_text(content,encoding='utf-8')
    meta={'panels':[p['key'] for p in parts],'html_sha256':hashlib.sha256(target.read_bytes()).hexdigest(),'md_sha256':hashlib.sha256((ROOT/'正式值_给98_20261109.md').read_bytes()).hexdigest(),'model_sha256':hashlib.sha256((OUT/'数值模型.json').read_bytes()).hexdigest()}
    (OUT/'生成记录.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(meta,ensure_ascii=False))

if __name__=='__main__':main()
