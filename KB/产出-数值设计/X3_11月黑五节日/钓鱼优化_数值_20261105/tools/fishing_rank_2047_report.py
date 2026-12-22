"""Ranking proposal: source facts, explicit score-mode change, bounded paid routes."""
from pathlib import Path
import json,hashlib,base64,markdown
from bs4 import BeautifulSoup
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'收口_20261109/排行榜_P2投放_2047'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def table(h,rs):return '| '+' | '.join(h)+' |\n| '+' | '.join(['---']*len(h))+' |\n'+''.join('| '+' | '.join(map(str,r))+' |\n' for r in rs)+'\n'
def main():
 src=json.loads((OUT/'排行榜来源.json').read_text('utf8'));path=json.loads((OUT/'排行榜路径.json').read_text('utf8'));s=src['source'];ids={(x['table'],x['column']):x['values'] for x in src['candidate_ids']};clone=ids['Item__Item','ID'][0]
 d={'status':'PROPOSAL_PENDING_REVIEW','coin_usd':.048,'diamond_per_usd':500,'source':src,'paths':path,'daily_skin':{'item':15173,'skin':31,'reward_clone_item':clone,'duplicate_diamonds':25000},'overall_skin':{'item':15174,'skin':32},'bottom_effect':{'item':15177,'skin':35},'components_default':False,'daily_proposed_score_mode':'DAILY_POINT_ACCUMULATE','configuration_written':False}
 b='# 排行榜：跨服日榜与总榜（20:47提案）\n\n'
 b+='每天跨服 Top10 发基础船皮，重复返 **25,000钻**；全期跨服 Top20 发高级船皮，Top50 发底部特效，Top20同时拿到两项。**奖励范围按用户已定执行；具体款式、积分档选一般还是最优、组件是否加入，仍是这页要审的选项。**达到积分门槛只取得排名资格，仍须进入对应名次，不保证花到某个金额就拿皮肤。\n\n'
 b+='## 1. 推荐款式与完整奖励表\n\n'
 b+=table(['奖励位','首选现成资源','发奖链','备选与限制'],[['日榜基础皮','灰鲸潜航号（永久）','原Item15173 → UseEffect9 → ShipSkin31；新日榜专用道具'+str(clone),'守护鲸灵（永久）Item15111 → ShipSkin18，可直接复用，但不属于深海鲸歌五件套'],['总榜高级行军皮','至尊赤鲸潜航号（永久）','Item15174 → UseEffect9 → ShipSkin32','现查到适合本主题的高级船体仅此一款，不编第二款；已有灰鲸/赤鲸模型与图标'],['总榜底部特效','海豚逐浪（永久）','Item15177 → UseEffect9 → ShipSkin35；套装EffectNodes=Fx_zhucheng_haitun_waigua','鲸灵航迹为普通航迹Skin3010，类别不同，不能拿它冒充底部组件']])
 b+='“至尊赤鲸”是船只套装的高级船体，**不是英雄至尊皮，也不是集齐全部五部位后的合体外观Skin36**。现役ShipSkinSuit1002包含31/32/33/34/35；不投33/34时，拿齐本页三件也不应宣传能激活五件套Buff。资源存在不代替装扮/行军实机验收。\n\n'
 b+=table(['榜','结算名次','每人完整奖励（本轮推荐）','门槛与重复处理'],[['跨服日榜，每UTC日结一次','1–10','灰鲸潜航号（日榜奖励）×1','当日分≥所选日门槛；已有永久Skin31则改25,000钻'],['跨服日榜','11–200／不达门槛','无本页榜奖','不再沿用旧日榜500–10,000鱼币；皮肤不扩到11–20名'],['跨服总榜，全期结一次','1–20','至尊赤鲸潜航号×1 ＋ 海豚逐浪×1','全期分≥所选总门槛；高级/底效重复先沿原规则，未擅自也改25,000钻'],['跨服总榜','21–50','海豚逐浪×1','本推荐共用总榜门槛；若要给底效更低门槛须另做分档领奖条件'],['跨服总榜','51–200／不达门槛','无本页榜奖','旧54001等组件和旧铭牌/加速不自动继承；组件见第5节']])
 b+='表中“无”是明确移除旧榜奖的提案，避免新外显叠旧大额鱼币。保留200人展示可看竞争，但实际发奖名次由SlotEnd=10/20/50控制。两榜均为同一跨服组内奖励，每个跨服组各算一套投放；不能把跨服分组数默认为1。\n\n'
 b+='## 2. 先修计分单位，再定门槛\n\n'
 b+='冻结代码Catch.cs现状：总榜累加 `floor(整批Point × (10000+ScoreBonusBp)/10000)`；日榜却上报 `todayTargetMaxWeightGram`，是指定鱼的最大重量。**不能用美元÷鱼币单价得到一个数，直接填进现日榜重量门槛。**本提案新增日榜“当日累计钓鱼Point”，沿总榜同一批次取整公式，每日UTC0单独归零；鱼种重量竞赛若保留，只作独立展示。该计分改动需43实现、不是现有配置改个MinScore就会生效。\n\n'
 b+='统一标尺仍是 **1鱼币＝1兑换勋章＝24钻＝$0.048**。1个榜分只对应倍率后的原始普通Point，不含三目标命中/集齐币、BP送币、图鉴币、兑换币、榜奖或重复补偿。新商店若采用1%鱼币候选，**榜分仍不乘1%**；分和实际钱包必须分开记。首次钓到只返鱼饵，不直接给币/分，但返饵继续钓出的鱼计分。\n\n'
 b+='计算顺序为：实付选包 → 实际获得并消耗鱼饵（含免费、BP、首获返饵）→ 按等级概率钓鱼 → 每批Point乘竿倍率并取整 → 累加榜分。末尾“分×$0.048”只是该批普通Point的共同价值标尺，**不是实付金额**。$50÷0.048=1,041.67、$200÷0.048=4,166.67只是价值等价数，不等于两档购买路径实际产出的分。\n\n'
 b+='### 一般／最优门槛对照（含BP）\n\n'
 rows=[]
 for key,title in [('daily','单日$50预算，新号D1'),('overall','全期$200预算，7天')]:
  v=path['routes'][key]
  for k,n in [('general','一般'),('candidate_optimal','候选内最优')]:
   x=v[k];rows.append([title,n,f"${x['cash']:.2f}",f"{x['fish']:.2f}",f"{x['ordinary_score']:.2f} ± {1.96*x['score_se']:.2f}",v['general_threshold' if k=='general' else 'optimal_threshold'],f"${x['score_usd']:.2f}"])
 b+=table(['预算窗口','路径','实际花费','钓鱼条数','平均榜分／均值95%区间半宽','向上取10分','普通Point按$.048折值'],rows)
 b+='推荐先用一般路径档：**日榜1,090分、总榜5,450分**，让普通购买顺序也能争榜；若要以省钱玩家为准，把两个门槛改为 **2,310 / 11,460**。两档是备选，不能同时写进一个RankCondition。较省玩家会以更低花费达到“一般”档，且免费库存可跨日留用，因此这不是$50/$200现金硬门禁。若要严格锁实付，需另议活动现金条件，本提案没有擅加。\n\n'
 b+='预算因礼包不可拆零分别余约$3，表列真实实付，不把未消费余额当成已付。所有手动钓鱼按成功、首奖及时领取、饵全部用尽计算；这是期望，不是每人保底。单日为新号首日，不是把全期BP再买七遍；老玩家攒饵爆发可偏离该基准。\n\n'
 b+='### 这两条路径分别怎么买\n\n'
 for key,title in [('daily','日榜'),('overall','总榜')]:
  for k,n in [('general','一般'),('candidate_optimal','候选内最优')]:
   x=path['routes'][key][k];buy=[]
   for z in x['purchases']:
    name=z['name']
    if z['sku']=='4903085':name={1:'新BP进阶线（拟4903130）',2:'新BP豪华线（拟4903131）',3:'新BP进阶＋豪华（拟4903130/31）'}[x['mask']]
    buy.append(f"{name} ${z['price']:.2f}×{z['mean_count']:g}")
   b+=f"- **{title}·{n}**："+'；'.join(buy)+'。\n'
 b+='\n一般路径：先买新BP进阶，耗尽免费饵后按鱼竿低档递进，再按低现金价补给；全期预算逐日1/7释放，所以一般总榜没有攒够最高竿前会先买补给。最优候选：可首日投入预算，前置购买选定鱼竿（含全购备选），按鱼饵/美元选补给。上文BP使用新提案两条付费线，**离线模型只用旧4903085索引作虚拟购买槽，并非建议改旧包价格或把两线合成一包**。豪华免费奖励加倍按购买在领奖前处理，不追补已领免费奖。\n\n'
 rows=[]
 for key,title in [('daily','单日$50'),('overall','全期$200')]:
  for mask,x in path['routes'][key]['by_bp_mask'].items():rows.append([title,['不买BP','进阶$9.99','豪华$19.99','双BP$29.98'][int(mask)],f"${x['cash']:.2f}",f"{x['ordinary_score']:.2f}"])
 b+=table(['窗口','BP选择后该子集较优方案','实际花费','平均榜分'],rows)
 b+='每个预算筛80条固定策略（含$49.99全购竿）、每条64样本，再对四种BP子集最佳路线各用独立种子的1,024样本复核；一般路线也是1,024样本。最优仅指已比较的80候选，不宣称穷举所有动态购买、助力道具定向或囤饵策略。鱼概率/Point/等级/首奖来自80583a2基础表；新BP按51/89/326饵、200XP/鱼、满级36,000XP；最高自动逐条、低竿×5/×10、普通倍率1.2/1.6/2。未叠新存罐、拼图、每日赠饵，未复用过期50批路径。新增这些模块后要重新标门槛，不能把这页说成整活动最终最优。\n\n'
 b+='免费首日平均约'+f"{path['routes']['daily']['free']['ordinary_score']:.2f}"+'分，7日约'+f"{path['routes']['overall']['free']['ordinary_score']:.2f}"+'分（新BP免费线）；两条样本均离上榜档有明显距离。这只说明本基准免费路径不易触门槛，不能证明所有囤货账号都进不了。\n\n'
 b+='## 3. 重复基础皮：25,000钻只作用于日榜专用奖品\n\n'
 b+='已存在 `StorageMeta.Item: UseEffect9 → ShipMeta.UnlockShipSkin`，拥有永久皮时会进 `AddUnlockCompensate`。但源ConstConfig的 `ShipSkinReimburseMax=1000`，即永久重复目前只给1,000钻，日补偿100；不是25,000。通用Skin.Reimburse是另一套岛屿/航迹机制，不能拿来直接改船皮的补偿。\n\n'
 b+=f'建议复制Item15173为日榜专用Item{clone}，仍解锁Skin31。为UseEffect9补一个可选永久重复钻石参数，形态 `31|-1|25000`，传到UnlockShipSkin及其补偿方法；未填第三参数仍走原全局1,000钻。只让新榜奖道具携带25,000参数，既不全局调ShipSkinReimburseMax，也不在代码按Skin31写硬编码。该第三参数**当前代码没有读取，需程序实现**。\n\n'
 b+='获得后自动使用、领取邮件、一次收多封、已有暂时皮升级永久、同封发多件，都要走同一个服务端拥有判断；同一封奖励应幂等，不能同时给新皮和25,000钻，不能客户端判断是否已有。首次获得永久皮不返钻；其后的每份返25,000钻=$50。每跨服组7天最多70份日榜皮：若同10个新玩家连续拿，第一天10份新皮＋后60份共150万钻（$3,000）；若70份发出时全已拥有，最高175万钻（$3,500）。这是用户已定重复政策的投放敞口，不是把皮肤估价当现金回款。\n\n'
 b+='## 4. P2参照源：实际投放与本次改动分开\n\n'
 b+=table(['核到的P2项','源配置事实','钓鱼X3本次采用'],[['总榜21222253→奖励组357','Top20钓鱼染色主城皮11112843；高级永久行军特效111110339覆盖到Top50；还含橙碎/自选材料/加速','沿Top20高级、Top50特效的分层；改投X3鲸鱼船体/底部特效，不按同名跨项目套价'],['七日榜21222254–260→奖励组358','指定鱼最大重量；日榜Top1鱼币10000，Top2 5000，Top3 3000，4–20 1500；另材料/加速/卡包；**未发基础皮**','按本次用户新要求改为每日Top10基础皮，并去掉旧日榜鱼币'],['P2基础皮11112842','class=city_skin，永久解锁13121098；属于主城皮，不是X3行军皮','只借基础/高级层次，不冒称P2日榜原样投此皮'],['组件核对','上述实际榜奖未见主城套装组件；日榜自选箱111110360内是骰子/酒杯/通用BP经验/罗盘/弹珠入场物','不把材料自选箱当“至尊组件”；若用户指另一期组件榜，需另给该期源表后再引用']])
 b+='P2快照为2026-10-29本案已读取官方表（2118/1111及2122钓鱼子集），不是2026-11-09实时部署确认。X3结构取df11冻结 `'+src['branches']['dev_festival_11']+'`；鱼基础取80583a2，两个来源用途分开。完整原行和文件SHA在同目录“排行榜来源.json”，本页不把来源差异抹平。\n\n'
 b+='## 5. 组件：一页二选一，默认推荐本期不加\n\n'
 b+='X3有两类不能混用的“组件”：鲸鱼船套装部位15175刺豚护卫、15176蝠鲼风筝；以及英雄至尊三组件，例如凌霜5304311高级皮肤、5304312主题头像框、82012头衔。它们不是通用材料，不能用单一$/个套价。\n\n'
 b+=table(['参照','核实渠道／数量','能说明的价格，不能说明的价格'],[['凌霜高级皮5304311','周年榜2010的Top1–20每人×1；对应Reward62211–62216','证明Top20稀缺投放，不能得出单件直售价'],['凌霜头像框5304312','兑换134602：1227币×1000换1，限1','1227共同美元锚未核定，不能把1000当$1000或鱼币'],['凌霜头衔82012','周年榜2010第1名Reward62211×1','独占榜首价值不能按“整套÷3”平均拆'],['既往数值研究（非本次数据回归）','至尊币商店v0.3引用周年第20名约$1385、21–50均$805，差约$580','整套竞争机会成本约$500–600，只是历史研究代理；600至尊币是草案，不是已执行单组件价'],['本次鲸鱼部位','15175/15176目前df11 Reward中未查到投放；资源与Item存在','官方道具估值表无15173–77单价；价值填未定，不填0，也不从$50皮肤补偿反推组件']])
 b+=table(['方案','怎么投','好处','代价与限制'],[['A 不投（推荐）','本期只发基础/高级/底效；15175/15176不加榜奖，不借用凌霜等旧英雄至尊件','不需编组件价格；保留后续完整套装付费空间','Top20拿三件仍缺两件，不能宣传五件套已完成'],['B 少量投（待用户定）','仅总榜Top1额外15175×1＋15176×1；每组每期2件；其他榜次不发','榜首可配每日基础＋总榜高级/底效凑齐五件套，大奖反馈完整','会形成榜首唯一套装Buff；两个部位估值未定，绝对ROI不能放行；不能扩成Top20人人两件']])
 b+='若选B，Slot1需从1–20拆为1及2–20：额外一个Slot（要再次查重），使用候选备用Reward82062803（未占号）；套装合体由现有集齐解锁链负责，不直接发Skin36。本页默认A，未把任何组件计入已定奖励。\n\n'
 b+='## 6. 配置与程序接手清单（仅方案，未写TSV）\n\n'
 b+=table(['环节','当前→建议','查重／实现边界'],[['RankCfg','原2086及2087–2093保留历史；新9230总榜、9231–9237七日日榜，Type12，MaxRankSize200','RankCondition与玩法表MinScore同步填所选总/日门槛；日榜MailMaxRankNum10、总榜50；不要拿MaxRankSize当门槛'],['ActvFishingGameRank','新增同ID9230–9237：总榜OVERALL_POINT；日榜新DAILY_POINT_ACCUMULATE，DayIndex0–6、DurationDay1、ACCUMULATE','需要配置枚举/导表校验/两端协议UI/服务器共同支持新Scope；不能只改文字或ScoreMode'],['RankRewardSlotCfg','新'+str(ids['Rank__RankRewardSlotCfg','ID'][0])+'–'+str(ids['Rank__RankRewardSlotCfg','ID'][-1])+'共9槽：总榜1–20、21–50；七日各1–10','总榜2槽＋日榜7槽，明确SlotEnd；B方案另增1槽须重查'],['Reward组','82062800日榜clone×1；82062801高级×1＋底效×1；82062802底效×1；82062803仅B方案备用','Reward行候选'+str(ids['Reward__Reward','ID'][0])+'–'+str(ids['Reward__Reward','ID'][-1])+'；每条同组ItemType1，数量全部1'],['日榜专用Item',str(clone)+'：克隆15173，仅UseParameter增加25,000补偿参数；需相应Name/Desc Text','Item候选已查重；原15173/15174/15177和全局常量保持'],['AO/时间窗/分组','宿主10072106现RankID2086→新9230；保持CrossServerRank=1，日榜ID引用改新组','TC绝对时间、iGame across=1且同跨服实例才是一池；范围按运营跨服组，不是全项目默认混一起'],['计分/结算','新增玩家当日累计Point及日Key；完整catch事务记普通分，UTC0先冻结/结算昨日再清零，保留昨日发奖幂等键','不要清全期分；离线跨日/压线请求/重连/合服和重复邮件需要实机验；不得让25,000钻补偿或鱼币回收增加分'],['Text/美术','日榜“最大重量”改“当日钓鱼积分”；加入资格门槛和重复25,000钻说明；奖励页显Top10/Top20/Top50','复用三款图标/船体/底效，不新增整款美术；可补钓鱼榜主题横幅包装（非数值阻塞）']])
 b+='新ID已在 **dev / dev_festival / dev_festival_11 / qa** 四个固定远端提交查重，24项表键域检查均无碰撞；dev缺整个钓鱼Rank表的情况记为table_absent，不伪称表已存在。候选不是占号，43落表前再查。不同表内的9230可与BP配置9230同号，因为是不同键域；禁止把它们当同一引用。所有查询都是只读，无配置提交、导表、推送或实机生效。\n\n'
 b+='''### 验收时应看到的具体结果\n\n- 满足分数且日榜第10拿皮，第11不拿；总榜第20两件、第21只有底效、第50有底效、第51无。
- 首次日榜奖解锁Skin31；已有永久皮后每份只加25,000钻；已有临时皮应转永久；原渠道重复仍1,000钻。
- 同一鱼批，日累计与总累计增加同一个整数Point值；三目标、赠币、重复补偿均不改变两榜分。
- 跨UTC0昨日分结算一次、新日分从零；总分连续累加；连续两日同账号Top10能正确触发第二次补偿。

## 来源与复跑

同目录“排行榜来源.json”保留P2原行、X3冻结引用链、代码片段、四分支查重；“排行榜路径.json”保留80策略筛选、1,024样本结果及输入哈希。复跑顺序：`fishing_rank_2047_sources.py` → `fishing_rank_2047_paths.py` → `fishing_rank_2047_report.py` → `verify_fishing_rank_2047.py`。本提案只定榜奖框架和给门槛候选，不声称已经落入游戏。
'''
 component=ROOT/'收口_20261109/组件定价_2048/组件定价模型.json'
 if component.exists():
  from fishing_component_2048_report import render_section
  cp=json.loads(component.read_text('utf8'));start=b.index('## 5. 组件');end=b.index('## 6. 配置',start)
  b=b[:start]+render_section(cp)+b[end:]
  b=b.replace('82062803仅B方案备用','82062803仅方案2组件榜奖备用').replace('B方案另增1槽须重查','方案2另增1槽须重查')
  d['component_proposal']=cp;d['component_recommendation']='RANK_TOP1_ONLY_PENDING';d['components_scope']='20:48建议仅榜Top1两件，待用户确认，未加入已定榜奖'
 (OUT/'排行榜方案.md').write_text(b,encoding='utf8');(OUT/'排行榜模型.json').write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf8')
 integrate(d,b)
def integrate(d=None,b=None):
 if d is None:d=json.loads((OUT/'排行榜模型.json').read_text('utf8'))
 if b is None:b=(OUT/'排行榜方案.md').read_text('utf8')
 p=ROOT/'正式值_给98_20261109.html';soup=BeautifulSoup(p.read_text('utf8'),'html.parser');before={x['id']:hashlib.sha256(str(x).encode()).hexdigest() for x in soup.select('[role=tabpanel]') if x['id']!='panel-rank'}
 old=soup.select_one('#panel-rank')
 if old:old.decompose();soup.select_one('#tab-rank').decompose()
 body=BeautifulSoup(markdown.markdown(b,extensions=['tables']),'html.parser');body.h1.name='h2'
 for t in body.find_all('table'):t.wrap(body.new_tag('div',attrs={'class':'table-wrap'}))
 if 'component_proposal' in d:
  from fishing_component_2048_report import fold_evidence,CHOICE_CSS
  fold_evidence(body);soup.style.string=soup.style.string.split('/*COMPONENT_CHOICES*/')[0]+CHOICE_CSS
 body_html=str(body);article=soup.new_tag('article',id='panel-rank',attrs={'role':'tabpanel','aria-labelledby':'tab-rank','hidden':''});article.append(BeautifulSoup(body_html,'html.parser'));soup.select_one('#panel-auto').insert_after(article)
 btn=soup.new_tag('button',id='tab-rank',attrs={'role':'tab','aria-controls':'panel-rank'});btn.string='排行榜（提案）';soup.select_one('#tab-auto').insert_after(btn)
 data=soup.select_one('#fishing-emission-budget-combined');combined=json.loads(data.string);combined['rank_proposal']=d;data.string=json.dumps(combined,ensure_ascii=False).replace('</',r'<\/')
 soup.title.string='钓鱼数值｜基础收益、自动与排行榜方案';soup.select_one('header h1').string='钓鱼数值｜基础收益、自动与排行榜方案'
 p.write_text(str(soup),encoding='utf8');css=soup.style.string
 solo='<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>钓鱼排行榜｜跨服日榜与总榜</title><style>'+css+'main{max-width:1440px;margin:auto;padding:24px}article{overflow:visible}h2{font-size:30px;line-height:1.4}table{min-width:720px}</style><main><article>'+body_html+'</article></main><script id="fishing-rank-model" type="application/json">'+json.dumps(d,ensure_ascii=False).replace('</',r'<\/')+'</script></html>'
 sp=OUT/'排行榜_单文件.html';sp.write_text(solo,encoding='utf8')
 md=ROOT/'正式值_给98_20261109.md';txt=md.read_text('utf8');marker='\n<!-- RANK_2047_START -->\n'
 if marker in txt:txt=txt.split(marker)[0]
 md.write_text(txt+marker+b,encoding='utf8')
 meta={'html_sha256':sha(p),'standalone_sha256':sha(sp),'model_sha256':sha(OUT/'排行榜模型.json'),'md_sha256':sha(OUT/'排行榜方案.md'),'unchanged_previous_panels':before,'panels':len(soup.select('[role=tabpanel]'))};(OUT/'生成记录.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding='utf8');print(json.dumps({k:v for k,v in meta.items() if k!='unchanged_previous_panels'}))
if __name__=='__main__':main()
