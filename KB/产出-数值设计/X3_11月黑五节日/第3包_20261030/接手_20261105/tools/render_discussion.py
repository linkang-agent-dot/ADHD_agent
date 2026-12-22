"""Full discussion report: decision register + tabbed standalone HTML. KB only."""
from pathlib import Path
import hashlib,html,json,math,re,subprocess,sys
import markdown
from discussion_item_names import materialize,full,GLOSSARY
R=Path(__file__).resolve().parents[1];E=R/'整体数值_讨论稿_证据'
if (R/'档期顺延_1501_证据/计算结果.json').exists() and '--history-1406' not in sys.argv:
 raise SystemExit(subprocess.call([sys.executable,str(R/'tools/render_schedule_1501.py')]))
if (R/'月亮球兑换券_调查证据/月亮球调查.md').exists() and '--history-1406' not in sys.argv:
 raise SystemExit(subprocess.call([sys.executable,str(R/'tools/extend_moon_discussion.py')]))
if (R/'整体数值_用户口径_1439_证据/计算结果.json').exists() and '--history-1406' not in sys.argv:
 raise SystemExit(subprocess.call([sys.executable,str(R/'tools/render_1439.py')]))
D=json.loads((E/'计算扩展.json').read_text(encoding='utf-8')); V=D['base_v1']
MD=R/'03_老虎机整体数值_讨论稿.md'; HT=R/'03_老虎机整体数值_讨论稿.html'
if '--history-1406' in sys.argv:
 MD=R/'03_老虎机整体数值_讨论稿_20261105_1406_历史.md'
 HT=R/'03_老虎机整体数值_讨论稿_20261105_1406_历史.html'
def table(h,rr):return '\n'.join(['|'+'|'.join(h)+'|','|'+'|'.join(['---']*len(h))+'|']+['|'+'|'.join(str(v).replace('|','／').replace('\n','<br>') for v in r)+'|' for r in rr])
def f(x):return f'{x:,.2f}'
def money(x):return '不可达' if x is None else '$'+f(x)
def pct(x):return f'{100*x:.4f}%'
names={'COIN':'E','CORE':'H','BOX':'B','COUPON':'3740券','19003':'传奇书19003','4302':'自选箱4302','52003':'信物52003','5304403':'基础5304403','5304405':'私密5304405'}
def reward(rs):
 out=[]
 for i,n in rs:
  if i=='COIN':out.append(f'星璃兑换币×{n}〔拟新增，ID待分配；累计80枚可换传奇技能书（19003）×1等5种，完整清单见第6页〕')
  elif i=='CORE':out.append(f'星璃大奖核×{n}〔拟新增，ID待分配；累计2100枚可换魔法女神赫卡忒·高级皮肤（5304411）×1等3种，完整清单见顶部〕')
  elif i=='BOX':out.append(f'星璃补给箱×{n}〔拟新增，ID待分配；每箱开兑换币20/40/80枚，累计80枚可换传奇技能书（19003）×1等5种〕')
  elif i=='COUPON':out.append(f'礼包2倍券×{n}〔拟新增，ID待分配；可另付19.99美元购买异国美酒（7002）×20，额外10瓶〕')
  else:out.append(full(i)+'×'+str(n))
 return '＋'.join(out)
S={
'S1':('用户任务与11-04草稿','C:/ADHD_agent/CodexDispatch/drafts/20261104_老虎机正式数值方案.md'),
'S2':('P2冻结真源清单',str(R.parent/'_sources/p2_slot_config_manifest.json')),
'S3':('P2原始216奖励',str(R.parent/'_sources/p2_slot_config_2188_20261029T170523Z.csv')),
'S4':('X3旧v1完整计算',str(R.parent/'老虎机正式数值_20261104/计算结果.json')),
'S5':('福箱完整材料账v2',str(R.parent/'老虎机正式数值_20261104/福箱对齐_v2/福箱vs老虎机.md')),
'S6':('外显价位阶梯含10-10更新','C:/Users/linkang/.claude/projects/C--Users-linkang/memory/project_x3_cosmetic_price_ladder.md'),
'S7':('ROI唯一口径','C:/Users/linkang/.claude/projects/C--Users-linkang/memory/reference_x3_roi_valuation.md'),
'S8':('付费梯度与单笔舒适区','C:/Users/linkang/.claude/projects/C--Users-linkang/memory/reference_x3_festival_spend_gradient.md'),
'S9':('历史收入/人数冻结','C:/ADHD_agent/KB/产出-数据分析/X3_周年庆_整体回归_20261008/gradient.json'),
'S10':('大富翁P1入口',str(R.parents[1]/'大富翁P1_艾琳娜/_目录说明.md')),
'S11':('大富翁P2入口',str(R.parents[1]/'大富翁P2_克里斯塔尔/_目录说明.md')),
'S12':('大富翁P3入口',str(R.parents[1]/'大富翁P3_爱莉希雅/_目录说明.md')),
'S13':('大富翁P4入口',str(R.parents[1]/'大富翁P4_星璃/_目录说明.md')),
'S14':('海妖50/100/200目标',str(R.parents[1]/'海妖挖孔排行榜_3768/收口_20261102/50_100_200改版/用户目标与换算.md')),
'S15':('周年弹珠最新v0.5含9-1更新','C:/ADHD_agent/KB/产出-数值设计/X3_周年庆/弹珠Gacha_兑换商店与排行榜_v0.1.html'),
'S16':('周年弹珠早期v0.2已被更新','C:/ADHD_agent/KB/产出-数值设计/X3_周年庆/弹珠Gacha_完整礼包与玩家旅程_v0.2.html'),
'S17':('3735最新本期限购',str(R.parent/'3735黑五特惠_20261104/README.md')),
'S18':('3735已定稿九包最终表',str(R.parent/'3735黑五特惠_20261104/3735定稿九包_平时价vs黑五价_20261104.html')),
'S19':('R6固定源与迁移机器证据',str(R/'最新基线_b776/verification.json')),
'S20':('整体v1基线模型',str(R/'整体数值_v1_证据/计算结果.json')),
'S21':('本次扩展模型',str(E/'计算扩展.json')),
'S22':('黑五旧排期仅历史',str(R.parents[1]/'黑五三周排期_v0.2_20261013.md')),
'S23':('四期当前Voyage表','D:/X3Worktrees/bf-slot-df-b776-20261105/gdconfig/tsv/ActvVoyage__ActvVoyage.tsv'),
'S24':('福箱4000用户决定',str(R.parents[1]/'黑五福箱_去本服榜改4000次_20261102.md')),
}
for k,(t,p) in S.items():assert Path(p).is_file(),(k,p)
registry=[]
def decisions(ch,rows):
 for row in rows:
  ident,topic,current,source,options,impact,question=row
  registry.append(dict(id=ident,chapter=ch,topic=topic,current=current,source=source,options=options,impact=impact,question=question))
 return table(['决策点／编号','现值或本版建议','出处与依据','可选区间（非批准）','付费／投放影响','要拍板的问题'],[[a+' '+b,c,d,e,g,h] for a,b,c,d,e,g,h in rows])
ch=[]
intro='''用户关心：整条老虎机怎样承接七天内的付费深度，各项数值为什么这样定、能怎么改、会多投多少，哪些结论现在仍缺证据。

**这是全面讨论稿，全部建议值未批准、未写配置。** 基线仍是25S首档→2000S基础→3000S星璃私密5304405→4000S完整至尊保底；不是把旧02或整体v1自动转成定稿。本文每个决策项均列现值/建议、出处、可选区间、影响与问题。来源S编号在来源页解析到本地真源与SHA。

模型口径：1USD=500钻；价位与道具投放先对照现役，再核整活动材料ROI；外显不编钻价。主池精确EV、采购DP、每日14状态为数学计算；H停止时间与分位为固定种子模拟；R预算是情景，历史ARPC才是观察值。没有真实付费数据支撑的“提升收入”只列条件和检验办法。

本轮只修改KB文档、模型和HTML，不动WT配置、Unity、主仓、部署或iGame，不提交/推送/合入。阶段3按最新任务11-27～12-03七天；S22旧11-20日期不采用。
'''
ch.append(('总览',intro))
p=table(['售价','S','直给钻','2022数量','日限购','仅直给钻ROI／含VIP'],[[money(p['cents']/100),p['S'],p['gems'],p['vip'],p['daily_limit'],f"{p['gems']/(p['cents']/100*500):.4f}／{(p['gems']+p['vip']*200)/(p['cents']/100*500):.4f}"] for p in V['paid_packs']])
ch.append(('1 货币与价格',f'''S=3791001入场币；E普通兑换币、H大奖核为双产出货币；B只装E。现金/每日免费→S→材料+B/E/H→有限货架/外显。**E/H/B不能反换S；不存在回币连抽。** 单抽1S，×5/×10扣5/10S、只抽一次结果并同比发奖；没有十连折扣。

{p}

S不按包价直接估价值。每名玩家七天付费最多9975S/$1994.58，免费7S，合9982S；每档价格同倍数、分价仅尾数差。VIP历史200钻/份缺纯直购背书，始终提供剔除列。主玩法EV和礼包ROI不可重复相加。

'''+decisions(1,[
('C01','单抽消耗','1S/次','S2 cost21219743=1；S5 v2','保留1；恢复旧5必须所有供给/阈值同倍换算','单位改动不应伪造涨价；孤立改一端会差5倍','确认1S统一单位？'),
('C02','售币率','约5S/$','S5福箱4钥匙/$；S20','4/5/6S/$敏感性，未整链重算后两者','6相对5多20%随机产出；固定3000S名义从600降500','保留5还是按完整阶梯调？'),
('C03','货架价位','4.99/9.99/19.99/49.99/99.99','S8中小R单笔舒适区；S5','删99.99或加29.99须重新做限购采购DP','低档参与与高档便捷；不是要求中R单笔49.99','五档全保留吗？'),
('C04','日限购','1/1/1/1/2','S20；S21晚入场容量','99.99档日限1/2/不限；其余1','限1每天少500S/$99.99；最后两天追私密已受阻','限购服务节奏还是允许末日追赶？'),
('C05','直给钻/VIP','按面额钻+2022×5/$','S5福箱、S18同档；S7唯一账','钻/VIP保持；削减须同比重算所有比较','直给约1倍，VIP历史约2倍；掩盖材料稀释风险','是否沿标准同档结构？'),
('C06','免费供给','1S/日、最多7','S2一免费机会结构、S20','1/2/3S每天：7/14/21，仍不到25首档','新增1S每天每参与者增7次主池期望、35分理论上限','免费只体验还是要触首档？'),
('C07','跨玩法供币','基线0、无其它活动赠S','S20边界；S5伴随来源教训','0或明确赠10/25/50S，须绑定一次性/资格','每赠50S使私人现金深度约降10美元，并新增EV','是否给每日包/累充/拼图S？'),
('C08','3740叠加','500S整期1券、只11600的7002翻2','S20；S19现役Pack→Reward链','0/1券；倍率只2，不扩售S包','每多1券最多多10瓶酒且另付19.99；不可翻S积分','券供给、白名单和上限是否一起接受？'),
('C09','金砖/平台价格','S门槛不变，现金DP按美元标称路径','S7唯一单位、S19支付边界','支持现役支付方式；优惠率按真实订单另列','折扣券/OAP充值和礼包消费不能重复记收入/积分','是否需要现金优惠敏感性单独评估？'),
])) )
ch[-1]=(ch[-1][0],ch[-1][1]+'''\n\n### 3740一张券的完整条件账\n\n500S阶段整期最多1张；最低混采99.87美元获得资格，使用券另买Pack11600实付19.99，总119.86。11600→Reward8994→7002×10，2倍券后20瓶、额外10瓶。ActivityCfgID103791、PriceDollar1999为美分、PackIDs=[11600]、BonusItemIDs=[7002]、Multiplier=2；CouponItemID/规则ID尚未占号，正式GiftCoupon TSV未落，不能称已生效。4903007不在本版。售S包、S/E/H/B、1002钻、2022、积分和榜分均排除，不与其它券叠乘；现版规则是一单消耗一券。未用券不当作已发美酒计进ROI；用了券要把19.99全额和实际20瓶另列，不再把10瓶原奖励重复计价。\n''')
groups=[]
raw=list(__import__('csv').DictReader(Path(S['S3'][1]).open(encoding='utf-8-sig')));p2={}
for r in raw:
 sy=json.loads(r['A_ARR_symbols']);same=max(sy.count(x) for x in sy);symbol=0 if same==1 else next(x for x in sy if sy.count(x)==same)
 rr=json.loads(r['A_ARR_reward']);p2[(same,symbol)]='＋'.join(str(x['id'])+'×'+str(x['val']) for x in rr)
for g in V['groups']:
 rs=dict(g['reward']);val=sum(rs.get(i,0)*V['unit'][i] for i in ['19003','4302','52003'])+6.25*(rs.get('COIN',0)+28*rs.get('BOX',0))
 groups.append(['全不同' if g['same']==1 else f"符号{g['symbol']}·{g['same']}同",pct(g['probability']),p2[(g['same'],g['symbol'])],reward(g['reward']),'不估钻价；兑换物见右侧' if rs.get('CORE',0) else f(val),'H换魔法女神赫卡忒·高级皮肤（5304411）×1等3种，见顶部' if rs.get('CORE',0) else 'E前7200边际上界'])
ch.append(('2 奖池与波动',table(['组合','概率','P2原始奖励','X3建议×1','条件材料钻值','边界'],groups)+f'''

权重总计1,000,000，216行、13组合；保留P2联合权重与倍率骨架，**原P2物品/数量并非原样复制**。P2的满月宝箱（111130233）二同×2/三同×5，改为X3拟新增星璃补给箱二同×1/三同×2；累计80枚箱内兑换币可换传奇技能书（19003）×1等5种。材料映射与E/H属于X3设计。P2绝对养成价值不能平移X3。

每S书0.054、箱0.038995、信物0.026995、E15.088565、H0.451995。B每箱20/40/80E，概率70/25/5%，均值28、方差216。E前7200按6.25钻/E计主池EV273.082531钻/S；货架耗尽后按3.125计225.930766。主池名义材料返还率=EV÷100钻/S，前段273.08%、后段225.93%，不是包括外显的总返奖率，也不是可提现回报；礼包直给、阶段、每日另进总账。

H每次0/1/3概率68.8005/24.1995/7%；均值0.451995、方差0.66769552。固定消耗nS、全用倍率m且可整除时，H方差=n×m×0.66769552：同样1000S，×1/5/10的标准差25.84/57.78/81.71H；均值始终451.995H。主池材料前段单S方差437018.486钻²（B独立开箱假设），倍率m的方差是n×[m×436638.7563+379.7297]，不能把B内部独立随机也错误放大m倍。榜分均值2.95985/S、方差1.51840798/次。

连续k个×1请求无H概率0.688005^k；10次约{pct(.688005**10)}、20次约{pct(.688005**20)}，没有额外软保底。固定阶段H是进度补偿；4000S硬保底才是个人最坏外显成本。单人极差可以全程主池H=0、书/信物=0，阶段仍兑现；任何抽数之前的概率收益都不是承诺。

'''+decisions(2,[
('P01','联合权重','P2 216行总权重100万','S2/3；S4冻结216CSV','保留或逐组微调±10%相对权重敏感性，必须归一化','权重变动会同时改每日、榜、H尾部和材料','保留源权重作为首版吗？'),
('P02','大奖直掉','基础/私密/整套本体0%','S20阶段/兑换设计','维持0；新增0.01%～0.05%仅为待建模候选','一旦直掉会显著降低私密P50/早领，改变付费承诺','要确定路线还是增加极稀直掉？'),
('P03','H掉落','31.1995%请求，1或3H','S2骨架、S20映射','保持；H数量×0.8/1/1.2需同步阶段和价格','同价格下H+20%会提前整套；不是皮肤掉率31%','H进度强度要甜还是稳？'),
('P04','材料数量','书1/3、箱1/2、信物1/2','S4/5已核成交账、S21敞口','各行保持；降/升10%须整数化并重算','不是单看关联性；箱选加速的总量最大','哪些养成线必须压量？'),
('P05','补给箱B','只E20/40/80，70/25/5%','S4新专属箱方案','E均值20/28/40候选；不放S/H','均值+12E每箱使每S额外0.54006E；不能改共享1074','保留B层随机还是固定28E？'),
('P06','软保底','无；以阶段补H和4000S兜底','S20无需新增随机协议','无；或连续10/20无H补1H需新联合模型','强制补H会改变均值及其它结果概率，现版未计入','需要短连败安慰机制吗？'),
('P07','连击/倍数','没有连击加成；×1/5/10一次随机','S2 cost数组与S20','仅现倍率；取消×10或开放多独立抽需另案','倍率放大方差，达到阈值的停止均值可能改变','允许玩家自行承担×10波动吗？'),
('P08','概率展示','展示13组合及216联合解释','S2真实联合分布','13组合主展示、216明细折叠；不标独立轴率','错误轴率会误导高倍率/三同概率','是否同时展示H请求概率和阶段保底？'),
])) )
st=table(['累计S','本档奖励','七天最低采购'],[[s,reward(rs),money(next((x['cash_usd'] for x in V['minimum_paths'] if x['target_S']==s),None))] for s,rs in V['stages']])
core=table(['倍率','整套首次S均值','S P50/P90','99.99补货期望实付','真实实付P50/P90'],[[x['multiplier'],f(x['mean_first_S']),'/'.join(f'{z:.0f}' for z in x['S_p10_p50_p90_p99'][1:3]),money(x['greedy_99_99_policy_expected_cash']),'/'.join(money(z) for z in x['greedy_99_99_policy_p10_p50_p90_cash'][1:])] for x in V['core_models']])
ch.append(('3 阶段与星璃',st+f'''

全阶段合计E120、书3、H2800、基础/私密各1、券1。H商品5304411=2100、5304412=500、82046=200，各限1。完整至尊定义是基础5304403＋三件组件齐，不是仅拿5304411预览物。阶段不日重置，按累计消耗S，×10算10S。

**星璃私密3000S固定发1，无随机提前。** 明确“六包99.99、七天领7免费”的执行策略下，最低该路线=期望=P50=P90=$599.94；七天混合采购数学最低$599.75。后者是另一条规划路线，不是全体玩家花费分布。无初始币且只剩两天时该门槛不可买达；本体英雄资格/IsHide未落实会让奖励不能用，尚非可上线商品。

{core}

严格早于私密的精确卷积（最后一次门槛前请求）：×1在2999S约2.404494e-50，×5在2995S约1.3397574e-11，×10在2990S约1.1715373e-6（0.00011715%）。与“截至3000S”不同：当档额外400H会跳增齐套率；v1的×10样本1.378%统计的是≤3000S，不能说早于私密。已在本稿更正，旧v1仅保留追溯。

上述整套模拟每倍率50,000样本、种子37911105+m，均值标准误约0.49/0.97/1.22S。按名义5S/$的消费均值为$743.47/$740.76/$736.99；它不等于真实补包期望。最坏4000S，七天混采$799.73、八包99.99路线$799.92。理论最早2000S/$399.78（极小概率），并未硬禁止整套早于私密。

私密门槛敏感性（仍固定、未改其它阶段）：

'''+table(['候选私密S','名义美元','七天混采最低','解释'],[[x['S'],money(x['nominal_usd']),money(x['seven_day_min']),'现版基线' if x['S']==3000 else '敏感性，必须重排其它档与H'] for x in D['private_threshold_options']])+'''

S6中9月24日“私密800”的早期设想已被后续方案演变覆盖；10月8日400BP方案于10月10日撤销，现役可核两期私密累充各600。福箱艾琳娜基础5304702在4000次；私密5304704仍给累充名额，不等于4000次发私密。星璃5304405只进入本案；两款Reward当前均未正式投放，不能称已删已有奖。

'''+decisions(3,[
('T01','整体品质阶梯','2000基础/3000私密/4000整套','S6最新600锚；S20','基础1500～2500、私密2500～4000、整套3500～5000敏感性','目标约400/600/800；改变一档会影响其它皮肤相对位置','先定整条阶梯而非独审私密吗？'),
('T02','私密获得方式','3000S固定，P50=P90同路线599.94','S6、S20固定阶段','固定；或概率+3000保底须新增模型','随机提前降低平均价但增加不确定；固定更易沟通','私密保持固定累计吗？'),
('T03','H总价/拆价','2800=2100+500+200','S20为本期新设计','总价2400/2800/3200敏感性，阶段总和同步','决定整套均值与3000前提前概率；不能冒称历史价','接受拆价还是更均匀组件？'),
('T04','最后一档补H','4000S发1680H，前面1120H','S20随机0也能全套','末档分为3500/4000两段或保留单段','3000→4000有价值悬崖，拆档改善过渡也会提前停','要不要3500中间档？'),
('T05','至尊先于私密','允许低概率随机先齐','S21精确卷积：×10严格早于3000概率0.00011715%；S20截至3000含当档H样本1.378%','允许；或3000阶段达成才可兑5304411','新增阶段门禁锁住提前但需代码/文案配合','品质顺序必须绝对保证吗？'),
('T06','首档','25S给20E','S8低笔价位、S20','25/40/50S；免费达档另增免费供给','25让4.99一包触档，7免费不触档','首档偏付费还是覆盖免费？'),
('T07','重复拥有补偿','本期每件限1；已有组件补偿未定','S6旧独占/返场差异、S19','不兑重复/等额H返/专属补偿，禁无限循环','返H可能加速其它组件；没有价值锚不能乱折钻','返场/已有皮玩家怎样处理？'),
('T08','本体与渠道资格','需有星璃本体；私密IsHide=1尚待落实','S19接手事实','限制可见或提供明确本体渠道；不把本体当免费','缺本体额外成本不在599.94里，影响购买预期','先有英雄还是同期配本体？'),
])) )
scenario=table(['R定位（指定预算）','实付','S／阶段','书／箱／信物期望','E／H期望','基础／私密／整套保证'],[[s['role'],money(s['cash_usd']),str(s['spent_S'])+'／'+str(max([x for x,_ in V['stages'] if x<=s['spent_S']],default=0)),f"{s['main_expected']['19003']+s['stages'].get('19003',0):.2f}／{s['main_expected']['4302']:.2f}／{s['main_expected']['52003']:.2f}",f"{s['E_mean']:.2f}／{s['H_mean_before_cosmetic_spend']:.2f}",f"{s['legend_skin_probability']}／{s['private_skin_probability']}／{int(s['full_set_guaranteed'])}"] for s in V['scenarios']])
hist=table(['历史窗口／R','人数','收入','ARPC均值','机械折七天均值'],[[x['festival']+' '+str(x['days'])+'天／'+x['role'],x['payers'],money(x['revenue']),money(x['ARPC']),money(x['seven_day_linear_reference'])] for x in D['history_ARPC'] if x['role']!='非R'])
depth=table(['大档路径实付','消耗S','最高阶段','H均值','整套概率×1／5／10','已保证私密'],[[money(x['cash']),x['S'],x['stage'],f(x['H_mean']),'/'.join(pct(x['by_multiplier'][str(m)]['full_set_probability']) for m in [1,5,10]),'是' if x['private_fixed'] else '否'] for x in D['budget_depth'] if x['cash']>=299])
ch.append(('4 分R与ARPC',scenario+'''

上表是六条指定购买路线，不是各R人均预测。E按七天均匀×1和精确每日计算；R标签表示投放定位，实际付费分群按既有数据快照，不能用金额反向定义R。免费无S外源，主池书/箱/信物各0.378/0.272965/0.188965；7S没有阶段/券/皮肤保证，H理论最多21仍买不起200H最低组件。

实际历史均值现算（ARPC=节日白名单收入÷该窗口付费人数，非DAU分母、非中位；收入已在历史JSON汇总，未新查数仓）：

'''+hist+'''

周年全体294183/2033=144.7039（31天）；马戏71105/1078=65.9601（14天）。机械七天分别32.6751/32.9801，只作期长参考，不能当真实七天cohort收入。周年分档收入合计比总表多$1，人数一致；原因本轮未证实，保留残差，整体用总表、分R用分档，未偷偷抹平。非R标签是快照后首充者，不用于免费预测。

300～800深度的新10万样本H分布：

'''+depth+'''

**是否达到“大R推到300–800、超R不在300停”：结构有承接，行为效果尚未证明。** 约300美元只有H与材料、下一档400基础；500有H节点、600私密、800整套保底。H货币能否吸引继续付费、私密资格与展示是否足够，不能由均值数学推出。3000→4000节点稀疏，随机性也会让少数玩家提前完工；如果增加3500档，必须重算停止分布。

评估收入用同R、同服龄、同七天窗口：槽机参与率、参与者ARPC、全节日ARPC、300→400→600→800转化和付费留存一起看。Δ全节日ARPC=Σ各R占比×参与率×增购概率×增购额－其它模块被替代收入/全体付费人数。例：每100名目标玩家中10名从300增到600，毛增3000，即目标人均+30；若原本会另买3000的开箱则净增0。仅代数敏感性，不是预测，也不是分服A/B安排。

'''+decisions(4,[
('R01','R级预算','0/4.99/49.99/199.96/599.94/799.92情景','S8/9历史、S20路径','中R改多笔9.99/19.99；大R300～800是目标情景','历史大R七天均值68～89远低300，不能强称全体达成','大R转化目标人群占比定多少？'),
('R02','收入目标','不填无依据提升百分比','S9均值重算、S21','先定全节日ARPC不降、再给槽机贡献目标','槽机变好卖可能只是替代开箱/3735','接受用节日总收入验证净增吗？'),
('R03','300美元停点','1507S仅H/材料，无基础保证','S21预算深度','新增1500可见奖或保持400基础','加奖可能填停滞也可能让300成为更强终点','300附近需要可见目标还是导向400？'),
('R04','600后目标','4000保底，无3500阶段','S6头部5000节点拉力、S20','3500补小档/只最后补/两档H拆分','不能仅靠价格更高；需要完整至尊差异可见','私密后怎样呈现再付200的理由？'),
('R05','中小R价值','无保证皮肤，靠书/店/每日','S8舒适区、S20','低档返场外显可另案，或只养成材料','新增皮会与海妖50/100普通皮定位冲突','中小R必须有永久外显吗？'),
])) )
expo=table(['情景／实付','书（阶段后）','信物（店前）','4302箱','箱全选加速小时','箱全选木板','箱全选金属','直给钻'],[[x['scenario']+'／'+money(x['cash_usd']),f(x['expected_books_before_E_shop']),f(x['expected_tokens_before_E_shop']),f(x['expected_boxes']),f(x['all_box_to_speed_hours_mean']),f(x['all_box_to_wood_mean']),f(x['all_box_to_metal_mean']),x['fixed_gems']] for x in D['exposure']])
mx=D['exposure'][-1]
flow=table(['道具','本账单价钻','当前Reward组数','本版同量变化影响'],[[i,V['unit'].get(i,'无单独定价'),x['unique_reward_groups'],'只说明流通度，不是历史发放量'] for i,x in D['flow_audit'].items()])
ch.append(('5 投放与敞口',expo+f'''

加速/木板/金属/信物选项互斥：这是把所有箱都选同一出口的独立压力情景，不可把三列加成同一玩家收益。4302实际Reward1506为信物1/保护液1/木板20/金属10/1h加速4/书1；成交单价分别1000/1000/50/125/800/500钻，故最高每箱3200钻。选资源时真实价值低于按加速估算上界。E店另最多书20、信物10、木板250、金属100；这些库存不能普发给每条预算情景，E不足时须按实际整数购买选择。

三个指标必须同时看：单价×数量=总敞口。满购例：书500钻×542.028本=271014钻（未计E店最多20）；信物1000×269.46409=269464.09钻（另店10、排名最多20）；4302最优3200×389.24809=1245593.888钻。若全选木板：50×7784.9618=389248.09钻；全选金属125×3892.4809=486560.1125钻；全选加速800×1556.99236小时=1245593.888钻。私密预算3007S仅箱就约117.26个，可变469.03小时、2345.16木板或1172.58金属；这是实质养成敞口，不是“相关道具已流通所以安全”。

满购直给997500钻、2022×9975；阶段基础/私密各1、三H组件各限1，券1额外最多10酒。随机主池H期望4511.81409，加阶段2800=7311.81409，E含每日满额的期望上界151434.05583。随机全链单项保守上界：书29969、信物19994（含店与榜1）、箱19964；不是精确可达最大值，互斥极端不能相加。盒内选书/信物额外的极端不与“主池全书/信物”同时发生；这些上界以每S最高3书/2信物已覆盖箱选1本/1信物，店另计。

本期单人养成影响要对照升级需求和现有余额：117.26箱选信物会使私密路线信物从主池81.17增至约198.43（另店/榜），选书则在阶段后165.38基础上增117.26。当前未取得按R级持有量、英雄升星/技能消耗缺口，不能换算“升几星/毕业率”或宣称无冲击；此项列为定量业务决策，选定资源方向后需拉对应消耗链/玩家余额才能放行。

全服任一道具敞口=Σ预算人群人数×对应条件期望＋真实排名奖；全服皮肤数受达到阶段人数限制、每人最多1，榜最多20/服。图中人数输入只是用户指定的同预算压力人数，没有默认参与率；1000名满购玩家会产生约53.9万主池技能书，不代表预测真的有1000名满购。排名信物总141/服/期另加，不按1000人各发冠军。

'''+flow+'''

'''+decisions(5,[
('E01','信物总敞口','3007S主池81.17+箱至多117.26均值+E店≤10+榜≤20','S21实算数量、S7单价1000','保留或下修信物组合/箱选择，不直接改共享4302','最多约228.43的不同条件叠加，与英雄线消费需对齐','信物/书哪条线允许更大投放？'),
('E02','资源/加速出口','4302全选加速为价值上界','S4 Reward1506、S21数量×单价','保留通用箱/新专属等值箱/删箱需重新估值','删加速会降最高EV；改共享箱影响其它40组Reward','接受通用箱自由选还是活动专属？'),
('E03','敞口封顶','9975付费S+7免费，后4000仍能买','S20/21容量','4000后停卖/继续卖/额外循环奖不建议','继续到9982主要多材料与榜分，无新保证外显','整套后货架是否保留用于冲榜？'),
('E04','养成冲击','已算每人单位与总量；缺R级库存/耗用分布','S21压力情景、S8流量方法','定单人上限或取得真实余额后定','不能凭Reward组数证明安全或用未知面值补ROI','可接受一周增加多少书/信物/小时？'),
('E05','服务器规模','以实际参与/预算分布输入，不假设全服104都买','S19原DAU104参考、S21','小/中/大服按真实N代入，无固定预测','名额20可能过宽/过窄，榜奖不能按玩家数倍增','按服段调整名额还是统一？'),
('E06','英雄私密总张数','星璃/艾琳娜各渠道每人最多1','S6/19渠道事实','限定渠道不重复；已有物另定补偿','全服发行量依达档人数，不能按中奖EV算稀缺','新品是否允许同期/后续返场？'),
])) )
recycle=table(['情景','E+H全部不兑的返钻期望上界','已花E/H不可再次补','未开B单项最多'],[[x['scenario'],f(x['recycle_all_EH_upper_mean']),'是',x['max_unopened_B_recycle']] for x in D['exposure']])
ch.append(('6 每日与兑换',table(['E货架','价格','奖励','全期限购'],[['书',80,'19003×1',20],['金属',80,'55101×4',25],['木板',80,'55100×10',25],['信物',160,'52003×1',10],['尾币',80,'钻250','不限']])+'''

前四类总7200E/45000钻，单位都是6.25钻/E；耗尽后3.125钻/E，兑换整数80E一档，万能传奇信物（52003）×1需160枚。最优材料值的计算：将兑换币余额除以80并向下取整，前90份每份500钻，超过90份的部分每份250钻，余币若回收另按1钻；传奇技能书（19003）、高级木板（55100）、神秘金属（55101）的库存可补齐信物兑换的奇偶差，因此90份80枚兑换币的高价值货架可达。**把平均币数代入兑换函数，只能得到分数松弛上界，不能代替先按每个随机币数做整数兑换、再对所得物品价值求平均。** 正式上线账须按随机库存、限购和真实选择重算；当前比较保留老虎机上界对福箱可行路径下界，不假称精确总ROI。

每日符号4/6/2/1/3/5，依次目标1/3/3/2/2/2，E奖励10/10/15/15/20/30；每日≤100、七天≤700。按首次出现顺序逐符号、前档达标动态解锁、未解锁不追溯；14状态精算。×10同结果会按10倍计符号但不能按十个独立结果完成多种符号。每日独立壳AO103792关联主103791，商店103793；不能创建第二份经济账。

结束建议S/E/H/未开B均R2100每个1钻，券未预约则到期0；仍属新增待拍板，R6仅S配置不能冒称四项已生效。回收B不按箱内E期望28补，更不能先补B又开E再补；H兑外显后只补剩余。满购若根本没抽，最多9975购币+7免费=9982钻补偿，不应再同时计抽奖产出。若已全抽、E/H都不兑，返钻量级见下；E高价商店不消费造成的机会损失大于补钻，回收不应反成最优拿材料路线。

'''+recycle+'''

H全套已花2800时，满购H余额期望约4511.814（假设保证齐套、持有资格无缺陷），E是否兑换另算；晚到奖励、已预约未决支付必须按源实例快照结算再做过期处理，结算顺序需程序验收。

'''+decisions(6,[
('D01','每日任务目标','1/3/3/2/2/2、E总100/日','S2顺序骨架、S20精算','总80/100/120E敏感性，不加S/H','七天最多差140E，前店价值875钻；依倍率完成率不同','每日偏上线体验还是付费消耗？'),
('D02','每日断档','前置顺序、当日不追溯','S20真实ApplySymbols规则','保持/改并行或追溯需程序','并行会显著提高低R所得，需重跑Markov','保留原P2顺序体验吗？'),
('D03','E货架比例','80E书/4金属/10木、160E信物','S7实际供给价、S20','维持；价格±20%敏感性；库存同步审','所有高值比率一致，收紧库存会让后段返钻更早','优先哪条养成出口？'),
('D04','尾币','80E换250钻不限','S20前/后边际2:1','160/250/400钻每80E候选','尾部返钻每提高1钻/E，满购约14万E额外暴露','尾币需要保值还是明显降档？'),
('D05','期末回收','四种余额各1钻、券0','S1 R2100规则；S20新增提议','仅S，或S/E/H/B均1；不能高于1','E/H不兑最多大量补钻；需计入材料上界','四余额都补还是只入场币补？'),
('D06','跨期与领奖截止','不跨期；关期/领奖/兑换顺序待定','S19缺口、S13末期回收先例','游戏七天；另0/24小时只兑换宽限需新时窗','宽限期可领奖但不能再购买/抽，避免晚到损失','是否给只兑换不再抽的宽限？'),
])) )
late=table(['剩余可刷新天数','最大可得S','2000基础最低','3000私密最低','4000整套保底最低'],[[x['days_left'],x['capacity_S'],money(x['cost_2000']),money(x['cost_3000']),money(x['cost_4000'])] for x in D['late_entry']])
ch.append(('7 七天节奏与挤占',table(['日','日期','本版建议展示与付费节奏','按99.99档每天2包的累计含免费S'],[[1,'11-27','入口/概率/全阶段可看；不隐藏最后保底',1001],[2,'11-28','2000基础进入可达区间；券只老礼包加购',2002],[3,'11-29','3000私密与4000整套最早都可用全货架达成',3003],[4,'11-30','常规八包99.99可在D4达整套硬保底',4004],[5,'12-01','提醒剩余目标与库存；不临时暗改概率',5005],[6,'12-02','明确零库存两天已不能追私密，不能继续误导',6006],[7,'12-03','倒计时/结算/兑换与订单未决提示',7007]])+'''

表中只99.99×2/日的S是可执行示例，不代表建议每天硬推满购；全货架每天可得1426S。六大包私密可D3取得，整套八大包可D4；全货架最早D3达到4000。只在最后两天加入而没有历史库存，容量不足3000，与是否付得起无关。

'''+late+'''

同期预算要按同一笔订单算一次。3735最新README已把PackDailyRefresh改空＝各主题本期限购，九包若全部可以买，各主题19.99+49.99+99.99=169.97，三主题合509.91美元；最新v8定稿英雄信物56/140/280合476、技能书12/30/60合102，海妖秘币14/35/70合119；船只同舟共济24/60/120合204、木板300/800/1700合2800、航海屏障33/83/166合282。c5bb0e4ea48两张Git对象表已只读展开核得全部9包。旧“每天刷新五天2549.55/395信物”不能套本期限购版。实际一档购后另档是否仍可买、主题窗完整覆盖仍需运行验证。槽机私密599.94+3735全九档509.91=1109.85；再把美酒加购19.99加入为1129.84。两者争用同一预算。v8英雄99.99直接给280信物+60书，相比槽机私密路线599.94主池约81信物+165书（可用约117箱自选），定向养成需求很可能优先买3735；不能用旧47信物版本判断吸引力。3735“平时买齐价/黑五价≥2”的口径剔除钻/VIP，不等于本稿全链材料ROI；对照量与功能，不能跨口径直接比倍数。

如果本期累充600门槛按Price.Points标称档且槽机售币包在白名单，六包99.99有可能同时给艾琳娜私密与星璃私密，是**一次约600花费拿两私密**的交叉补贴；不能再算+600收入，也不能把两皮都宣传600独立成本。若不入白名单，购买者需要额外其它包才能达累充，会明显挤压其它玩法；白名单未落前只列两条件分支，不承诺双皮。OAP买金砖与花金砖买包的充值积分也必须各按既有规则，不能把两次记同一销售额。

若同窗复开福箱：福箱4000艾琳娜基础目标与槽机2000基础争用外显预算；累充/每日等伴随钥匙又会让福箱更便宜。若不复开，则不能再拿福箱同窗免费/累充推算槽机收入。大富翁P4纪念卡100“月下梳妆”展示星璃私密向，但卡面≠5304405可用皮肤；同时卖相近立绘可能有替代体验，亦可能导流，需要展示用途区分。旧排期S22不能作为活动真的同窗证据。

'''+decisions(7,[
('K01','七天窗口','11-27～12-03，以最新任务为准','本轮派单；S22为旧版','七天基线；延长需供给/限购/均值全重算','一天最多1426S，延长会增材料/每日次数','起止UTC和D7领奖宽限由谁统一定？'),
('K02','晚入场补购','当前无补购；两天零库存私密不可达','S21剩余天数DP','末两天99.99限购放开/不补/限购改整期','放开不降名义价但加高R封顶敞口','是否允许最后一天追600/800？'),
('K03','3735并行','本期限购，九包509.91；英雄476信物/102书','S17最新README覆盖S18旧日刷讨论','主题错峰/不弹同日/保留并行；不自行改期','私密+九包1109.85，较历史七天超R均值高','段3资源货架和外显主推如何分工？'),
('K04','累充白名单','售S包计不计尚未落正式','S6私密600、S19当前未投','计入同时两皮/排除/部分包；须用户定','同一600付费可拿两私密与多玩法伴随奖励','接受两款私密同一消费兼得吗？'),
('K05','福箱复开','是否同窗未以旧排期推定','S5伴随供给、S24基础4000','同窗/错峰/取消复开由leader排','深玩法彼此替代，复开历史约衰减需真实窗核','段3最终是否同时开福箱？'),
('K06','头部溢出消费','到4000后只材料/榜','S20随机提前、S21满购9982','停卖/继续冲榜；不加无保底循环外显','若多数800前齐套，可能自然停下，不该假设买满1994','整套后是否还需要收入目标？'),
])) )
hero_rows=[x for x in D['special3735']['packs'] if x['pack'] in ['3735004','3735005','3735006']]
ch[-1]=(ch[-1][0],ch[-1][1]+'\n\n### 3735最新英雄包：按本稿同一成交账重新核算\n\n'+table(['包/实付','固定信物/书','固定价值钻（含VIP）','材料ROI含/不含VIP'],[[x['pack']+'/'+money(x['usd']),str(x['items']['52003'])+'/'+str(x['items']['19003']),f(x['known_gems']),f"{x['known_roi_incl_vip']:.4f}/{x['known_roi_excl_vip']:.4f}"] for x in hero_rows])+f'''\n\n每包已知物齐全，书500/信物1000/阅历0.01/钻1/VIP200，未把“平时核心价/黑五价2倍”冒充本账ROI。相同$99.99：槽机507S的主池/阶段书{D['slot99_comparison']['direct_books_incl_stage']:.3f}、信物{D['slot99_comparison']['direct_tokens']:.3f}、箱{D['slot99_comparison']['boxes']:.3f}；主池、阶段、每日最多700E、E店最优分数上界、H全未兑补钻、直给钻/VIP全部计入后材料ROI≤{D['slot99_comparison']['roi_any_bet_upper_incl_vip']:.4f}。3735顶档同账固定ROI={hero_rows[-1]['known_roi_incl_vip']:.4f}，但不含槽机未来外显价值。**因此材料导向玩家优先3735是明确的结构风险；本稿不以旧低量周包作“不会挤占”保证。**\n''')
ch.append(('8 风险、文案与程序',table(['风险/触发','数值后果','应配合的规则、文案或程序','验证边界'],[
['只展示31.1995%大奖率','误读皮肤概率','写“获得H请求概率”，皮肤直掉0、阶段确定','概率详情和三种倍率实发逐项验'],
['×10当十独立转','低估方差、每日与榜分错误','扣10S抽一次，同比奖励；阶段按10','同种子/请求费用/结果Ack一致'],
['顺序领奖/断线重复','重复阶段H1680可多兑外显','达标与领奖状态唯一，幂等发放；R6遗留待实机','重登/多端/补领与请求重放'],
['每日主从不同实例','同日多拿100E、跨期继承H','AO子壳只归主账；活动实例ID和UTC日锁定','主103791/子103792/店103793'],
['券未知支付放回','多订单重放得多10酒','冻结包内容、未知未决不释放、可靠取消/退款收回','真实成功/失败/取消/超时/退款全链尚未验'],
['H兑后回收全库存','皮肤+2800钻双补','先原子扣H领奖，仅剩余回收；重复头衔先定补偿','关期、领取中、晚邮件交错'],
['B补钻后继续打开','双补1钻再生过期E','期内开箱；期后按B一次回收，不可再开','已读旧配置客户端也必须服务端拒绝'],
['充值退款后保留阶段/排名','净付低但拿600私密/榜奖','沿现役退款撤销/扣回策略，负资产/已消耗特殊处理','未能追回不能伪称闭环'],
['小号刷免费','每号7S/141.81E均值','每账号/活动实例一次免费；无跨号转移假设需实查','不凭多账号存在推断无限收益'],
['Hero本体/IsHide不匹配','花费到档仍不可使用','私密资格/获得跳转/形态与基础依赖、服务器门槛','当前IsHide缺口明确未修'],
['空榜/满榜/同分','资格线不等名次成本','前20、3000资格、同分规则沿服务器现役','不足20空缺，榜1头衔并非独占'],
['营销Tag混口径','17倍面值当成交ROI','标签需重审，不直接把材料3～6倍写在营销Tag','所有新名词/概率/门槛翻译后逐语验'],
])+'''

文案清单：S/E/H/B名称与获得说明、×1/5/10费用提示、13组合概率、B箱内容、所有九档累计及已领状态、H组件限购和前置、星璃本体资格、免费日重置、每日不追溯、3740适用11600/仅7002/到期/加购付费、排行榜3000资格/前20/双渠道头衔、三种关期提示（可抽/只兑换/已回收）。所有数值改变要同步规则TXT、概率页、获取跳转和i18n，不能只改表。

程序配合分级：已有骨架可配置=216权重/映射、阶段、独立每日/兑换、榜；必须新验=主从活动唯一账、跨天/断线、券支付与退款、过期回收；若选新方案才需开发=连续无H软保底、3000阶段兑换门禁、动态补购、兑换宽限/重复外显补偿。未批准前不实现这些分支。

'''+decisions(8,[
('B01','刷取边界','无S回流；免费7/券1/外显限1','S19实现、S20供给图','维持零回流；若返S必须先做吸收/爆炸模型','不能券翻S或B生S，否则供给递归放大','禁止S回流作为固定护栏吗？'),
('B02','重复道具及退款','沿可靠凭证，不承诺当前已实机','S19券/现役退款代码保留','补偿方案需不重复发/不可套利','可用皮肤/已消耗材料追回属于真实经济风险','已有皮/退款负库存怎么收口？'),
('B03','排行榜','本服前20、3000分、1/3/5计分','S20新榜、S2源结构','前3/10/20；资格2000/3000/4000敏感性','资格按均值约203美元但名次不保证；总信物141/服','头衔82046还保留H店双渠道吗？'),
('B04','上线数值告警','当前不设假装已批准的红线','S21敞口、S9历史分母','讨论D1/3/7监控阈值，统计量/分母先定义','异常免费/券/掉落H按请求核，再区分随机尾部','哪些指标异常必须暂停售卖而非改概率？'),
])) )
ch[-1]=(ch[-1][0],ch[-1][1]+'\n\n### 排行榜完整投放账（条件奖励，不普发）\n\n'+table(['本服名次','52003信物','头衔','满额席位'],[[1,20,'82046×1',1],[2,15,'82047×1',1],[3,10,'82047×1',1],['4～10',8,'82048×1',7],['11～20',4,'无',10]])+'''\n\n总信物141/服/期，头衔82046共1、82047共2、82048共7。资格3000分不是3000S：ScoreByResult=1/3/5，均值2.95985分/S，均值达到线约1013.56S、名义202.71美元；无法把资格均值写成保证花费或前20价。1007S×1资格模拟31.186%，3007S因最少每S1分已必达资格，仍不保证名次。单服DAU中位104只是规模参考；不足20人达线就留空，不能自动降线发满141。\n\n82046同时为榜1奖与H店200H商品：榜1获得后非冠军模型2800H不再适用，另一条完整路线只需2600H（若未提前兑换同一头衔），因此会有更早齐套。重复获得补偿尚未定，不能默认返200H或任意折钻。现版停止时间和H概率均按没有榜奖/旧组件的普通新玩家；榜1特例必须单列，不以冠军利益代表所有人。\n''')
compare=table(['模块','R6占位','11-04旧v1/v2','本讨论基线','依据/为何'],[
['S经济','无正常售币，QA1份材料','旧v1 5S一转/30～600；v2 1S/25～500','沿v2 1S、5S/$、免费1','S5完整福箱对照、S20'],
['216奖池','联合结构已搬，QA书/信物','X3材料/E/H/B映射、P2权重','权重保留、材料同v2；明确原P2数量不同','S2/3/4'],
['阶段','20～430等9档占位','v1私密2400/基础3600/保底4800；v2私密2000/基础3000/保底4000','基础2000、私密3000、保底4000；首档25','S6最新600锚与低价参与'],
['H','未成完整经济','v1总400；v2总1600','总2800拆2100/500/200；阶段H同步2800','基础前移后防止常态500就整套；本期新设计待审'],
['券','QA规则、候选白名单','候选待审无完整供券定案','500S一次券，老包11600仅7002翻2','S19现役奖励链、S20'],
['回收','仅S→R2100','v2仅S，E/H不补','提议四余额均1钻、券0','补结束闭环，新增H回收上界'],
['排行','前100/低门槛/同奖占位','v2前20、3000分、分层141信物','沿v2，但明确82046双渠道不是独占','S20/21'],
['本轮扩展','无正式全链','整体v1已有EV/阶段/预算','增加逐项区间/风险、ARPC均值、方差、晚入场DP、全链敞口、同窗冲突与本期限购更新','S21；不把查关联替代实际数量计算'],
])
bench=table(['对标','已核具体值','与槽机关系/禁止混用'],[
['福箱黑五/周年/万圣','3预算完整材料路线含礼包/主池/阶段/有限店，槽机上界6.0147/5.5480/5.3619，福箱下界6.3715/6.5100/6.0599','S5同500钻/USD；只证明这三条路线，无未知物按0，未买BP不能领全轨'],
['福箱艾琳娜','基础5304702累计4000；私密5304704留累充名额','S24/S6：不是4000次给私密，不从累计奖励移不存在的Reward'],
['大富翁P1','AO102815/Voyage2815，岛组11、阶段113、卡97','S10/S23现役行重读；普通罗盘1057/精准1058，存钱罐10/20/30个6点'],
['大富翁P2','AO102816/2816，岛组11、阶段114、卡98','S11/S23，同骨架不等同每期免费/累充库存'],
['大富翁P3','AO102817/2817，岛组11、阶段115、卡99','S12/S23；不能四期各计一次末期回收'],
['大富翁P4','AO102818/2818，岛组11、阶段116、卡100；仅末期回收','S13/S23，和星璃外显需区分卡面/可用皮；跨期S不混罗盘'],
['海妖挖孔','650铲普通7天/1200永久/2400上榜资格，合法路径49.91/99.88/199.76','S14条件联动含拼图40；12端点均值代理不是概率保底，完整ROI尚未闭环'],
['周年弹珠早版→新版','早v0.2约21224高级券/703球，后v0.5实测约2639券/703球、2500券外显','S15最新覆盖S16；不能抄早2万券口径，更不能把外显设计200美元并入材料ROI'],
['3735','本期限购九包509.91；v8英雄信物476+书102，顶档280信物+60书/99.99','S17/18 c5bb终版；核心平时价/黑五价保守≥2，是另一口径，不能直接对槽机总ROI'],
])
ch.append(('9 前版与对标',compare+'''

'''+bench+'''

大富翁同账全流程ROI仍未冒填：现役岛组11的已知平稳落点材料89.3333钻/普通罗盘只是局部下界；缺跨起点、循环阶段/返罗盘、可选精准策略、存钱罐真实解锁、BP与累充/拼图完整供给、1202有限商店和无锚165905等。现成模拟器x3_voyage_coin_sim.py已有“漏BP会低估52～71%”教训，不能按默认周年参数运行一遍冒充黑五四期全链。**这张表已覆盖四期结构与可比边界，但未证明老虎机与大富翁/挖孔/弹珠全活动严格等值；若这被设为上线放行要求，必须补当前四期合法完整采购路径和同账复算。**

ROI不同模块不追同一倍数。S7的历史17～19面值带、设计表1000钻/USD以及技能书/信物旧面值，均不能混进本成交账。福箱完整模型是当前能给定量经济比较结论的主参照；其它模型用来限定深度/结构和风险，数字缺链就明确缺什么。

'''+decisions(9,[
('X01','主要数值参照','同节日福箱完整三预算账','S5/7；独审已核来源','福箱为主；其它完整链补完再作严格比较','不能因其它玩法有8倍旧表就给槽机加量','先认可可讨论基线，再补跨玩法上线门槛吗？'),
('X02','大富翁P1～P4','同骨架4行现读，尚非完整ROI','S10～13/23','沿现役不改；如要严格等值需全供给模型','忽略BP/循环阶段会漏52～71%券；禁止空跑默认参数','是否把四期完整对照列为定稿前必须？'),
('X03','弹珠旧版覆盖','S15新版2639高级券与2500价','S15 v0.5；S16已旧','只比同账实物；不沿2万券和未知设计锚','老新混用会把币价/外显路线差近10倍','按新版实测结构作参考吗？'),
('X04','版本落地边界','本稿不写配置，旧316行CSV不能直接执行','S1/19/20','整版审后重新生成单一清单','阶段、H、回收、券必须同批替换，不能两版叠加','批准后由哪个单写者落地？'),
])) )
reviewpath=E/'独立复查.json';review=None
if reviewpath.exists():review=json.loads(reviewpath.read_text(encoding='utf-8'))
if review:
 reviewmd='## 独立复查意见\n\n'+str(review.get('conclusion',review.get('summary','见独立复查JSON')))+'\n\n'+review.get('summary','')+'\n\n'
 reviewmd+=table(['级别','意见','处理/边界'],[[x.get('level','复核'),x.get('rule',x.get('topic','')),x.get('detail','')] for x in review.get('checks',[])])
 reviewmd+='\n\n### 复查员提示的业务判断\n\n'+'\n'.join('- '+x for x in review.get('human_review',[]))
 reviewmd+='\n\n### 本轮已修正\n\n'+'\n'.join('- '+x for x in review.get('fixed_findings',[]))
 reviewmd+='\n\n未决：'+str(review.get('unresolved','全部业务值未批准；支付与运行未验。'))
 addpath=E/'独立复查_追加.json'
 if addpath.exists():
  add=json.loads(addpath.read_text(encoding='utf-8'))
  reviewmd+='\n\n### 最终追加复查\n\n'+add['conclusion']+' '+add['summary']+'\n\n'
  reviewmd+=table(['检查','结果','意见'],[[x['rule'],'通过' if x['passed'] else '未通过',x['detail']] for x in add['checks']])
  reviewmd+='\n\n'+'\n'.join('- '+x for x in add['human_review'])
else:reviewmd='## 独立复查意见\n\n待本轮独立task-checker复查；旧v1复查不能替代本全面讨论稿。'
sourcesmd=table(['编号','来源','精确路径','SHA256'],[[k,t,p,hashlib.sha256(Path(p).read_bytes()).hexdigest()] for k,(t,p) in S.items()])
ch.append(('来源与复查',reviewmd+'''\n\n## 复算与缺口\n\n运行tools/calculate_discussion.py→tools/render_discussion.py，仅写本KB。扩展模型内嵌已冻结v1，保留216精确EV/每日14状态/私密DP/50k齐套模拟；新增10万样本固定预算H、两期真实均值、晚入场1～7日DP、实物单位与敞口。所有来源SHA列在模型及下表。\n\n未决证据：当前四期大富翁完整同账、海妖全链/弹珠当期完整材料账、按R级库存与消耗缺口、真实段3参与率/跨模块替代率、支付/退款/关期运行。缺口不妨碍讨论方案，但不构成上线放行。\n\n'''+sourcesmd))
priority=['T01','K04','T08','E01','E02','E04','T03','T05','T04','K02','K03','R02','C02','C04','C06','C07','C08','D05','D06','B03','X02','X04']
lookup={x['id']:x for x in registry};pending=[]
for i,ident in enumerate(priority,1):
 x=lookup[ident];pending.append([i,ident+' '+x['topic'],x['current'],x['question'],x['impact']])
for x in registry:
 if x['id'] not in priority:pending.append([len(pending)+1,x['id']+' '+x['topic'],x['current'],x['question'],x['impact']])
ch.append(('待拍板清单','**按收入/品质承诺与总投放影响排序；整版讨论，不要求逐条立即批准。所有可选区间是敏感性候选，并非已验证最终值。**\n\n'+table(['优先级','决策点','当前基线','待拍板','主要影响'],pending)))
display_ids={x['id']:'议题'+str(i+1).zfill(2) for i,x in enumerate(registry)}
def readable(s):
 s=re.sub(r'\b(?:'+ '|'.join(display_ids)+r')\b',lambda m:display_ids[m.group()],s)
 return materialize(s)
ch=[(readable(title),readable(body)) for title,body in ch]
ch[0]=(ch[0][0],GLOSSARY+'\n\n'+ch[0][1])
md='# 星璃老虎机整体数值｜全面讨论稿（物品具名版）\n\n'+'\n\n'.join('## '+title+'\n\n'+body for title,body in ch)+'\n'
MD.write_text(md,encoding='utf-8')
(E/'决策点登记.json').write_text(json.dumps(registry,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(E/'来源索引.json').write_text(json.dumps({k:{'title':t,'path':p,'sha256':hashlib.sha256(Path(p).read_bytes()).hexdigest()} for k,(t,p) in S.items()},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
# SVG charts use data values directly, with accessible labels and no external assets.
def bars(title,labels,values,suffix=''):
 maxv=max(values) or 1;lines=[]
 for i,(label,val) in enumerate(zip(labels,values)):
  y=55+i*64;w=val/maxv*390
  for j,line in enumerate(label.split('\n')):lines.append(f'<text x="5" y="{y+16+j*23}">{html.escape(line)}</text>')
  lines.append(f'<rect x="390" y="{y}" width="{w:.2f}" height="28" rx="3" fill="var(--gold)"/><text x="{400+w:.2f}" y="{y+20}">{val:.2f}{suffix}</text>')
 return f'<figure><figcaption>{title}</figcaption><svg role="img" aria-label="{html.escape(title)}" viewBox="0 0 1020 {70+64*len(values)}">'+''.join(lines)+'</svg></figure>'
chartmap={
0:bars('实际奖励与累计消耗｜横条数字均为星璃老虎机币（3791001）枚数',['星夜女巫·星璃×1\n道具5304403','星夜私语·星璃×1\n道具5304405','魔法女神赫卡忒·高级皮肤×1\n5304411等4件，完整清单见上方'],[2000,3000,4000],'枚'),
2:bars('消耗星璃老虎机币（3791001）×1000：星璃大奖核的标准差｜大奖核累计2100枚可换高级皮肤（5304411）×1',['单次1倍','单次5倍','单次10倍'],[math.sqrt(1000*m*D['moments']['CORE']['variance']) for m in [1,5,10]],'枚大奖核'),
4:bars('历史所有节日礼包的人均花费机械折七天｜不是老虎机预测',['马戏大R','周年大R','马戏超R','周年超R'],[next(x['seven_day_linear_reference'] for x in D['history_ARPC'] if x['festival']==fest and x['role']==role) for fest,role in [('circus','大R'),('anniv','大R'),('circus','超R'),('anniv','超R')]],'美元'),
5:bars('养成材料自选宝箱（4302）全选1小时通用加速（11004）×4：累计加速小时压力情景',['49.99美元预算','199.96美元预算','星夜私语·星璃（5304405）×1预算','赫卡忒高级皮肤（5304411）等4件预算'],[x['all_box_to_speed_hours_mean'] for x in D['exposure'][2:6]],'小时'),
7:bars('剩余刷新天数与最大星璃老虎机币（3791001）供给',['剩1天','剩2天','剩3天','剩7天'],[D['late_entry'][i]['capacity_S'] for i in [0,1,2,6]],'枚')}

data=json.dumps(D,ensure_ascii=False).replace('</','<\\/')
sim='''<section class="sim" aria-label="预算与倍率情景"><h3>讨论用情景计算器</h3><p>选择的是指定预算，不是R级预测。人口框只做同一预算人数压力测试。</p><div class="controls"><label>预算<select id="budget"></select></label><label>倍率<select id="mult"><option>1</option><option>5</option><option>10</option></select></label><label>同预算人数<input id="people" type="number" min="1" max="1000000" value="1"></label></div><div id="simout" class="metrics" aria-live="polite"></div><p id="simnote"></p></section>'''
panels=[];tabs=[]
for i,(title,body) in enumerate(ch):
 tabs.append(f'<button role="tab" id="tab-{i}" aria-controls="panel-{i}" aria-selected="{str(i==0).lower()}" tabindex="{0 if i==0 else -1}" data-tab="{i}">{html.escape(title)}</button>')
 content=markdown.markdown(body,extensions=['tables','fenced_code']);content=re.sub(r'(<table>.*?</table>)',r'<div class="table-wrap">\1</div>',content,flags=re.S)
 panels.append(f'<section class="panel" role="tabpanel" id="panel-{i}" aria-labelledby="tab-{i}"'+('' if i==0 else ' hidden')+f'><h2>{html.escape(title)}</h2>'+('' if i==0 else chartmap.get(i,''))+content+((chartmap.get(0,'')+sim) if i==0 else '')+'</section>')
css='''*{box-sizing:border-box}html{color-scheme:light}body{margin:0;background:#f5f1e8;color:#172b3c;font:16px/1.8 "Microsoft YaHei","PingFang SC",sans-serif}header{padding:50px max(24px,calc((100vw - 1320px)/2));background:#172b3c;color:#fff9ed;border-bottom:6px solid #bd944e}.eyebrow{font:14px Georgia,serif;letter-spacing:3px;color:#e2bf83}h1{font:normal clamp(30px,4vw,54px)/1.3 Georgia,"SimSun",serif;margin:15px 0}header p{max-width:900px;color:#ddd9ce}main{max-width:1392px;margin:auto;padding:0 32px 70px}.tabs{display:flex;gap:5px;overflow-x:auto;padding:16px 0;position:sticky;top:0;background:#f5f1e8;z-index:3;border-bottom:1px solid #c7bfae}.tabs button{white-space:nowrap;padding:11px 17px;min-height:44px;font:14px "Microsoft YaHei",sans-serif;color:#172b3c;background:#ebe4d7;border:1px solid #c9bea8;border-radius:3px;cursor:pointer}.tabs button[aria-selected=true]{background:#172b3c;color:#fff5df;border-color:#172b3c}.panel{padding-top:28px;min-width:0}.panel[hidden]{display:none}h2{font:normal 30px/1.4 Georgia,"SimSun",serif;margin:0 0 22px}h3{font-size:20px}p{max-width:1100px}strong{color:#7d4c13}header strong{color:#edcc92}table{border-collapse:collapse;width:100%;font-size:14px;line-height:1.7}th{text-align:left;background:#263d4b;color:white;font-weight:500;position:relative}th,td{padding:12px 14px;border:1px solid #d8cfbd;vertical-align:top;min-width:105px}td{overflow-wrap:anywhere}td:first-child{color:#744f20;font-weight:600}tr:nth-child(even){background:#ece6da}.table-wrap{overflow-x:auto;margin:22px 0 30px;border-radius:4px;max-width:100%}figure{margin:20px 0 30px;padding:20px;background:#fffaf0;border-left:4px solid #bd944e;--gold:#bd944e}figcaption{font-size:17px;margin-bottom:15px;font-weight:bold}svg{display:block;width:100%;max-width:980px;height:auto}svg text{font:15px "Microsoft YaHei",sans-serif;fill:#172b3c}.sim{background:#e8e0d1;padding:24px;margin:25px 0;border:1px solid #cbbd9f}.controls{display:flex;gap:20px;flex-wrap:wrap}label{display:flex;flex-direction:column;gap:6px;font-size:14px}select,input{padding:11px;border:1px solid #9c8c70;border-radius:2px;font-size:16px;background:#fffaf2;color:#172b3c;min-height:44px}input{max-width:160px}.metrics{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;margin-top:20px}.metric{padding:15px;background:#fffaf2}.metric span{display:block;font-size:14px}.metric b{font:27px Georgia,serif;overflow-wrap:anywhere}.foot{border-top:1px solid #cbbd9f;padding:25px 0;color:#6b655b;font-size:14px}a{color:#855614}button:focus-visible,select:focus-visible,input:focus-visible{outline:3px solid #bd944e;outline-offset:3px}@media(max-width:650px){header{padding:30px 20px}main{padding:0 16px 40px}.sim{padding:16px}.metrics{grid-template-columns:1fr 1fr}.metric b{font-size:22px}.controls{gap:12px}h2{font-size:25px}th,td{min-width:120px;padding:10px}.tabs button{padding:9px 13px}figure{padding:12px}svg{min-width:850px}figure{overflow-x:auto}}@media print{.tabs,.sim{display:none}.panel[hidden]{display:block!important}.panel{break-before:page}header{color:#172b3c;background:white}main{padding:0}table{font-size:10px}figure{break-inside:avoid}}'''
js='''const D=JSON.parse(document.getElementById('numeric-data').textContent);const tabs=[...document.querySelectorAll('[role=tab]')];function show(i,focus=false){if(i<0||i>=tabs.length)i=0;tabs.forEach((t,j)=>{let a=i===j;t.setAttribute('aria-selected',a);t.tabIndex=a?0:-1;document.getElementById('panel-'+j).hidden=!a});if(focus)tabs[i].focus();history.replaceState(null,'','#section-'+i)}tabs.forEach((t,i)=>{t.onclick=()=>show(i);t.onkeydown=e=>{let j=i;if(e.key==='ArrowRight')j=(i+1)%tabs.length;else if(e.key==='ArrowLeft')j=(i-1+tabs.length)%tabs.length;else if(e.key==='Home')j=0;else if(e.key==='End')j=tabs.length-1;else return;e.preventDefault();show(j,true)}});show(Number(location.hash.replace('#section-',''))||0);const budget=document.getElementById('budget'),mult=document.getElementById('mult'),people=document.getElementById('people');D.budget_depth.forEach((s,i)=>budget.add(new Option('$'+s.cash.toFixed(2)+' / 星璃老虎机币（3791001）×'+s.S,i)));function update(){const s=D.budget_depth[+budget.value],m=mult.value;let n=Math.max(1,Math.min(1000000,Math.floor(+people.value||1)));let a=[['指定个人实付','$'+s.cash.toFixed(2)],['累计消耗星璃老虎机币（3791001）',s.S.toLocaleString()],['星璃大奖核枚数均值（拟新增，未占号）',s.H_mean.toFixed(2)],['星璃大奖核枚数：10% / 50% / 90%分位',s.by_multiplier[m].H_p10_p50_p90.join(' / ')],['赫卡忒高级皮肤（5304411）×1等4件齐套概率',(s.by_multiplier[m].full_set_probability*100).toFixed(3)+'%'],['指定人数总实付','$'+(s.cash*n).toLocaleString(undefined,{minimumFractionDigits:2,maximumFractionDigits:2})]];document.getElementById('simout').innerHTML=a.map(([l,v])=>'<div class="metric"><span>'+l+'</span><b>'+v+'</b></div>').join('');document.getElementById('simnote').textContent=(s.private_fixed?'已达星夜私语·星璃（5304405）×1固定档；':'未达星夜私语·星璃（5304405）×1固定档；')+'已领阶段大奖核计入，累计2100枚可换赫卡忒高级皮肤（5304411）×1；不把兑换皮肤再估钻。人数'+n+'仅为手动压力输入，非参与率预测。'}[budget,mult,people].forEach(e=>e.onchange=update);update();'''
css+='\np,li,strong{overflow-wrap:anywhere}svg text{font-size:18px}'
ht='<!doctype html><html lang="zh-CN"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>星璃老虎机 · 全面数值讨论稿</title><style>'+css+'</style></head><body><header><div class="eyebrow">BLACK FRIDAY · ECONOMY DISCUSSION · 2026</div><h1>星璃老虎机<br>把整条数值摊开讨论</h1><p>七天 · 11月27日—12月3日｜'+str(len(registry))+'个决策点，每项列现值、出处、可选区间、影响和待拍板问题。<strong>全部待审，未写配置。</strong></p></header><main><nav class="tabs" role="tablist" aria-label="数值讨论章节">'+''.join(tabs)+'</nav>'+''.join(panels)+'<div class="foot">单文件自包含 · 图表与数据内嵌 · 浏览器可直接打开 · 打印时展开全部章节。讨论稿不代表配置、支付或实机通过。</div></main><script id="numeric-data" type="application/json">'+data+'</script><script>'+js+'</script></body></html>'
HT.write_text(ht,encoding='utf-8')
(E/'交付指纹.json').write_text(json.dumps({str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in [MD,HT,E/'计算扩展.json',E/'决策点登记.json']},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'decisions':len(registry),'chapters':len(ch),'md':str(MD),'html_bytes':HT.stat().st_size,'review_attached':bool(review)},ensure_ascii=False))
