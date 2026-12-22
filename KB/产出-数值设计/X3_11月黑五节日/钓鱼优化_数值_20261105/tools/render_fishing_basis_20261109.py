"""18:46 report: delivered basis is sole source; models remain review-only."""
from pathlib import Path
import json,hashlib
from render_medal_alignment_20261109 import table
from render_bp_paths_20261109 import buys,chart
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'收口_20261109/基础表统一重算_1846'

def report(d):
 c=d['cases'];b=d['basis'];cat=b['catalog'];free=c['free'];parts=[]
 def add(key,label,title,body):parts.append({'key':key,'label':label,'md':'## '+title+'\n\n'+body})
 source=Path(b['basis_readme']).read_text(encoding='utf-8');sections={x.splitlines()[0]: '## '+x for x in source.split('\n## ')[1:]}
 def copy_section(prefix):return next(v for k,v in sections.items() if k.startswith(prefix))
 s='**唯一底数：独立基础收益表（80583a2）。本页直接引用它的第4、5表，不另算一套基础期望、鱼饵成本或返还率。下游方案模拟只在该底数上叠加已定50/50与待落表鱼竿权益。未修改TSV或代码。**\n\n'
 s+='**必须先看：不符清单#4、#5、#6、#8直接影响三目标。**第二渔场目标失效、低等级目标超发、现代码按鱼品质而非轮档发奖、批量丢目标效率，均在“旧值→基础表”页明列；#7还规定所有鱼照常拿Point、目标奖不乘竿。\n\n'
 s+=table(['最基础的问题','基础表答案','引用'],[['1鱼币值多少','$0.048＝24钻＝1勋章；$0.0267旧主口径作废','美元口径'],['一条鱼给多少','稀有2、史诗4、传说10、非凡50；满级普通鱼均值3.125币','表1/2'],['首次多给多少币','0币；额外鱼饵3/5/10/20，图鉴手动领，不吃任何竿加成','表1/2/不符#3/#12'],['现竿倍率','全部×1；ScoreBonusBp均0','表3'],['已确认但未落表倍率','低/中/最高×1.2/×1.6/×2，应写ScoreBonusBp=2000/6000/10000；最高取一次','表3；不改FishCoinBonusBp死字段'],['本批币怎么算','全部鱼ΣPoint×竿倍率，整批向下取整；目标基础/集齐另给且不乘倍率','表3/不符#7/#9'],['本期路径的渔场','只用碧海21760001；不把幽蓝目标失效当已修复','已定单场＋基础表#4']])
 s+='### 单条／×5／×10／×50的基础期望与鱼饵成本（逐字引用）\n\n以下三目标用原配置20/40/80/160＋集齐200，不能当成后面的50/50方案期望。表4中“11-09倍率”也只是倍率落表后的情景，不是已经生效。\n\n'
 for prefix in ['表4-A','表4-B','表4-C','表5']:s+=copy_section(prefix)+'\n\n'
 s+='### BP补充价表（原表5未列BP）\n\nBP4903085为$9.99，20级付费线275饵＋5辅助，免费线50饵；按全价仅摊到付费饵为$0.03633/饵（27.528饵/美元）。这是同源BP配置的补充成本，不替换基础表5、不扣钻石或其他赠品；旧提案240直接币已撤销。鱼竿和BP都按真实购买时点计费，BP鱼饵只随实际达级领取。\n\n'
 add('basis','唯一基础收益','先看基础值、期望、成本与返还率',s)
 s='**冲突以基础表为准；本轮不通过新造币倍率或额外赠币掩盖差异。**\n\n'
 diffs=[['旧币价主口径$0.0267','$0.048／币','基础表美元口径；所有后续美元统一引用'],['17:54/18:15：10 Point兑1币','1 Point给1币','普通鱼满级3.125币/条，不能保留0.3125'],['目标鱼不再拿普通Point','所有鱼都照常按Point给币','基础表#7；目标奖属于额外奖励'],['目标基础/集齐随竿乘×1.2/1.6/2','目标金额不乘竿倍率','基础表#7；只有Point部分吃ScoreBonusBp'],['三来源分子余数跨批保留','普通鱼按整批向下取整，无跨批余数','基础表#9；单条稀有2×1.2会取整为2'],['把已确认竿倍率当现配置','现配置全×1；待落表才×1.2/1.6/2','基础表3；文档分开显示'],['FishCoinBonusBp控制产币','ScoreBonusBp控制产币','基础表#2，旧字段不再读取'],['首次返饵值可能和产币混记','首次0币，只返3/5/10/20饵，不加成，图鉴领','基础表#3/#12，按FirstRewardID，不按死字段'],['17:54将各档目标改成每条1、完成3','本轮50/50按18:24已定68/135/270预算','来源是已授权方案，和基础表现配置20/40/80/160＋200分别展示'],['原6档成就包：10/28/55/113/283/563饵','基础表5的8个实际SKU：20/50/100/200/300/500/1000/1000','价格1.99/4.99/9.99/19.99/29.99/49.99/99.99/99.99；按Lv1~8解锁'],['补给按整期一次，99.99档整期10次','4903077~84按日重置，99.99档每天10次，其余每天1次','80583a2 Bindings.cs，主期7天、买量受整期预算限制'],['BP额外240币/免费BP23币/图鉴后档570币/礼包追加币','追加币全部先归零，保留原鱼饵与实物','撤销旧拟合产物；在正确Point底数下先测还有没有新增币空间']]
 s+=table(['旧值／旧假设','基础表值／本轮正确口径','影响或依据'],diffs)
 s+='### 基础表完整12条不符口径（原文）\n\n'+copy_section('配置/代码')+'\n\n'
 s+='**对三目标直接生效的四项：**#4要求本方案只算单场，不伪造第二场目标收入；#5必须展示前期超发/后期等待；#6意味着按轮档50/50需98承接奖励取行逻辑，不能只改Reward整数；#8要求单条和大批分别模拟，不把一批50条等同50次刷目标。#7/#9也已进入新模型。\n\n'
 add('diff','旧值→基表／12问题','所有冲突与三目标的实施差异',s)
 s='**金额按18:24已定整数：仅分配取整已确认，运行逻辑仍需98承接，未写配置。**每轮3种不同目标，命中自动打勾，同种一批只计一次；第三种除基础奖外再给集齐奖，一批最多一轮、下一批开新轮。所有鱼同时照常拿Point，目标基础/大奖不吃鱼竿倍率；首获图鉴返饵另领，不加成。\n\n'
 s+=table(['轮档','第1/2/3种基础币','基础合计／美元','集齐额外／美元','第3种合计显示','整轮币／美元','基础／集齐占比'],[[x['quality'],'／'.join(map(str,x['hit_rewards_in_order'])),f"{x['basic_total']}／${x['basic_total']*.048:.3f}",f"{x['completion_extra']}／${x['completion_extra']*.048:.3f}",x['third_display_total'],f"{x['round_total']}／${x['round_total']*.048:.3f}",f"{x['basic_share']:.2%}／{x['completion_share']:.2%}"] for x in b['half']['rows']])
 s+='史诗49.63%/50.37%在±2%容差内，不因1币尾差阻塞。取整规则保留原预算，不改成138。稀有例：目标海蚌、海星、鲭鱼；三次新命中基础11、11、12，第三次另给34，一轮目标额外68币（$3.264）；这些鱼自身Point仍分别给，不能再把“第3次显示46”当额外一笔重复发。免费无倍率且每条Point=2时，三次鱼自身共6币，因此这三条若恰好连续完成且无其他鱼，合计74币。首次遇到这些鱼还可在图鉴另领鱼饵，不是另加鱼币。\n\n'
 s+=table(['轮档','每次基础≈满级普通鱼条数（倍率前）','集齐另奖≈普通鱼条数','整轮目标价值≈普通鱼条数'],[[x['quality'],'／'.join(f'{v/3.125:.2f}' for v in x['hit_rewards_in_order']),f"{x['completion_extra']/3.125:.2f}",f"{x['round_total']/3.125:.2f}"] for x in b['half']['rows']])
 s+='分母3.125直接来自基础表2，仅用于同级普通收益的直观比较；鱼竿强化只抬高Point，因此目标反馈的相对比重会下降。总价值与低等级目标等待不自动平衡，前期超发仍须看体验页，不能说50/50就解决了#5。\n\n'
 add('target','三目标50/50','沿正确底数落已定整数',s)
 s='**下表是50/50＋已确认竿倍率落表后的设计情景，不是80583a2现配置已实现。**每天登录2饵，日常非钓鱼任务290XP做满，钓鱼1/5/10/20条分别再得10/50/100/200XP；BP按20级实际领，免费总50饵、付费总275饵。每批后手动领首获鱼饵再继续；无首次奖励加成。100%钓鱼成功、不限操作时间、无榜奖和未用饵回收。\n\n'
 main=[(k,z) for k,z in c.items() if not k.startswith('current_')]
 s+=table(['路径','实际美元（上限）','是否BP','鱼数','目标命中／完成轮','普通Point币','目标基础／大奖','期末币P10/P50/P90','兑换（互斥选择）'],[[z['label'],f"${z['cash']:.2f}（${z['cap']/100:.2f}）",'先买BP' if z['bp_mode']==1 else '不买',f"{z['fish']:.1f}",f"{z['target_hits']:.2f}／{z['rounds']:.2f}",f"{z['ordinary']:.2f}",f"{z['base']:.2f}／{z['complete']:.2f}",'／'.join(f'{v:.0f}' for v in z['coin_quantiles']),f"商店卡中位{z['cards_quantile'][1]:.0f}张；单兑互动概率{z['interaction_rate']:.1%}"] for k,z in main])
 s+='### BP对比：同预算上限内选优\n\n'+table(['路径','实付','期末币','币／美元','相比免费新增鱼数／轮数'],[[c[k]['label'],f"${c[k]['cash']:.2f}",f"{c[k]['coin']:.2f}",f"{c[k]['coins_per_usd']:.3f}",f"{c[k]['fish']-free['fish']:.1f}／{c[k]['rounds']-free['rounds']:.2f}"] for k in ['best_no_bp','best_bp','general_no_bp','general_bp']])
 s+='### 具体怎么买\n\n'
 for k,z in main:s+=f"**{z['label']}**：{buys(z['purchases'],cat)}。{'逐条手动' if not z['policy'][1] else '按竿1/5/10/50分批'}，辅助优先{'目标' if z['policy'][3] else '图鉴缺种'}；实际买量和BP价已全计入实付。\n\n"
 s+='一般付费示例包含BP，同时保留无BP分支。P2两期实测BP953/1419=67.16%、826/1581=52.25%（活动买家分母）；小R40.13%/24.53%，所以不能假设每个小额玩家都买。实测只支持渗透率，一般“BP先买、随后鱼竿和便宜包递进”是本稿的情景规则。\n\n'
 s+='### 现配置参照（不与50/50混算）\n\n'+table(['路径','Point倍率','目标现值','鱼数','Point币','目标币','总币'],[[c[k]['label'],'全×1','命中20/40/80/160、集齐200',f"{c[k]['fish']:.1f}",f"{c[k]['ordinary']:.2f}",f"{c[k]['base']+c[k]['complete']:.2f}",f"{c[k]['coin']:.2f}"] for k in ['current_free','current_bp']])
 s+=f"一期策略{d['search']['period_candidates']}候选先用独立128人筛选，再冻结规则用2048人验证；包含BP与禁BP、102规则及{d['search']['portfolio_count']}种配额组合。最优指这些候选里期末币最多，不宣称所有玩法的全局最优。\n\n"
 add('paths','免费／付费／BP','基于基础表的路径与BP买法',s)
 s=chart(c).replace('礼包赠币会形成阶跃；','购买鱼饵后集中开钓、首返与BP达级影响曲线；本版没有额外赠币；')+'### 每日累计体验曲线数据\n\n'
 s+=table(['路径','日','累计实付','累计鱼数','累计轮数','累计鱼币','BP免费／付费等级'],[[c[k]['label'],i+1,f"${c[k]['daily_cash'][i]/100:.2f}",f"{c[k]['daily_fish'][i]:.1f}",f"{c[k]['daily_rounds'][i]:.2f}",f"{c[k]['daily_coin'][i]:.2f}",'／'.join(f'{v:.1f}' for v in c[k]['bp_levels_daily'][i])] for k in ['free','bp_only','general_bp','best_bp'] for i in range(7)])
 s+='### 命中与集齐等待\n\n第1/2/3种都从本轮开始累计计鱼数；第三种即集齐。同一批多种命中可以落在同一累计位置。按已命中轮统计，有期末截尾；整期轮数由逐批模拟直接计，不用鱼数除这张均值表。\n\n'
 s+=table(['路径','首种／第二种／集齐所需鱼数','一期完成轮','一期目标命中次数','普通币／鱼','目标币／鱼'],[[z['label'],'／'.join(f'{v:.2f}' for v in z['waits']),f"{z['rounds']:.2f}",f"{z['target_hits']:.2f}",f"{z['ordinary']/z['fish']:.3f}",f"{(z['base']+z['complete'])/z['fish']:.3f}"] for k,z in main])
 s+='### 逐批例子：显示命中和完成的位置\n\n每路验证第1人，摘前10批＋首轮命中/完成节点；完整逐批账在基础表逐批总账.npz。这里没有额外赠币，累计=普通Point＋目标基础＋集齐。\n\n'
 for k in ['free','bp_only','general_bp','best_bp']:
  z=c[k];rows=[]
  for t in z['trace']:
   if t[1]>10 and not(t[14]==1 and t[7]>0):continue
   rows.append([int(t[0]),int(t[1]),int(t[5]),int(t[3]),int(t[7]),'集齐' if t[8] else '—',f'{t[9]:.0f}／{t[10]:.0f}／{t[11]:.0f}',f'{t[12]:.0f}'])
  s+='**'+z['label']+'**\n\n'+table(['日','批次','本批鱼数','累计鱼数','新增目标种数','节点','本批Point／基础／大奖','累计币'],rows)
 s+=f"1. 免费方案一期约{free['fish']:.1f}条、{free['rounds']:.2f}轮、{free['coin']:.2f}币；源配置对照为{c['current_free']['coin']:.2f}币。50/50削减原配置的目标奖，但前期高密度完成仍在。\n\n2. BP单买比无付费多钓{c['bp_only']['fish']-free['fish']:.1f}条、多完成{c['bp_only']['rounds']-free['rounds']:.2f}轮，花费$9.99、没有240直接币。\n\n3. ×50一批最多一轮，所以同预算手动单条可能获得更多目标奖；用户已定竿倍率只提高Point，不自动补齐目标效率损失。\n\n4. 基础表#5的低级超发没有被整数50/50消除；本稿展示它，未擅自采用基础表6-D的按等级新奖励建议。\n\n"
 add('experience','钓鱼体验曲线','逐日与逐批收益、命中和集齐',s)
 s='**每行从未消费的余额独立攒该商品。美元是首次达到该币档时已付现金，不是币价×$0.048；先纳入真实免费饵/BP/首返，不预支未来供给。期望包含未达样本已花的钱，旁列达成率，不是保证价。**\n\n'
 labels={20:'传奇技能书1本',25:'神秘金属1个',100:'促销信物1个',150:'低档纪念卡1张',300:'常规纪念卡1张',1000:'头像框／家具1个',2550:'商店10张纪念卡',10000:'新皮肤互动1个',12550:'商店10卡＋新互动'}
 def val(x):return '本候选未达' if x is None else f"${x['expected_cash']:.2f}／{x['hit_rate']:.1%}／{'含BP' if x['bp_mode']==1 else '不含BP'}"
 s+=table(['商品','所需鱼币','按$0.048的兑换成本','最优候选：期望美元／达成率／BP','一般顺序：同口径'],[[labels[x['goal']],x['goal'],f"${x['goal']*.048:.2f}",val(x['optimal']),val(x['general'])] for x in d['goal_rows']])
 s+='### 实际购买前缀示例\n\n免费能到的档预计额外现金为0，这不表示商品价值为0；只说明免费预算足够。商店价格/价值在货架页，不能把本表的0美元搬去算商店ROI。每个例子为验证第1人，不等于所有人的平均。\n\n'
 for row in d['goal_rows']:
  s+='**'+labels[row['goal']]+'**\n\n'
  for kind,name in [('optimal','最优候选'),('general','一般顺序')]:
   z=row[kind]
   if z is not None:s+=f"{name}：{buys(z['sample_prefix_counts'],cat)}；该例已付${z['sample_cash']:.2f}。成功样本平均第{z['day_at_hit']:.2f}日、{z['fish_at_hit']:.1f}条达到；首达后停止继续付费。\n\n"
 s+=f"目标搜索含两种BP策略、{len(d['search']['goal_budgets'])}档预算、{d['search']['goal_policies']}种规则及额外配额，共{d['search']['goal_candidates']}个候选；先筛达成率≥90%，再择预计首达花费最低者，另2048人验证。报告称“最优候选”，不承诺全局最低或100%完成。10张只是商店份额，原成就6卡/图鉴6卡另有已定预算，8现成就SKU的卡分配未在此擅自重定，故不宣称本表就是完整满20卡购买方案。\n\n"
 add('exchange','兑换美元','每档预计实付与最优／一般买法',s)
 s='### 商店：仍按同店同币照抄\n\n1鱼币=1勋章，福箱1357原15行＋老虎机1分钟兜底1行，均原样保留商品/份量/价格/限购。币价$0.048统一作为比较标尺，下面成本不扣免费。\n\n'
 s+=table(['商品／道具ID','每份数量','鱼币价','整期限购','兑换成本USD'],[[x['name']+'／'+x['item'],x['quantity'],x['price'],'不限购' if not x['limit'] else x['limit'],f"${x['price']*.048:.3f}"] for x in d['shop_base']]+[[x['name']+'（钓鱼专属）',x['quantity'],x['price'],x['limit'],f"${x['price']*.048:.3f}"] for x in d['shop_specific']])
 s+='钓鱼专属卡150/300共10张、新互动10000仍是同类价提案，单列且未批准落表；满级20后禁兑已定。最高竿皮肤不再重复摆商店。\n\n'
 s+='### 反推鱼币投放：先把旧追加币全撤销，再看缺口\n\n'+table(['渠道','旧稿追加／旧算法','基础表统一后的值','原因'],[['普通钓鱼','10 Point换1币','每Point=1币，全部鱼照给','遵循唯一底数，不私改0.1倍率'],['三目标','17:54每条1＋集齐3且乘竿','18:24已定11/11/12＋34等，不乘竿','按轮档50/50方案，需98改取奖逻辑'],['礼包（竿/补给/存罐/成就）','17:54各档额外赠币','全部新增0；原饵/辅助/钻石保留','原拟合失效；先确认缺口'],['BP免费线','另加23币','新增0；原50饵不变','实际来源无额外鱼币'],['BP付费线','另加240币','新增0；原275饵/5辅助不变','已计9.99实付，不能再混入旧拟合'],['图鉴末档','22/24/28各另570币','新增0；首获只返饵，原实物另账','先排除过量赠币；卡/信物并未在币账再折算一遍'],['每日任务/补给','XP/2饵','保持XP与每天2饵，无额外币','真实达级已反馈为BP鱼饵']])
 s+=table(['50/50方案路径','钓鱼实际实付','钓鱼产币（已无追加币）','福箱同额预算：实付／勋章','钓鱼币／美元','福箱勋章／美元','想对齐还可加多少币'],[[c[k]['label'],f"${c[k]['cash']:.2f}",f"{x['game_coin']:.2f}",f"${c[k]['reference']['cash']:.2f}／{x['reference_coin']:.2f}",'免费' if not c[k]['cash'] else f"{c[k]['coins_per_usd']:.3f}",'免费' if not c[k]['reference']['cash'] else f"{c[k]['reference']['medals']/c[k]['reference']['cash']:.3f}",f"{x['additional_coin_room']:+.2f}（{'已超出，不能靠加币修正' if x['additional_coin_room']<0 else '该情境尚有空间'}）"] for k,x in d['alignment'].items()])
 s+='**当前约束下，不能只反推“新增赠币”就把所有路径对齐。**在本稿“日常任务做满、免费BP满轨”的情景中，下限已证明冲突：7天每日2饵＋免费BP50饵=64饵，即使不领任何首次返饵、没有三目标、全出最低Point2，也至少128币；福箱免费参考约72.25勋章。BP单买再加275付费饵，最低也有(64＋275)×2=678币，超过福箱$9.99预算约419.75勋章。所有新增币都设0仍然无法消除这个差距；不能继续用额外正奖励或假造0.1 Point倍率来声称对齐。此下限以完成任务、达到满轨并用完鱼饵为前提，不是任意登录玩家的无条件收益；日常所需游戏内加速/资源与实际任务完成率未实测。\n\n'
 s+='本稿已完成正确底数下的反推与差额展示，**不是供币对齐已达成**。下一步须由leader/用户评审免费/BP供饵或目标币预算与对标目标之间的取舍；当前Point、50/50、商店价格均按已定项保留，未擅自削减。福箱来源沿固定114838bf主链＋可选BP＋629白名单累充＋开箱阶段，一期10日；钓鱼7日，比较的是整期同额供币。老虎机发行率不同，仅作同价货架参照，不混成同一个目标。\n\n'
 s+='### 交接与未决\n\n唯一底数是基础收益表及80583a2来源；本轮新入口为基础表统一模型.json、基础表输入.json、基础表逐批总账.npz。原17:21/17:54/18:15体验与兑换结果均作历史，不能混用。#6的取奖代码、ScoreBonusBp/单场/商店等配置均未修改；未导表、未运行游戏验收，材料总ROI和成就卡映射也未宣称完成。leader先核稿，用户点头前不动TSV或代码。\n\n'
 add('emission','商店／投放反推','照抄货架与能否对齐的真实差额',s)
 return parts

import markdown
from bs4 import BeautifulSoup
def main():
    d=json.loads((OUT/'基础表统一模型.json').read_text(encoding='utf-8'));parts=report(d)
    md='# 钓鱼数值｜同店同币，反推投放（18:46唯一基础表重算稿）\n\n'+ '\n\n'.join(x['md'] for x in parts)
    (ROOT/'正式值_给98_20261109.md').write_text(md,encoding='utf-8');(OUT/'基础表统一_审稿.md').write_text(md,encoding='utf-8')
    tabs=''.join(f'<button role="tab" id="tab-{z["key"]}" aria-controls="panel-{z["key"]}">{z["label"]}</button>' for z in parts);panels=[]
    for z in parts:
        soup=BeautifulSoup(markdown.markdown(z['md'],extensions=['tables']),'html.parser')
        for t in soup.find_all('table'):t.wrap(soup.new_tag('div',attrs={'class':'table-wrap'}))
        panels.append(f'<article role="tabpanel" id="panel-{z["key"]}" aria-labelledby="tab-{z["key"]}">'+str(soup)+'</article>')
    css='body{overflow-wrap:anywhere;margin:0;background:#f4f1e9;color:#183047;font:16px/1.85 "Microsoft YaHei",sans-serif}header,main{max-width:1400px;margin:0 auto;padding:32px}header{padding-top:48px}h1{font:42px/1.3 serif}h2{font:30px/1.5 serif}h3,strong{color:#805e25}article{background:#fffdf8;border:1px solid #ded5c6;padding:28px}nav{position:sticky;top:0;background:#f4f1e9;padding:10px 0;display:flex;gap:8px;overflow:auto}button{cursor:pointer;background:transparent;border:0;padding:14px;color:#183047;white-space:nowrap;font:inherit}button[aria-selected=true]{background:#183047;color:white}.table-wrap{overflow:auto;margin:24px 0}table{border-collapse:collapse;min-width:1100px;width:100%;font-size:14px}td,th{padding:12px;border:1px solid #ded5c6;vertical-align:top}th{background:#e9e3d6}tr:nth-child(even){background:#f8f5ef}[hidden]{display:none!important}@media(max-width:600px){header,main{padding:12px}article{padding:18px}h1{font-size:30px}}@media print{nav,header button{display:none}article[hidden]{display:block!important}article{break-before:page}table{min-width:0;font-size:10px}td,th{padding:4px}}'
    js="const tabs=[...document.querySelectorAll('[role=tab]')],panels=[...document.querySelectorAll('[role=tabpanel]')];function show(i){tabs.forEach((t,j)=>{t.setAttribute('aria-selected',String(i===j));t.tabIndex=i===j?0:-1;panels[j].hidden=i!==j;});}function route(){let i=tabs.findIndex(t=>t.id==='tab-'+location.hash.slice(1));show(i<0?0:i);}tabs.forEach((t,i)=>{t.onclick=()=>{show(i);history.replaceState(null,'','#'+t.id.slice(4));};t.onkeydown=e=>{let n=i;if(e.key==='ArrowRight')n=(i+1)%tabs.length;else if(e.key==='ArrowLeft')n=(i+tabs.length-1)%tabs.length;else if(e.key==='Home')n=0;else if(e.key==='End')n=tabs.length-1;else return;e.preventDefault();tabs[n].click();tabs[n].focus();};});route();addEventListener('hashchange',route);"
    embedded=json.dumps(d,ensure_ascii=False).replace('</',r'<\/')
    doc='<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>钓鱼同店同币数值稿</title><style>'+css+'</style><header><h1>钓鱼同店同币<br>以基础收益表为唯一底数</h1><p>1鱼币＝1勋章＝$0.048 · Point全额 · 首获只返饵不加成</p><p>现配置与50/50设计情景分开。已重算BP/体验/兑换；仍有供币对齐冲突。未改TSV或代码。</p></header><main><nav role="tablist">'+tabs+'</nav>'+''.join(panels)+'</main><script id="basis-fishing-model" type="application/json">'+embedded+'</script><script>'+js+'</script></html>'
    target=ROOT/'正式值_给98_20261109.html';target.write_text(doc,encoding='utf-8');(OUT/'基础表统一_审稿.html').write_text(doc,encoding='utf-8')
    meta={'html_sha256':hashlib.sha256(target.read_bytes()).hexdigest(),'md_sha256':hashlib.sha256((ROOT/'正式值_给98_20261109.md').read_bytes()).hexdigest(),'model_sha256':hashlib.sha256((OUT/'基础表统一模型.json').read_bytes()).hexdigest(),'panels':[z['key'] for z in parts]}
    (OUT/'生成记录.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(meta,ensure_ascii=False))

if __name__=='__main__':main()
