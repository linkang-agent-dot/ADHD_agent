"""09:51 decision overlay. Read-only source audit; proposals never write game configuration."""
from pathlib import Path
import json,subprocess,hashlib,copy
import numpy as np
import markdown
from bs4 import BeautifulSoup
from fishing_daily_clone_20261110 import tab
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'收口_20261110/品质三目标与逐条_0951'
SRC='80583a252f8054c89636c6c529ddefee6afad839';REPO=r'C:\x3-project'
def table(h,rs):return '| '+' | '.join(h)+' |\n| '+' | '.join(['---']*len(h))+' |\n'+'\n'.join('| '+' | '.join(map(str,r))+' |' for r in rs)+'\n\n'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def mapping(d):
    refs={b:subprocess.check_output(['git','-C',REPO,'rev-parse','origin/'+b]).decode().strip() for b in ['dev','dev_festival','dev_festival_11','qa']}
    names=['ActvFishingGameOrderRule__ActvFishingGameOrderRule','Reward__Reward'];cache={};audit=[]
    for b,rev in refs.items():
        found=subprocess.check_output(['git','-C',REPO,'ls-tree','-r','--name-only',rev,'gdconfig/tsv']).decode('utf8').splitlines()
        for t in names:cache[b,t]=tab(rev,t)[0] if 'gdconfig/tsv/'+t+'.tsv' in found else []
    def ids(t,col,start,n):
        used={x.get(col) for b in refs for x in cache[b,t]};v=start
        while any(str(k) in used for k in range(v,v+n)):v+=1
        for b,rev in refs.items():audit.append({'branch':b,'commit':rev,'table':t,'column':col,'values':list(range(v,v+n)),'collision':any(str(k) in {x.get(col) for x in cache[b,t]} for k in range(v,v+n)),'table_present':bool(cache[b,t])})
        return list(range(v,v+n))
    nr=ids(names[0],'ID',26,7);rg=ids(names[1],'RewardID',82062900,1)[0];rr=ids(names[1],'ID',41010100,24)
    hitrows=[(19,1,1,11),(22,1,2,11),(nr[0],1,3,12),(20,2,1,22),(nr[1],2,2,22),(nr[2],2,3,23),(21,3,1,45),(nr[3],3,2,45),(nr[4],3,3,45)]
    complete=[(23,1,3,34),(nr[5],2,3,68),(nr[6],3,3,135)]
    packs,_=tab(SRC,'Pack__Pack');pmap={x['ID']:x for x in packs};rewards,_=tab(SRC,'Reward__Reward')
    grants=[];j=0
    for x in d['grant_units']:
        if x['index'] in [4,5] or not x['coin']:continue
        sku=x['sku'];p=pmap.get(sku,{})
        group=82062720 if sku=='4903130' else 82062740 if sku=='4903131' else rg if sku=='4903089' else int(p['Content'])
        grants.append(dict(x,reward_group=group,reward_row=rr[j],old_coin=sum(int(y.get('MinNum','0')) for y in rewards if y.get('RewardID')==str(group) and y.get('ItemID')=='9201077'),special='全购：源Content为空，必须新增独立Reward组并让全购只发一次，不复发子竿礼包币' if sku=='4903089' else '新增BP进阶Lv1奖励行' if sku=='4903130' else '核对旧SKU别名和唯一购买权益，禁止重复购买同权益'))
        j+=1
    grants.append({'sku':'免费BP Lv1','reward_group':82062700,'reward_row':rr[j],'coin':d['free_bp_level1_coin'],'old_coin':0,'special':'923001.FreeReward；豪华购买前置时翻倍，禁止已领追溯'} )
    result={'status':'PROPOSED_NOT_RESERVED','source':SRC,'branches':refs,'id_audit':audit,'hit_rows':hitrows,'completion_rows':complete,'grant_rows':grants,'all_buy_new_reward_group':rg,'configuration_written':False}
    (OUT/'e8配置映射.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8');return result
def report(c,d,m):
    s='# 钓鱼数值｜11-10 09:51 更新，给 e8 的行级参考\n\n'
    s+='**本页替代旧“按等级大奖”、旧批量扣损、1%共享转换及39档累计实付提案。用户已选代表路径 A；$4.99／$24.98 两条偏差接受。下面具体品质权重和换算系数是本轮建议值，尚未落配置。**鱼币唯一价值：1 鱼币＝1 勋章＝24 钻＝$0.048。商店仍照抄福箱15档，老虎机额外6档未选；没有新增累计付费玩法。\n\n'
    s+='## 1. 三目标：先看实际拿到多少\n\n每轮显示3种不重复的目标鱼，钓到就自动打勾，并给一次基础奖励。同一种鱼在同一轮只打一次勾；3种集齐，给大奖并立即开始下一轮。无论是否命中目标，鱼本身照常给普通鱼币；首次收集另给鱼饵、不吃加成。×5／×10 内每条鱼都走完整流程，因此一批后面的鱼可以推进新一轮。\n\n'
    s+=table(['本轮品质','第1／2／3种基础奖励点','集齐奖励点','基础合计／大奖实际鱼币进度','整轮价值USD','基础占比'],[['稀有','11／11／12',34,'0.34／0.34','$0.03264','50%'],['史诗','22／22／23',68,'0.67／0.68','$0.06480','49.63%'],['传说','45／45／45',135,'1.35／1.35','$0.12960','50%']])
    s+='**奖励点不是背包里的整数鱼币。建议目标奖励按100bp＝1%转成鱼币进度，普通Point按5000bp＝50%转币；两种余数各自跨鱼保存。**例如稀有轮集齐记0.34鱼币进度，累计满1才到账1个鱼币；不能在配置里直接写“34鱼币”，也不能每条取整后清零。三目标不吃鱼竿加成；普通Point吃ScoreBonusBp，首次返饵仍不吃加成。\n\n'
    s+='这版的代价必须一眼可见：单次命中常只增加进度，集齐大奖仅$0.01632／$0.03264／$0.06480，未必产生用户期待的大反馈。以Lv8免费竿普通鱼1.5625币/条计，三个大奖分别只相当于普通钓鱼0.22／0.44／0.86条。目标内部虽约五五分，目标奖励合计占玩法币的比重从Lv1约8.55%降至Lv8约0.95%；不能声称这组数已解决反馈强度。**目标金额及两个转换字段暂勿按最终值落表，先给leader核取舍。**已定的批内逐条、手动10/自动1不受此项影响。\n\n'
    s+='例：一轮稀有目标为罗非鱼（217700021）、白鲳鱼（217700022）、沙丁鱼（217700023）。免费竿依次首次钓到这三种鱼，每条普通Point＝2→1鱼币；三次打勾另记0.11、0.11、0.12币进度，最后再记集齐0.34。目标余额从0变为0.68，还没有新增整数币；三条普通鱼已给3币，首次图鉴另外返3×3＝9饵。这里的“集齐”不应在界面冒称立即到账34币。鱼名取evidence/model.json，示例不代表每轮强制这三种。\n\n'
    s+='## 2. 目标抽取权重：按轮品质，降低高品质目标\n\n轮品质权重保持100／50／10（稀有62.5%、史诗31.25%、传说6.25%）。下表是每个槽先抽鱼品质的相对权重；仅在已解锁且还有未选鱼的品质中归一化，再等概率抽该品质的未选鱼，确保3种不重复。鱼本身的出鱼概率不改。\n\n'
    s+=table(['OrderRule行ID','本轮品质','稀有鱼','史诗鱼','传说鱼','绝世鱼','旧权重'],[[4,'稀有',70,28,2,0,'50／30／20／0'],[5,'史诗',55,40,4,1,'30／30／30／10'],[6,'传说',35,55,8,2,'10／30／40／20']])
    q=c['levels'][-1]['target_fish_quality_per_slot'];s+=f'Lv8混合所有轮后，目标槽中传说鱼约{q[2]:.2%}、绝世鱼约{q[3]:.2%}；低等级没解锁的品质权重不参与抽取。轮品质与鱼品质是两个字段，奖励必须读取前者。\n\n'
    s+='## 3. 逐级体验曲线：没有用等级查大奖\n\n计算方式：精确枚举3种不重复目标的品质组合，按每种鱼实际概率计算首个／第二个命中及集齐等待；长期币/饵＝每轮奖励期望÷每轮耗饵期望，再加普通币。以下是固定等级稳态，不是假装实际成长过程中每轮都停在同一级。\n\n'
    s+=table(['等级','首种／第二种／集齐平均条数','普通币/饵','目标币/饵','总币/饵','USD/饵','毛成本返还'],[[x['level'],f"{x['mean_first_hit']:.2f}／{x['mean_second_hit']:.2f}／{x['mean_round_bait']:.2f}",f"{x['point_ev']*.5:.5f}",f"{x['target_points_per_bait']*.01:.5f}",f"{x['base_rod_coin_per_bait']:.5f}",f"${x['base_rod_usd_per_bait']:.5f}",f"{x['base_rod_gross_return']:.2%}"] for x in c['levels']])
    s+='Lv1→2普通Point均值都为2.2，但鱼种增加，目标等待从9.88条增至21.98条，固定品质奖必然被摊薄。仅调低高品质目标权重不能完全消除这段落差。本稿把目标转换固定在1%，以500bp为步长寻找普通转换，选择能使最差相邻跌幅不超过5%的最小值5000bp，实得−4.71%；“5%”是本轮审稿标准，不是用户另拍的硬指标。全曲线后续回升，未使用基础表6-D的按等级大奖表。\n\n'
    s+='返还率分母统一用补给毛成本$4.99/25＝$0.1996/饵；没有扣免费饵。福箱主池312.38%含其主池奖励，不能拿这张仅鱼币的28%～38%说钓鱼整体更差或整体ROI已对齐；本稿对齐的是同预算整期兑换勋章数量。\n\n'
    s+='## 4. 单条／×5／×10／自动：同鱼序列，收益相同\n\n'
    x=c['levels'][-1];base=x['target_base_points_per_bait']*.01;comp=x['target_completion_points_per_bait']*.01
    s+=table(['模式／鱼竿','普通币/饵','基础币/饵','集齐币/饵','总币/饵','USD/饵','毛成本返还'],[[label,f'{x["point_ev"]*.5*mult:.5f}',f'{base:.5f}',f'{comp:.5f}',f'{x["point_ev"]*.5*mult+base+comp:.5f}',f'${(x["point_ev"]*.5*mult+base+comp)*.048:.5f}',f'{(x["point_ev"]*.5*mult+base+comp)*.048/.1996:.2%}'] for label,mult in [('免费竿·单条',1),('最低竿·单条或×5',1.2),('中档竿·单条或×10',1.6),('最高竿·手动1～10',2),('最高竿·自动逐条',2)]])
    s+='这组差别来自竿倍率，不是批量收益差。对同一根竿、同样鱼序列和辅助使用位置，单条、5条分组、10条分组的总币、余数、目标轮数和首次返饵必须完全一致。一次集齐后余下鱼立刻进入新轮；跨升级门槛时下一条使用新等级鱼池。辅助每个只保一条，不得整批放大；路径模拟先逐条使用辅助，再批量钓。自动请求硬限制1条，最高竿手动上限10条，原×20／×50只作历史对照。\n\n'
    s+='## 5. 代表路径 A：重新校准，接受的例外明列\n\n7天、Farm21760001、成功钓获，免费/BP/首收奖励及时领取、饵用完；未加入未定的新罐、拼图、每日额外5饵。礼包新增币直接按下节同一固定表发，不读取玩家R级或路线。BP为新双轨：免费51饵、进阶89饵、豪华326饵；每鱼200经验、20级累计36000，购买豪华在免费线领奖前才能翻倍。一般路线先买进阶BP；有限最优比较不买BP／进阶／豪华／双轨，随后才选路线。\n\n'
    labels={'free':'免费','small':'小额：低竿＋4.99补给','small_bp':'小额：低竿＋进阶BP','general':'一般：进阶BP＋逐档竿＋补给','optimal':'有限策略最高币候选','accepted_single_499':'已接受例外：只买低竿','accepted_double_2498':'已接受例外：低竿＋中竿'}
    s+=table(['路径','实际花费','鱼条数','集齐轮数','玩法币＋礼包币＋免费BP币','总鱼币','福箱同预算勋章','差异','鱼币/美元'],[[labels[k],f"${v['cash']:.2f}",f"{v['fish']:.2f}",f"{v['rounds']:.2f}",f"{v['game_coin']:.2f}＋{v['gift_coin']:.0f}＋{v['free_bp_coin']:.0f}",f"{v['coin']:.2f}",f"{v['reference_medals']:.2f}",f"{v['relative_error']:+.2%}",'免费' if not v['cash'] else f"{v['coin']/v['cash']:.3f}"] for k,v in d['cases'].items()])
    opt=d['cases']['optimal'];s+=f"有限最高币候选的BP模式是{['不买','仅进阶$9.99','仅豪华$19.99','双轨$29.98'][opt['bp_mask']]}，策略参数{opt['policy']}。候选来自80种有限合法购买策略，每种128人筛选；礼包币先冻结、按最终四舍五入值重新选最高币者，再用独立种子2048人验证，不称全局最优。\n\n"
    s+='上表“差异”是**同预算上限的总币差**。两边购买组合不可拆零，实际花费略有不同；下面另列实际每美元产币，不把上限相同当成实付完全相同。福箱来源为114838冻结配置的10日合法礼包/BP/阶段链，钓鱼为7日，不称实服购买分布。\n\n'
    s+=table(['路径','钓鱼实际USD','福箱实际USD','钓鱼币/USD','福箱勋章/USD','实际每美元差异'],[[labels[k],f"${v['cash']:.2f}",f"${v['reference_cash']:.2f}",f"{v['coin']/v['cash']:.3f}",f"{v['reference_medals']/v['reference_cash']:.3f}",f"{(v['coin']/v['cash'])/(v['reference_medals']/v['reference_cash'])-1:+.2%}"] for k,v in d['cases'].items() if v['cash']>0])
    s+='路线的实际购买数（7日合计；BP另列，不把虚拟4903085当真SKU）：\n\n'
    s+=table(['礼包SKU','一般购买次数','有限最高币候选购买次数'],[[x['sku'],f"{d['cases']['general']['purchases'][x['index']]:.2f}",f"{opt['purchases'][x['index']]:.2f}"] for x in d['grant_units'][:22] if x['index'] not in [4,5] and (d['cases']['general']['purchases'][x['index']]>0 or opt['purchases'][x['index']]>0)])
    s+='免费只有约72币，够主店20币技能书或25币金属，不够100币信物；小额约419币可选择100币首档信物＋材料；一般/有限最优约7800～8100币，可选择更深材料档。不是这些物品同时全拿，也没有按“免费先扣完”把货架美元成本写成0。纪念卡150／300币价与其他钓鱼专属仍按原专属报价候选，未用旧320／800价。\n\n'
    s+='## 6. e8 落配置：每行字段与实际币量\n\n源快照80583a2；以下ID为查重后的候选，不是已经占号。落地前在目标分支再核，不覆盖别人的在途配置。\n\n'
    s+=table(['表／行','字段','当前→建议','代码要求'],[['ActvFishingGameCfg／21219100','新增PointCoinBp、TargetCoinBp','无→5000、100','新增schema、读取及余数存档；旧FishCoinBonusBp无人读，不能填它'],['ActvFishingGameOrderRule／1～3','RandomWeight','100／50／10保持','轮品质抽取'],['同表／4～6','鱼品质权重字段','按第2节新矩阵','只在可选品质归一化，3鱼不重复'],['ActvFishingGameRod／21219117','ScoreBonusBp / MaxCatchCount','2000 / 5','×5逐条'],['同表／21219119','ScoreBonusBp / MaxCatchCount','6000 / 10','×10逐条'],['同表／21219123','ScoreBonusBp / MaxCatchCount','10000 / 源50→10','自动单独硬限制1，不能把共用Max设1破坏手动'],['同表／21219116','ScoreBonusBp / MaxCatchCount','0 / 1保持','免费竿'],['旧TARGET_REFRESH／24、TARGET_SCORE／25','MatchCount','保持既有布尔语义','不是发币系数；目标不额外算榜分']])
    s+='OrderRule奖励行字段为RuleKind、OrderQuality、MatchCount、RewardOutcomeJson。下表Count写入JSON：`[{"itemID":9201077,"count":下表点数,"weight":1}]`。MatchCount定义为本轮第几种命中，必须修改读奖函数支持该键；完成固定MatchCount=3。count是进入TargetCoinBp转换的原始点数，不是直接发背包；需同步客户端进度/奖励显示。鱼品质权重的真实列名为FishQuality1Weight～FishQuality4Weight。\n\n'
    s+=table(['ID','RuleKind','OrderQuality','MatchCount','Count原始点','折算币进度'],[[i,'TARGET_HIT_REWARD',q,n,v,f'{v*.01:.2f}'] for i,q,n,v in m['hit_rows']]+[[i,'TARGET_COMPLETE_REWARD',q,n,v,f'{v*.01:.2f}'] for i,q,n,v in m['completion_rows']])
    s+='复用19/20/21/22/23：22不再代表绝世鱼命中，23不再用OrderQuality=0兜底。旧REWARD_POOL 7～18不再次发奖；按轮品质和命中序号取奖，禁止仍用鱼品质或传−1取首行。\n\n'
    s+=table(['Pack／BP轨','RewardID组','新增Reward行ID','直接新增鱼币Count','注意'],[[x['sku'],x['reward_group'],x['reward_row'],x['coin'],x['special']] for x in m['grant_rows']])
    s+='Reward__Reward表写ID＝上表新增行ID、RewardID＝上表组、ItemType＝1、ItemID＝9201077、MinNum＝上表数量、DropType＝1、DropPara＝10000；它没有Count字段。上述礼包/BP赠币不乘PointCoinBp、不乘TargetCoinBp，也不吃鱼竿倍率。只在相应购买/领奖事件发一次。新BP组9230，等级行923001～923020；免费/进阶/豪华Lv1分别82062700/82062720/82062740，原逐级饵清单仍见BP章节，其他等级新增币0。旧4903085仅模型虚拟槽，不能同时再卖旧275饵BP。全购4903089源Content为空，必须挂上表新RewardID，仅增加一次自己的赠币，保留原85赠饵和最高权益；禁止把子礼包币125＋500＋1790又叠进去。\n\n'
    s+='普通币整数算法：`n=旧普通余数+Point×(10000+ScoreBonusBp)×PointCoinBp；发币=n//100000000；余数=n%100000000`。目标同理以10000为分母，基础和完成共用目标余数。积分独立按Point和ScoreBonusBp计，不能先将鱼币除0.5再取榜分；首返饵仍按品质3/5/10/20。所有存档、轮刷新和奖励在原幂等事务内按鱼序执行。\n\n'
    s+='## 7. 旧值 → 本次值与交接边界\n\n'
    s+=table(['旧稿','本次替代','范围'],[['按Lv1～8给完成26／60／127／…／380','轮品质固定34／68／135原始点，再统一1%换算','不按等级读奖'],['5/10批内去重后集齐丢尾鱼','每条完成普通币、目标、刷新、首返、升级','同一轮去重，新轮可再次命中同种鱼'],['最高50批或20批备选','手动上限10，自动每次1','20/50结果仅历史'],['共享1%＋免费65币＋39档累计实付','普通50%／目标1%＋免费Lv1 14币＋逐礼包直接赠币','选代表A，不新增累计实付机制'],['旧4.99+37.40%／24.98−25.82%','改用第5节本次独立重放值','旧数字算法已作废，用户接受的是偏差范围处理方式'],['旧单饵8.46864币自动竿','Lv8最高竿见第4节新普通转换＋品质目标','源基础表保留为代码事实，不回写篡改'],['旧排行榜门槛1090/5450、2310/11460','奖励框架保持，阈值暂存历史待按新币/积分分账复核','本次没有声称全新组合排名门槛已验证']])
    s+='**交接状态：完成离线精算、代表路径重放与行级配置草案；没有改TSV、没有改游戏代码、没有导表或实机验证。**新兑换币规则及小额偏差明示；新每日/拼图/三档罐未叠入，不把独立模块ROI相加冒充整活动已通过。候选系数、奖励和新增礼包币获确认后，e8再实现余数/读奖键并落表，用同一鱼序列回放对照；已拍板的逐条语义和最高竿次数可以按指令先执行。\n'
    return s
def integrate(md,c,d,m):
    p=ROOT/'正式值_给98_20261109.html';soup=BeautifulSoup(p.read_text('utf8'),'html.parser')
    old=soup.select_one('#panel-quality0951')
    if old:old.decompose();soup.select_one('#tab-quality0951').decompose()
    bt=soup.select_one('#tab-basis');nt=copy.copy(bt);nt['id']='tab-quality0951';nt['aria-controls']='panel-quality0951';nt.string='11-10品质 / 逐条 / 代表A';nt['data-tab']='quality0951'
    # Router uses data-key in some revisions: inherit each route attribute, replacing only basis.
    for k,v in list(nt.attrs.items()):
        if isinstance(v,str) and v=='basis':nt[k]='quality0951'
    bt.insert_after(nt)
    panel=soup.new_tag('section',attrs={'id':'panel-quality0951','role':'tabpanel','aria-labelledby':'tab-quality0951','class':soup.select_one('#panel-basis').get('class',[])})
    body=BeautifulSoup(markdown.markdown(md,extensions=['tables']),'html.parser')
    for t in body.select('table'):t.wrap(body.new_tag('div',attrs={'class':'table-wrap'}))
    body_html=str(body)
    panel.append(body);soup.select_one('#panel-basis').insert_after(panel)
    for t in soup.select('[role=tab]'):t['aria-selected']='true' if t==nt else 'false';t['tabindex']='0' if t==nt else '-1'
    for p0 in soup.select('[role=tabpanel]'):
        p0['hidden']=True
        if p0==panel:del p0['hidden']
    for key in ['basis','emission','target','paths','experience','exchange','auto','bp','rank']:
        pp=soup.select_one('#panel-'+key)
        if pp and not pp.select_one('.quality0951-note'):
            note=soup.new_tag('blockquote',attrs={'class':'quality0951-note'});note.string='11-10 09:51更新：本页原数值仅历史/独立模块对照，当前品质目标、批内逐条、最高手动10/自动1及代表A路径见“11-10品质 / 逐条 / 代表A”。原39档累计实付方案未采用；排行榜旧积分门槛须复核。';pp.insert(0,note)
    soup.title.string='钓鱼数值｜11-10品质三目标与逐条结算';soup.select_one('header h1').string=soup.title.string
    for intro in soup.select('header p'):
        if 'Point全额' in intro.get_text():intro.string='1鱼币＝1勋章＝$0.048；源Point不改，发币系数见本轮提案；首次只返饵、不加成。'
    soup.select('header p')[-1].string='当前评审：代表路径A、轮品质给奖、传说/绝世权重下降、×5/×10逐条、最高手动10/自动1；具体新系数待审，未改TSV或代码。'
    data=soup.select_one('#quality0951-model')
    if data:data.decompose()
    tag=soup.new_tag('script',attrs={'id':'quality0951-model','type':'application/json'});tag.string=json.dumps({'curve':c,'paths':d,'mapping':m},ensure_ascii=False).replace('</',r'<\/');soup.append(tag)
    for sc in soup.find_all('script'):
        if sc.get('type')!='application/json' and 'show(i<0?0:i)' in sc.get_text():sc.string=sc.get_text().replace('show(i<0?0:i)',"show(i<0?tabs.findIndex(t=>t.id==='tab-quality0951'):i)")
    p.write_text(str(soup),encoding='utf8')
    css=soup.style.get_text();solo='<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>11-10品质三目标与逐条</title><style>'+css+'</style><main><article>'+body_html+'</article></main></html>'
    (OUT/'品质三目标与逐条_单文件.html').write_text(solo,encoding='utf8')
    mp=ROOT/'正式值_给98_20261109.md';snapshot=OUT/'历史主文_更新前.md'
    if not snapshot.exists():snapshot.write_bytes(mp.read_bytes())
    old=snapshot.read_text('utf8')
    mp.write_text(md+'\n<!-- QUALITY0951_END -->\n\n<details><summary>展开历史方案及独立模块（以本次覆盖说明为准）</summary>\n\n'+old+'\n</details>\n',encoding='utf8')
def main():
    c=json.loads((OUT/'品质曲线精算.json').read_text('utf8'));d=json.loads((OUT/'品质逐条代表路径.json').read_text('utf8'));m=mapping(d);md=report(c,d,m);(OUT/'品质三目标与逐条.md').write_text(md,encoding='utf8');integrate(md,c,d,m)
    pp=ROOT/'收口_20261109/ACTIVE_NUMERIC_POLICY.json';p=json.loads(pp.read_text('utf8'));p.update(revision='QUALITY_SEQUENTIAL_0951',renderer='tools/fishing_quality_0951_report.py',representative_path_A_selected=True,cumulative_cash_39_selected=False,current_model='../收口_20261110/品质三目标与逐条_0951/品质逐条代表路径.json',current_scope='11-10：A代表校准，品质奖励/普通50%目标1%为新提案；最高手动10自动1、5/10批内逐条已拍板。新罐/拼图/每日未叠；未改配置代码',highest_manual_catch_count=10,highest_auto_settlement_count=1,batch_settlement='SEQUENTIAL_EVERY_FISH',emission_candidate_scope='旧39档方案历史，未采用；新代表A见current_model',highest_auto_coin_ev=c['levels'][-1]['point_ev']+c['levels'][-1]['target_points_per_bait']*.01,highest_auto_usd_ev=(c['levels'][-1]['point_ev']+c['levels'][-1]['target_points_per_bait']*.01)*.048,downstream_results_valid_scope='当前只以09:51模型所列7条路径为准，其他历史独立模块不可叠加',target_quality_rewards_proposed=True)
    pp.write_text(json.dumps(p,ensure_ascii=False,indent=2),encoding='utf8');print(json.dumps({'html_sha256':sha(ROOT/'正式值_给98_20261109.html'),'config_rows':len(m['grant_rows']),'id_audits':len(m['id_audit'])},ensure_ascii=False))
if __name__=='__main__':main()
