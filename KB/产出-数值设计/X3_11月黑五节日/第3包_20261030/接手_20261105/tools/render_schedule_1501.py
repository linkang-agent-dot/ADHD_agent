"""Publish the 15:01 schedule and conditional three-source proposal; KB only."""
from pathlib import Path
import base64,hashlib,html,json,re
import markdown

R=Path(__file__).resolve().parents[1];E=R/'档期顺延_1501_证据'
M=json.loads((E/'计算结果.json').read_text(encoding='utf-8-sig'))
oldmd=(R/'03_老虎机整体数值_讨论稿_20261105_1443.md').read_text(encoding='utf-8-sig')
oldht=(R/'03_老虎机整体数值_讨论稿_20261105_1443.html').read_text(encoding='utf-8-sig')
titles=['总览与已定','1 货币与价格','2 奖池与概率','3 普通500与私密800','4 至尊仅排行榜','5 头像框与互动','6 福箱逐档兑换','7 分R路径与花费','8 敞口与价值边界','9 节奏挤占与程序','来源复查与版本差量','月亮球兑换券只读调查（14:43派单补充）','待拍板清单']
starts=[oldmd.index('\n## '+t)+1 for t in titles]
bodies={t:oldmd[a+len('## '+t):b].strip() for t,a,b in zip(titles,starts,starts[1:]+[len(oldmd)])}
dec=json.loads((R/'整体数值_用户口径_1443_证据/决策清单.json').read_text(encoding='utf-8-sig'))
def table(h,rs):return '\n'.join(['|'+'|'.join(h)+'|','|'+'|'.join(['---']*len(h))+'|']+['|'+'|'.join(str(x).replace('|','／').replace('\n','<br>') for x in row)+'|' for row in rs])
def cash(x):return '不可达' if x is None else f'${x:,.2f}'
def named(i,n=1):return {'3791001':'星璃老虎机币','1242':'黑五钥匙','1057':'航海罗盘','1002':'钻石','2022':'VIP点数道具','1244':'黑五邀请函','52003':'万能传奇信物','19003':'传奇技能书','1230':'万能互动信物','5304403':'星夜女巫·星璃','5304405':'星夜私语·星璃'}.get(str(i),'道具')+f'（{i}）×{n}'
def setdec(id,**kwargs):next(x for x in dec if x['id']==id).update(kwargs)
def add(status,topic,current,basis,options,impact,question):dec.append(dict(id=len(dec)+1,status=status,topic=topic,current=current,basis=basis,options=options,impact=impact,question=question))
setdec(35,current='本体每日1币；含35次成功拜访后免费入场币均69.5、范围60～98',basis='本体日免+新拜访等值随机给币建议',impact='免费可达框概率须重算，不能沿旧最多7币/21核结论')
setdec(51,current='11-30～12-06七天；12-05～06抢购，拜访同开同关',options='日期与7天已定；具体服务日时区/结算秒数待统一',impact='本体最早D3普通/D4私密仍是特定买法；新增抢购可使末日私密可达')
setdec(13,impact='正常供币上限含新增三来源后为等值增币18584、同量补钻16898；9982仅本体，支付未决另验')
setdec(36,current='含三处新增来源后按剩余完整场与库存逐日算；同量补钻末日私密理论最低799.85',basis='本体日限加第2期四SKU每场限购；本版1～7日采购DP',options='本体单独旧限制仅作基线；不向场次已过/缺库存玩家保证',impact='末两天/末日均可能私密可达，不能沿旧不能追结论',question='服务日边界、真实剩余场和库存如何用于晚入场提示？')
setdec(37,current='已定三处外部供币纳入同币账；其它新增来源仍须独立批准',basis='用户15:01已定拜访/预购/抢购；本版源数量与库存模型',options='三处已定不重问；未列新来源默认0，新增须重算',impact='不能再按全活动外部供币0计算皮肤花费/榜上限',question='除三处已定外，是否还有已授权而未列入的来源需补核？')
setdec(47,current='同量补钻在剩3完整场库存足够时末日可拿两皮；私密约799.85',basis='新增四SKU突破仅本体日限；完整场次模型',options='提示随已过场/售罄更新；不沿本体至少3日说法',impact='末日可达不等于所有晚到玩家都能买达，不能无条件宣传',question='倒计时提示是否接入真实剩余场和可售库存？')
setdec(48,current='W1累充若11-22结束，不能与11-30老虎机同笔兼得；W3新实例未提供',basis='用户新档期；同窗及售币/抢购白名单均须实证',options='不默认兼得；W3另开累充后再核实例/窗口/白名单',impact='600仅作价格参照，不能将W1奖励算作W3赠送或把同一笔现金重复计收入',question='是否有W3累充实例与有效礼包名单可供核对？')
setdec(52,basis='本体9982仅为基线；含新增来源的正常上限见本版两方案',impact='不能假设所有800玩家继续花到3444.33；同名币与跨渠道限购须统一')
setdec(50,impact='同量补钻+35访私密期望789.44；加3735九包509.91约1299.35；预购沉没99.99另列')
add('已定','11月5日新档期','福箱11-13～22十天；老虎机11-30～12-06七天；节日12-06结束','用户15:01派单','日期不再重问','中间窗口整体顺延不重叠；不再使用11-27～12-03或6天案','落实日期；服务日时区及关期时间由leader统一')
add('已定','三处投放渠道','拜访105609、预购原D14档、101051第2期均改投星璃老虎机币（3791001）；拜访同窗、抢购12-05～06','用户15:01与R4用户决定','方向不再重问；数量/补差细则待拍','不能继续投过期福箱钥匙或P4罗盘','落实方向；具体数值见下列建议')
add('现役事实','预购已配408小时','ChainPack876已是9|0|72|168|408；11-13+17天=11-30','git show 3632a379 Pack__ChainPack','408已核，不再从336重复改','旧D14标签和备注滞后；第4档19406实际仍60钥匙+5信物','核对提单活动起点及文案，不重做已完成小时值')
add('细则建议','币价条件','本体拟定约5币/美元；名义100钻/币','本体五档25/50/100/250/500币；R4替换口径','可改4/5/6币每美元；本版按5条件计算','不是已批准币价，不是奖池EV或纯售卖币价证明','是否采用5币/美元条件，再定三处数量？')
add('细则建议','拜访整数等值','每次1/2币按75%/25%；每阶段6/7币按75%/25%','原每访1钥匙125钻、每档5钥匙625钻，币名义100钻','推荐均值等值随机；固定1/6会少给','35访+3档均62.5币，加日免7均69.5；随机给币本身影响分数','接受随机整数等值，或改用确定给量并承认折损？')
add('细则建议','预购改投数量','19406/Reward15921906钥匙60改星璃老虎机币75；万能传奇信物（52003）×5保留','60×125=75×100=7500名义钻','按5币/美元75币；币价变更按7500除单价重算','须已购19404并逐档领取；75不是全员免费，沉没99.99另列','采用75币及保留5信物吗？')
add('细则建议','抢购价位冲突','四SKU等值增币31/125/625/625会让皮肤约400/640；推荐同量25/100/500/500，差值补钻625/2500/12500/12500','R4原钥匙名义值、3632四SKU/六场限购、采购DP','等值增币；同量补钻（推荐）；另限购/改门槛需重算','同量补钻全包约4.25，但不是币本身完全等值；必须明确批准补钻','是否采用同量补钻保500/800锚？若严格只换币，需接受价位下移或改规则')
add('细则建议','新增渠道限购与榜分','六完整场每SKU1；新增正常上限18584/16898，非9982','个人按SKU、全局按windowKey+packRowId；已付回调best-effort','保六场/减场/加全期限购均需再算','末日私密可达，满购分数与同分竞争重算；模型上限非未决订单绝对上限','六场库存与全期限购保持吗？如何处理跨场支付？')
add('细则建议','W3累充与回收','W1福箱及其累充若11-22结束，不与11-30老虎机同窗；预购/拜访/抢购共享币仅回收一次','新档期与AO原有ExpiredItemReplace、slot R2100','W3另开累充必须独立确认；不借W1兼得','不能把两期收入算同一笔，也不能同时两宿主回收余额','确认W3累充实例/白名单和统一关期次序？')

bodies[titles[0]]='''**15:01最新已定：老虎机11-30～12-06，共7天，节日12-06结束。福箱11-13～22开10天，后续主活动不重叠。拜访105609同窗，预购原D14档和12-05～06抢购101051均改投老虎机币。500普通、800私密、至尊仅榜等六方向继续执行；币价和具体兑换量仍待拍。**

**当前讨论的关键冲突：若按原钥匙价值把抢购换成更多老虎机币，普通/私密会降到约400/640美元。建议四售币SKU保直售同量，以钻石补差守礼包约4.25，但这项调整需要拍板。下面本体基线与新增渠道全组合分开显示，不把旧9982或“末日拿不到私密”当全活动事实。**

'''+bodies[titles[0]]
bodies[titles[1]]=re.sub(r'约5枚老虎机币/美元.*?没有兑换币/大奖核/补给箱返入场币。',
 '''本体直售条件仍为约5枚星璃老虎机币（3791001）/美元，单次1枚，倍率1/5/10一次随机同比发奖。仅本体货架七天付费9975枚+日免7枚=9982，实付1994.58美元；这是排除拜访、预购和抢购的基线，不能叫全期总上限。新增三个来源及实际预算见“档期与三处改币”。没有折扣十连，也没有兑换币/大奖核/补给箱返入场币。''',bodies[titles[1]],count=1,flags=re.S)
bodies[titles[3]]='''**本节原价格表只指“本体五档直售+七次免费、无成功拜访/预购/抢购”的比较基线，日期已改11-30～12-06；不是新增渠道后的全局最低花费。** 同量补钻方案配35次成功拜访后，普通实付期望489.49美元、中位/90%分位489.66；私密期望789.44、中位/90%分位789.61。未参加拜访、只用本体及同量抢购时，最低499.67/799.62。等值增币会明显打穿已定价位，详见新增来源表。

'''+bodies[titles[3]]
old='当前全期供币封顶9982枚，所以1/1/1计分也封顶9982分；超过20名玩家满购时会靠同分规则竞争。满购1994.58美元仍不保证至尊，是否为冲榜放开部分供币上限需另拍板并重算总敞口。'
new='仅本体9982枚的旧上限已被新增渠道覆盖：在正常限购、库存充足、35次成功拜访取最高整数奖励且预购已购的模型中，等值增币方案最多18584分、同量补钻方案16898分，总来源支付含预购为3444.33美元。按消耗计分时，免费整数随机给币也带来少量供币方差；满购仍不保证至尊。支付回调存在已付照收的兜底，上述是正常规则模型上限，不是跨场未决订单已经验收的绝对硬顶。'
assert old in bodies[titles[4]];bodies[titles[4]]=bodies[titles[4]].replace(old,new)
bodies[titles[7]]='''**以下R预算表为仅本体货架基线，不含新增拜访/预购/抢购；各R历史均值仍不是本期预测。** 新增全组合现金见“档期与三处改币”及新增交互。当天现金、预购历史99.99与节日总实付分别列示。

'''+bodies[titles[7]]
actual=[]
for z in M['budget_scenarios']:
 for k,label in [('A','等值增币'),('B','同量补钻')]:
  x=z['options'][k];actual.append([cash(z['budget_ceiling']),label,cash(x['selected_cash']),f"{x['total_S_mean']:.2f}（{x['total_S_min']}～{x['total_S_max']}）",'达档' if x['ordinary_probability']>.999999 else '未保证', '达档' if x['private_probability']>.999999 else '未保证',f"{x['books_mean']:.2f} / {x['tokens_mean']:.2f} / {x['box4302_mean']:.2f}"])
bodies[titles[7]]+='\n\n### 新来源完整七日的分预算情景\n\n假定35访与前三档全领、无预购75，按预算内最多买币策略；预算上限不等于必须花完。皮肤达档只代表固定奖励条件，互动门禁/榜名次仍另算。每日普通币未计入下面三项主池材料，未知物品不赋0。\n\n'+table(['现金预算上限','方案','实际最优采购现金','总币均值（范围）','普通2500','私密4000','书/信物/4302箱均值'],actual)
bodies[titles[7]]=re.sub(r'免费玩家不可能拿头像框：.*?80。','免费结论已随拜访改币更新：零库存每天5函、35次成功拜访及3个阶段均完成时，总免费币均69.5、范围60～98；不可沿用“只有7币、最多21核、拿不到框”的旧结论。不能保证每个玩家都完成拜访，实际概率见新增来源节。',bodies[titles[7]],count=1,flags=re.S)

base8=bodies[titles[8]];keep=base8[:base8.index('单位×数量现算')]
caprows=[]
for k,label in [('A','等值增币'),('B','同量补钻（推荐待定）')]:
 c=M['caps'][k];ev=c['main_EV_at_normal_max']
 caprows.append([label,c['normal_rule_S_max_with_visit_and_pre'],f"{ev['19003']+3:.3f}",f"{ev['52003']:.3f}",f"{ev['4302']:.3f}",f"{ev['CORE']:.3f}",c['books_separate_upper'],c['universal_tokens_separate_upper'],c['direct_gems_including_pre']])
bodies[titles[8]]='''**下表仅保留本体基线用于对照；原满购9982、30249书、20089信物等数字不再代表三来源合并后的全期上限。**

'''+keep+'\n\n'+table(['含三来源的正常规则满额方案','累计老虎机币','主池+阶段书均值','主池信物均值','4302箱均值','大奖核均值','书单项保守上界','信物单项界含榜1/预购直给/抢购阶段','直给钻含预购'],caprows)+'''

上表按各方案正常规则的最大可消费币数计算主池均值，是固定消费量下的期望，不是可同时拿齐每项极端的结果；整数拜访奖励取最高时的供币上限和平均供币不同。书单项上界=3×币数+阶段3+店300，信物=2×币数+店105+榜1额外20+预购直给45+抢购10份阶段1；这是老虎机主池/店/榜及本次三处来源的直接奖励限定界，不是把其它抢购SKU、3735、旧预购125钥匙/30罗盘在其它玩法的二次回报或集卡册回馈都算作0的全节日上限。互斥极端不能相加。阶段仍只有普通兑换币720、书3、2倍券1、两皮各1、固定大奖核0。店库存不变，框1、互动最多3；非榜至尊仍0，榜至尊最多20/跨服组，信物141/组。

每个物品同时列单价×数量×总敞口：传奇技能书500钻/本，万能传奇信物1000钻/枚，余款材料自选宝箱（4302）最优出口3200钻/箱；下列总值不含未知物品及外显，不能作为全活动价值上界。
'''
for k,label in [('A','等值增币'),('B','同量补钻')]:
 ev=M['caps'][k]['main_EV_at_normal_max'];book=ev['19003']+3;token=ev['52003'];box=ev['4302']
 bodies[titles[8]]+=f'\n- {label}：书500×{book:.3f}={500*book:,.2f}钻；信物1000×{token:.3f}={1000*token:,.2f}钻；自选箱3200×{box:.3f}={3200*box:,.2f}钻。全选1小时通用加速（11004）×4为{4*box:,.2f}小时；全选高级木板（55100）×20为{20*box:,.2f}块，单价50、总{1000*box:,.2f}钻；全选神秘金属（55101）×10为{10*box:,.2f}件，单价125、总{1250*box:,.2f}钻。箱子出口互斥，不能叠加。\n'
bodies[titles[8]]+='''
抢购库存域还约束全服投放：六完整场的等值增币最多83232枚/活动实例库存域，同量补钻最多66600枚；不能再用每人8436/6750乘全服人数无限放大。实例究竟对应单服还是跨服组须以部署为准。同量补钻额外直给钻1665000/实例库存域；原钻、VIP、阶段及其它礼包奖励仍需另计。

拜访每个完整35访玩家的入场币均62.5、硬界91；预购每名有效已购且领取玩家75枚。全服新币量应按成功拜访分布、预购领取人数、抢购实际库存售出计算；没有真实人数不编总GMV。旧本体日免最多7币的免费敞口已废止。未知装备/家具/藏品、外显及互动保持实物账，不赋0，不拿局部已知材料估值替整个活动背书。补给箱不能先开箱再回收两次，回收只算真实剩余，不按毛所得重复补。
'''

late=[]
for x in reversed(M['late_entry']):
 b=x['options']['B'];a=x['options']['A'];late.append([x['entry_date'],x['days'],x['complete_flash_windows_max'],f"{x['free_mean']:.2f}（{x['free_min']}～{x['free_max']}）",cash(b['ordinary_visit']['expected']),cash(b['private_visit']['expected']),cash(a['private_visit']['expected'])])
bodies[titles[9]]='''**已定档期：11-30～12-06，7天，节日12-06结束。** 福箱11-13～22十天；按整体顺延原则，中间主活动应承接11-23～29，具体模块由leader统一排。拜访105609与老虎机同开同关，抢购101051为12-05～06。具体服务器时区、首场前开门、末场支付截止与结算秒数仍须统一，不替运营擅定UTC/北京时间。

|服务日|日期|投放和付费节奏|
|---|---|---|
|第1天|11-30|老虎机/拜访开场；预购第四档408小时应解锁；先说明500普通/800私密及仅榜至尊|
|第2天|12-01|核拜访领取和付费漏斗；不把未解锁私密互动当已可用|
|第3天|12-02|仅本体五个大包可到普通；全五档购买可到私密，属于不同买法|
|第4天|12-03|仅本体八个大包可到私密；继续区分皮肤花费和榜竞争|
|第5天|12-04|告知末两天新增抢购，不暗改概率/累计门槛；按真实库存做可达提示|
|第6天|12-05|第2期抢购开，完整日3场、每SKU每场1；三来源统一记入场币|
|第7天|12-06|抢购末日、节日结束；锁定最后场次/支付/榜结算与一次性回收顺序|

**晚入场结论已改变：含新增抢购时，末日也可能拿到私密，不能再沿用“末两天私密不可达、末日两皮不可达”。** 下表假设到达时剩余完整服务日与全部可用抢购场、库存足够、每日5函都成功拜访，且未拥有预购75币；期望现金为逐个离散免费给币结果做最低采购，再加权的理论下界，不是把69.5均值硬塞DP；剩余天数的逐日非预知可执行性需结合真正剩余窗口，本表不作普遍承诺。相应中位/90%分位和无拜访/预购路径在新增交互及JSON全列。

'''+table(['入场日','剩余完整日','完整抢购场最多','免费总币均值（范围）','同量补钻普通期望','同量补钻私密期望','等值增币私密期望'],late)+'''

只买99.99大包、无外部币时，普通五包最早第3天12-02，私密八包最早第4天12-03；若五个价位都买，普通可第2天12-01、私密第3天12-02，不能把大包特定策略当全体最早日；以上全来源表不适用于场次已过、库存已售空或拜访未成功的玩家。按实际剩余0～6场重新算，不能向所有晚入场者保证拿到。正常限购与跨场未决支付运行一致性未验。

3735的最新九包509.91美元/英雄信物476+书102数值不变，但同段日期必须按leader新排期重核；不沿旧11-27锚。新同量补钻+35访路线普通期望489.49+九包509.91=999.40，私密789.44+509.91=1299.35，额外用酒券再付19.99；预购若已买，其99.99另计总实付。这个相加仅在九包均具资格且窗口可买时成立，不是收入预测。等值增币把私密压到约629.85，会进一步挤占其它W3外显与养成预算，也驱动玩家等抢购。

累充：福箱及其W1累充若随11-13～22结束，就与11-30老虎机不重叠，**不能默认同一笔800同时拿W1艾琳娜600累充**。600仍可作私密价格参照；若W3另开累充，须提供真实实例、窗口和售币/抢购白名单再算兼得，不能把同一笔现金重复算收入。两期分别付费才可能是两笔。OAP只记同一经济交易一次，虚拟金砖购买/花费/充值点不得重复加收入。原正式皮肤Reward尚未落的事实不变。

福箱主活动已不与W3重叠，删除旧“段3还开福箱”的默认竞争情景；保留前期已花预算的跨期挤占。大富翁P4及其纪念卡仍不等同私密可用皮肤，其新窗口以leader为准。

程序/文案待配合：D14标签改第4档/开场后408小时（D17，从D0计），不沿滞后336/360小时备注；Chain876实际408无需重复改。预购旧1242×4→罗盘的ExpiredItemReplace不能拿来解释新老虎机币；同币余额由一个明确宿主回收，避免预购与老虎机同时扣同一余额。三来源都计同一消耗/阶段/榜账，成功支付/退款/改期保持一致；拜访1/2、阶段6/7的随机给量独立结果需验证；抢购四SKU名字/奖品/补钻和充值白名单一起明确。至尊仅榜、框/互动跳转、私密门禁、跨服组与计分、退款降分、未开箱处理等原未验项继续保留。回收建议余额入场币/普通币/大奖核/未开箱各1钻（R2100），券0，不能按总所得回收；本轮只改文档。
'''

bodies[titles[10]]='''**本页保留14:39数值及14:43调查的历史独审原文，只证明当时受审SHA。旧9982上限、旧日期和原本体供给的描述已由本次新模型覆盖；本轮独审另在“档期与三处改币”末尾。不得把历史审核当新增来源已验。**

'''+bodies[titles[10]]
bodies[titles[11]]=bodies[titles[11]].replace('也不代表11-27老虎机窗口会继续开','也不代表11-30～12-06老虎机窗口会继续开')

sourcebody='''**本节是讨论建议，不是配置或币价定稿。** 六条外显方向和新档期已定；以下按本体约5币/美元的候选报价、R4名义100钻/币条件计算。若币价改成4币/美元（125名义钻/币）或6币/美元（约83.333钻/币），所有数量及皮肤门槛必须一起重算；不能只改一个来源。这里的名义ROI继承R4同类礼包，仍是1美元=500钻，VIP点数道具（2022）每份200钻仅沿R4敏感假设；不是整活动产出价值/实付，也不是已证明的纯币钻售价。

### 三处改投的完整建议

'''+table(['途径/真实链','原值','等值币数（5币/美元条件）','建议/取整与资格'],[
 ['拜访105609→5610→2098',named(1242,1)+'，125名义钻','1.25枚星璃老虎机币（3791001）','每次1枚75% / 2枚25%，均1.25；独立结果，需程序验证'],
 ['拜访阶段157/158/159/160→2097',named(1242,5)+'，625名义钻','6.25枚星璃老虎机币（3791001）/档','每档6枚75% / 7枚25%；对应10/20/30/50访'],
 ['预购106911→Chain876→19406→15921906',named(1242,60)+'，7500名义钻',named(3791001,75),named(52003,5)+'保留；已购19404且逐档领取才有'],
 ['抢购101051→8212→82121四SKU','按同价位原钥匙标准25/100/500/500个，目标礼包名义ROI约4.25','31/125/625/625枚；低档31.25向下取整少25名义钻','推荐改用下表同量补钻，避免皮肤现金价被低价币打穿']])+'''

若坚持拜访固定每次1、阶段6，35访+3阶段共53币，对应5300名义钻，比原6250少15.2%；不能叫等值。等值随机每次/每档的75%/25%并不改变槽机奖池权重。每日5张黑五邀请函（1244）×7=35访，前三档可达、50访第四档不可达，前提是零库存、每日都领且拜访成功、无其它邀请来源。装扮礼包211173不送邀请函，冻结Reward也未见额外1244来源；刷取/退款仍需运行验证。达到50访的异常或将来新增邀请情形不能混进35访免费计算。

Chain876 **实际已配408小时**，从11-13起为11-30；“D14”是旧标签。第四档现在仍60钥匙+5信物，75币只是待改建议。不能给所有玩家塞预购75币；19404前置99.99已购者的额外所需现金与含前置99.99总现金分别看。第四档没有独立现金售价，因此不能单独写ROI4.25或把99.99全部归给75币，前三档皮肤/钻/信物也不是0价值。

### 四个真实抢购SKU：严格换币和推荐补钻的选择

'''+table(['SKU/价位','R4同价位原钥匙值','现表罗盘与原名义ROI','等值增币+原钻/VIP；名义ROI','同量补钻（推荐待拍）；名义ROI'],[[
 x['pack']+' / '+cash(x['cents']/100),named(1242,x['base_key']),named(1057,x['current_compass'])+f"；{x['current_compass_ROI']:.4f}",
 named(3791001,x['A_S'])+'＋'+named(1002,x['original_gems'])+'＋'+named(2022,x['vip_units'])+f"；{x['A_ROI']:.4f}",
 named(3791001,x['B_S'])+'＋'+named(1002,x['B_gems'])+'＋'+named(2022,x['vip_units'])+f"；{x['B_ROI']:.4f}" ] for x in M['flash']])+'''

同量补钻将少给的入场物名义价值补在钻石：额外625/2500/12500/12500钻，**不是只换币且保持原其它奖励不动**。低档等值增币31枚略少于31.25，名义ROI4.2485；同量补钻低档4.2585，均约4.25；其它档约4.25。原表罗盘12/50/250/250若完全按其当前价值换成60/250/1250/1250币，会继续维持5.4～5.5而不是4.25，不作推荐。

**推荐同量补钻，原因是保护500/800已定价位；但它改变钻石结构，需要用户拍板。** 严格等值增币仍完整列出，若选它，必须同时接受更低的皮肤现金花费，或另定全期限购/门槛/资格；不能暗中把新增币排除累计，既然是同一个3791001就应该与其它来源同账。普通2500/私密4000是原建议门槛，本版没有悄悄加高门槛。

### 各预算路径与预购沉没现金

下面是完整七日、正常可买场次/库存下，获知最终免费币总量后的理论最低采购分布。推荐同量补钻的七日期望已由独立逐日信息DP复核，可执行最优期望与此相同；等值增币的可执行期望约389.888771/629.848771，比表内理论下界高0.000416美元，四舍五入两位不变。不可把所有理论下界都宣传成非预知的可执行策略；中位/90%分位也是理论下界分布，不是历史玩家样本。
'''
rows=[]
for k,label in [('regular_only','仅本体'),('A','等值增币'),('B','同量补钻（推荐）')]:
 x=M['late_entry'][-1]['options'][k]
 for visiting,sub in [(False,'无成功拜访'),(True,'35访三档全领')]:
  a=x['ordinary_visit' if visiting else 'ordinary_no_visit'];b=x['private_visit' if visiting else 'private_no_visit']
  rows.append([label+' / '+sub,cash(a['expected']),cash(a['P50'])+' / '+cash(a['P90']),cash(b['expected']),cash(b['P50'])+' / '+cash(b['P90'])])
sourcebody+=table(['零预购库存路径','普通期望','普通中位/90%分位','私密期望','私密中位/90%分位'],rows)
x=M['late_entry'][-1]['options']['B'];a=x['ordinary_pre_owned_visit_incremental'];b=x['private_pre_owned_visit_incremental']
sourcebody+=f'\n\n同量补钻+35访、已经拥有预购75币：普通增量期望{cash(a["expected"])}，私密{cash(b["expected"])}；如果为这条路线另买19404，合前置99.99总现金分别{cash(a["expected"]+99.99)} / {cash(b["expected"]+99.99)}。不能只拿增量约474/774声称皮肤完整售价下降至此。完整模型还列无拜访、1～7日及预购条件，见下方交互。\n'
free=M['free_with_35_visits']
sourcebody+='''
### 免费、总投放和正常规则上限

35访+3阶段的拜访币=53+二项分布（38次独立、每次额外1币概率25%）；均62.5、范围53～91。加本体日免7后均69.5、范围60～98。免费普通/私密不达2500/4000，但免费框不再数学不可能：按全部币消费、优先保留80大奖核、不花核于其它项目的精确卷积：
'''+table(['老虎机倍率','免费取得80核头像框概率'],[[str(k)+'倍',f'{v*100:.10f}%'] for k,v in free['frame_probability_by_multiplier'].items()])
sourcebody+=f'\n免费主池传奇技能书（19003）均{free["direct_EV"]["19003"]:.3f}本、万能传奇信物（52003）均{free["direct_EV"]["52003"]:.3f}枚、余款材料自选宝箱（4302）均{free["direct_EV"]["4302"]:.3f}箱、大奖核均{free["H_mean"]:.3f}枚。免费最多98币、大奖核最多294，仍不能够800核互动；以上不等于免费能使用星璃互动，资格门禁未变。普通兑换币均15.088565×69.5加25档固定20及每日实际奖励；每日用700上界不当精确均值，完整价值仍有未知材料。\n'
sourcebody+=table(['正常规则（库存足够）','等值增币','同量补钻'],[
 ['六场每人抢购币',8436,6750],['六场每活动实例库存域抢购币',83232,66600],['六场每人抢购现金',1349.76,1349.76],['六场每实例库存域现金',13317.60,13317.60],['含本体/最高拜访91/有效预购75的币上限',18584,16898],['含本体/抢购/预购现金',3444.33,3444.33],['同量补钻新增钻/库存域',0,1665000]])
sourcebody+='''
四SKU全局每场限12/8/10/10，个人每SKU每场1，服务端库存key含场次+SKU，所以六场相乘。库存域具体对应服/跨服组待部署核；不能按每人上限乘全服人数而忽略总库存。正常上限不是支付回调绝对闸门：源码对已付但跨场/超限存在warn后接受兜底；需实测未决支付、退款和关期后才能承诺真实敞口硬顶。

全服新来源入场币：拜访按每人真实成功访数和阶段算，预购75×实际领取人数，抢购按实际售出且不超过正常库存域限量；三者不能重复计入本体礼包销量。潜在回收按同币真实余额、R2100的1钻，不按毛发放及已消费量回收。每个来源一个归属文件，单写者后续才配，本轮不改配置。

### 待拍板与外部缺证

本节新增项见最终清单：5币/美元是否采用、拜访随机整数等值、预购75、四SKU同量补钻与原值定义、场次/限购/白名单、W3累充和回收归属。用户已定日期/改投方向不重问。月亮球调查完整保留：P2券不是X3当前物品，P2原店精确比例/原16语/原图仍缺只读导出，不能由这次改期冒充补核。
'''
def review_prose(s):
 s=re.sub(r'(?<![A-Za-z0-9_])A(?![A-Za-z0-9_])','等值增币',s)
 return re.sub(r'(?<![A-Za-z0-9_])B(?![A-Za-z0-9_])','同量补钻',s)
review=E/'独立复查.json'
if review.exists():
 v=json.loads(review.read_text(encoding='utf-8-sig'));sourcebody+='\n\n### 本轮新增数值独立复查\n\n'+v.get('summary','')+'\n\n'+table(['检查','结果','意见'],[[x.get('rule',''),'通过' if x.get('passed') else '待处理',review_prose(x.get('detail',''))] for x in v.get('checks',[])])+'\n\n'+'\n'.join('- '+review_prose(s) for s in v.get('human_review',[]))
bodies['档期与三处改币（15:01）']=sourcebody
neworder=titles[:-1]+['档期与三处改币（15:01）',titles[-1]]
pending=[x for x in dec if x['status']=='细则建议'];priority={'抢购价位冲突':0,'币价条件':1,'拜访整数等值':2,'预购改投数量':3,'新增渠道限购与榜分':4,'W3累充与回收':5}
pending.sort(key=lambda x:(priority.get(x['topic'],10),x['id']))
bodies[titles[-1]]='''**已定事项在总览单列，以下只拍落实细则。抢购方案与500/800现金锚冲突排最前；P2原店缺证继续保留未核。**\n\n'''+table(['状态/编号','决策点与现值','依据','可选范围','付费/投放影响','待拍板'],[[x['status']+' '+str(x['id']),x['topic']+'：'+x['current'],x['basis'],x['options'],x['impact'],x['question']] for x in pending])+'\n\n'+table(['已定或现役事实','结论'],[[x['status']+' '+str(x['id'])+' '+x['topic'],x['current']] for x in dec if x['status']!='细则建议'])
md='# 星璃老虎机整体数值讨论稿｜11-30～12-06档期与三处改币版\n\n'+'\n\n'.join('## '+t+'\n\n'+bodies[t] for t in neworder)+'\n'
def render(s):return markdown.markdown(s,extensions=['tables']).replace('<table>','<div class="table-wrap"><table>').replace('</table>','</table></div>')
firststart=oldht.index('<section class="panel" role="tabpanel" id="panel-0"');nextstart=oldht.index('<section class="panel" role="tabpanel" id="panel-1"');p0=oldht[firststart:nextstart];extras=p0[p0.index('<figure'):];assert extras.endswith('</section>');extras=extras[:-len('</section>')]
nav='<nav class="tabs" role="tablist" aria-label="数值讨论章节">'+''.join(f'<button role="tab" id="tab-{i}" aria-controls="panel-{i}" aria-selected="{str(i==0).lower()}" tabindex="{0 if i==0 else -1}" data-tab="{i}">{html.escape(t)}</button>' for i,t in enumerate(neworder))+'</nav>'
prefix=oldht[:oldht.index('<nav class="tabs"')];prefix=prefix.replace('BLACK FRIDAY · USER DECISION · 2026-11-05 14:39','BLACK FRIDAY · SCHEDULE · 2026-11-05 15:01')
prefix=prefix.replace('另附14:43月亮球券只读调查；P2商店精确比例待补源。','档期11-30～12-06已定；三处改币数量待拍。严格等值增币会打穿皮肤价，推荐同量补钻。月亮球调查及缺证保留。')
graphs=''
for label,key in [('普通皮肤（5304403）×1','ordinary_visit'),('私密皮肤（5304405）×1','private_visit')]:
 graphs+=f'<figure><figcaption>完整7天35访，{label}的最低采购策略期望现金</figcaption><svg viewBox="0 0 980 190" role="img" aria-label="{label}花费比较">'
 for i,(k,name) in enumerate([('regular_only','仅本体'),('A','等值增币'),('B','同量补钻')]):
  val=M['late_entry'][-1]['options'][k][key]['expected'];y=20+i*50;graphs+=f'<text x="10" y="{y+20}">{name}</text><rect x="260" y="{y}" width="{val/800*500:.1f}" height="28" fill="#bd944e"/><text x="{270+val/800*500:.1f}" y="{y+20}">${val:.2f}</text>'
 graphs+='</svg></figure>'
sim='''<section class="sim"><h3>新增来源与晚入场计算</h3><div class="controls"><label>完整剩余日<select id="newdays"></select></label><label>来源方案<select id="newoption"><option value="regular_only">仅本体，无抢购</option><option value="A">等值增币</option><option value="B" selected>同量补钻（推荐待拍）</option></select></label><label><input type="checkbox" id="newvisit" checked>每日5函均成功拜访</label><label><input type="checkbox" id="newpre">已购且领取预购75币</label></div><div id="newmetrics" class="metrics"></div><p id="newnote"></p></section>'''
content=''
for i,t in enumerate(neworder):
 content+=f'<section class="panel" role="tabpanel" id="panel-{i}" aria-labelledby="tab-{i}"'+(' hidden' if i else '')+'><h2>'+html.escape(t)+'</h2>'+render(bodies[t])
 if i==0:content+='<p><strong>以下首张图及预算交互仅为本体直售+每日1币的基线，不含成功拜访、预购或抢购。新增渠道完整交互见“档期与三处改币”。</strong></p>'+extras
 if i in [5,7,8]:
  oldstart=oldht.index(f'<section class="panel" role="tabpanel" id="panel-{i}"');oldend=oldht.index('<section class="panel" role="tabpanel"',oldstart+1)
  figs=re.findall(r'<figure>.*?</figure>',oldht[oldstart:oldend],re.S)
  content+='<p><strong>以下图表仅为本体基线，不含三处新来源。</strong></p>'+''.join(figs)
 if i==9:
  content+='<figure><figcaption>同量补钻：剩余完整日与正常可消费币上限（含当期拜访最高给量、无预购）</figcaption><svg viewBox="0 0 980 410" role="img" aria-label="新晚入场币量">'
  for j,x in enumerate(M['late_entry']):
   v=x['options']['B']['total_capacity_with_visit_max'];y=30+j*50;content+=f'<text x="10" y="{y+20}">{x["entry_date"]} / {x["days"]}天</text><rect x="300" y="{y}" width="{v/17000*450:.2f}" height="28" fill="#bd944e"/><text x="{310+v/17000*450:.2f}" y="{y+20}">{v}</text>'
  content+='</svg></figure>'
 if t=='档期与三处改币（15:01）':content+=graphs+sim
 content+='</section>'
footer=oldht[oldht.index('<div class="foot">'):];out=prefix+nav+content+footer
js='''<script id="schedule-data" type="application/json">'''+json.dumps(M,ensure_ascii=False).replace('</',r'<\/')+'''</script><script>(()=>{const S=JSON.parse(document.getElementById('schedule-data').textContent),ds=document.getElementById('newdays'),op=document.getElementById('newoption'),vs=document.getElementById('newvisit'),pr=document.getElementById('newpre');S.late_entry.forEach(x=>ds.add(new Option(x.entry_date+' / '+x.days+'天',x.days)));ds.value='7';const money=x=>x===null?'不可达':'$'+x.toFixed(2);function updateSchedule(){const r=S.late_entry.find(x=>x.days===+ds.value),z=r.options[op.value],tail=pr.checked?(vs.checked?'pre_owned_visit_incremental':'pre_owned_no_visit_incremental'):(vs.checked?'visit':'no_visit');let a,b;a=z['ordinary_'+tail];b=z['private_'+tail];let vals=[['普通理论最低期望',money(a.expected)],['私密理论最低期望',money(b.expected)],['普通中位 / 90%分位',money(a.P50)+' / '+money(a.P90)],['私密中位 / 90%分位',money(b.P50)+' / '+money(b.P90)],['最多完整抢购场',op.value==='regular_only'?'0':r.complete_flash_windows_max],['免费总币均值',vs.checked?r.free_mean.toFixed(2):r.days],['正常最大可消费币',z.paid_capacity+(vs.checked?r.free_max:r.days)+(pr.checked?75:0)],['含预购99.99总私密现金',pr.checked&&b.expected!==null?money(b.expected+99.99):'未额外计前置']];document.getElementById('newmetrics').innerHTML=vals.map(([k,v])=>'<div class="metric"><span>'+k+'</span><b>'+v+'</b></div>').join('');document.getElementById('newnote').textContent='均为正常限购、完整场次及库存足够情景；已过场次不适用。'+(pr.checked?'前两项为已购预购的增量现金，总额另加99.99。':'无预购库存。')+'免费访币按离散结果逐次最优采购再加权；不是玩家参与率预测。'}[ds,op,vs,pr].forEach(e=>e.onchange=updateSchedule);updateSchedule();})();</script>'''
out=out.replace('</body>',js+'</body>')
for ext,value in [('md',md),('html',out)]:
 p=R/f'03_老虎机整体数值_讨论稿_20261105_1501.{ext}';p.write_text(value,encoding='utf-8');(R/f'03_老虎机整体数值_讨论稿.{ext}').write_bytes(p.read_bytes())
(E/'决策清单.json').write_text(json.dumps(dec,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
files=[R/f'03_老虎机整体数值_讨论稿{x}.{ext}' for x in ['', '_20261105_1501'] for ext in ['md','html']]+[E/'计算结果.json',E/'决策清单.json']
(E/'交付指纹.json').write_text(json.dumps({str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in files},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'tabs':len(neworder),'decisions':len(dec),'proposal_count':len(pending),'dated_html':str(files[3]),'review_attached':review.exists()},ensure_ascii=False))
