"""由已确认记录和冻结模型生成同源MD/HTML，不改历史审稿页。"""
from pathlib import Path
import html,json
import markdown

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'收口_20261109'

def historical_main():
    sim=json.loads((OUT/'整期路径_试算.json').read_text(encoding='utf-8'))
    old=json.loads((ROOT/'evidence/x3_design_v2.json').read_text(encoding='utf-8'))
    model=json.loads((ROOT/'evidence/model.json').read_text(encoding='utf-8'))
    stage=json.loads((ROOT/'单渔场图鉴阶段投放_20261106/图鉴阶段_当前调整.json').read_text(encoding='utf-8'))
    design=json.loads((ROOT/'纪念卡与英雄皮肤_20261106/设计数据.json').read_text(encoding='utf-8'))
    snap=json.loads((OUT/'当前字段_冻结摘录.json').read_text(encoding='utf-8'))['tables']
    lines=[]
    def p(s):lines.append(s+'\n')
    def table(head,rows):
        lines.append('| '+' | '.join(head)+' |\n| '+' | '.join(['---']*len(head))+' |')
        for row in rows:lines.append('| '+' | '.join(str(x).replace('|','／').replace('\n','；') for x in row)+' |')
        lines.append('')
    p('# 钓鱼正式值｜给98 · 2026-11-09收口稿')
    p('用户关心：先把所有代币的美元口径列清，再看免费／付费体验与三目标数量建议。')
    p('**当前顺序：按用户17:21要求先看钓鱼体验曲线，再评审基础／集齐各50%的建议，三目标具体数量尚未定稿。17:18奖励、整期与兑换成本保留为历史试算，不能当作50%建议的最终报价。** 成就6档沿旧HTML候选，完整配置未改、未导表、未进游戏；互动道具效果/正式ID由互动窗口交付。本稿不代表整案已验收。')
    p('配置及代码基线为feature/fishing-opt-df-20261105@80583a252f8054c89636c6c529ddefee6afad839（本地冻结对象，不声称当前远端最新）。本轮用户确认优先于11-05/06的草案和mr_df。')
    from token_values_20261109 import build as build_token_values
    from token_values_report import md_section as token_values_md
    token_values=build_token_values()
    token_section=token_values_md(token_values)
    p(token_section)
    (OUT/'代币价值_1748/代币价值说明.md').write_text(token_section,encoding='utf-8')
    p('## 1. 本轮已定：鱼竿、纪念卡商店、皮肤与互动道具')
    table(['表 / 行 / 字段','开发占位或旧稿','正式值 / 当前结论','依据'],[
      ['ActvFishingGameRod / 21219116','30%／无加成／1条','免费竿30%、×1、重量下限0%、1条','原值保留'],
      ['ActvFishingGameRod / 21219117 / HitAreaBp,FishCoinBonusBp,ScoreBonusBp,BigFishLowerBoundBp,MaxCatchCount','3000,0,0,0,5','3500,2000,2000,300,5','用户11-09确认旧稿'],
      ['ActvFishingGameRod / 21219119 / 同上','3000,0,0,0,10','4500,6000,6000,900,10','用户11-09确认旧稿'],
      ['ActvFishingGameRod / 21219123 / 同上','3000,0,0,0,50','6000,10000,10000,1500,50','用户11-09确认旧稿'],
      ['FishCoinBonusBp / ScoreBonusBp消费代码','当前直接产币仅使用ScoreBonusBp，FishCoinBonusBp用于旧交单','币和累计分取同一总额，只乘一次最高竿倍率；不得把两个字段再相乘','用户确认；程序对齐'],
      ['AutoMaxCatchCount（行为口径；现有表字段MaxCatchCount）','50','50；min(余饵,50)，最高档手动仍最多10','用户11-05已定，不新增同义配置字段'],
      ['Pack / 4903086~089 / Price','105／111／116／116','$4.99／$19.99／$49.99／$49.99；对应价档不变','用户已定'],
      ['ChainPack / 960 / PackList,CustomParameters','4903086,087,088；5+全购089','保留现役组合礼包；单买过任一档后全购不可用','用户已定'],
      ['新增纪念卡Exchange / 低价槽 Price,BuyCount','320币，3张','320币，3张','保留原低价档'],
      ['新增纪念卡Exchange / 高价槽 Price,BuyCount','800币，3张；后续曾建议5张','800币，7张；商店合计10张','用户定商店10张；拆分按保留低价档整理'],
      ['纪念卡Exchange服务端与客户端购买条件','未实现新卡满级拦截','卡达到配置最大等级后不可兑换；界面同步禁用；服务端必须拦截','用户11-09新增代码要求'],
      ['HeroSkin获取道具 / Pack 4903088奖励组82062260','9201126皮肤占位、无真实效果','替换为阿米娜钓鱼大师正式皮肤道具；最高竿及全购获得','用户11-09确认专属渠道'],
      ['Exchange / 2800币新槽 / Reward,Price,BuyCount','同款英雄皮肤，2800币限1','改新制作的皮肤互动道具，2800币；限1沿旧槽整理，正式ID/具体效果待互动窗口','用户11-09补充，不删除槽位'],
    ])
    p('纪念卡供给上限为成就6＋图鉴6＋商店10＝**22张**，升级仍需20张。满级后不能兑换不等于“库存足够就禁止”，不擅自扩大拦截；玩家满级前连续兑换仍可能出现用户允许的少量溢出。接口在扣币前检查，失败不扣币/限购次数。')
    p('### 鱼竿附赠内容：保留原对应价档，替换皮肤占位')
    table(['Pack / 奖励组','鱼饵','定向辅助','钻石','100 VIP点道具','其他'],[
      ['4903086 / 82062234',5,0,2500,25,'×5鱼竿道具1'],
      ['4903087 / 82062236',20,2,10000,100,'×10鱼竿道具1'],
      ['4903088 / 82062260',60,6,25000,250,'最高竿道具1＋正式英雄皮肤1'],
      ['4903089 / 组合全购逻辑汇总',85,8,37500,375,'三档权益，皮肤仅1份；不得在全购SKU再发一遍三档内容'],
    ])
    table(['表 / 行 / 字段','旧 / 占位','整理值','依据'],[
      ['ActvUnionRechargeBargainScore / 29~32 / ScorePerUnit','1250／5000／12500／12500','保持1250／5000／12500／12500','与旧竿同价档一致；全购按实际$49.99计，不加三档'],
      ['Pack / 4903086~089 / GuildGift','空','四包保持空，不新增公会礼物；202／204／205／205仅作未批准的同价档候选','沿旧窗口最终交接；团购积分和公会礼物是两套系统'],
    ])
    p('## 2. 钓鱼体验曲线：先体验，再按50%评审数值')
    from free_paid_experience_report import md_section as experience_md
    experience=experience_md()
    p(experience)
    (OUT/'免费付费体验_1722/体验说明.md').write_text(experience,encoding='utf-8')
    p('### 以下为17:18历史三目标试算，不作为当前定数')
    p('17:19已将基础三条合计／集齐额外改为各50%的设计方向，17:21要求先看上方体验再定具体数。本段旧奖励和旧整期仅保留可追溯计算，不能当成50%分配已通过。')
    from target_plain_language import md_intro
    p(md_intro())
    p('### 完整奖励档位与实施对照')
    table(['本轮档位（不是钓到鱼的品质）','出现权重','第1种目标','第2种目标','最后一种合计','整轮鱼币','配置实现'],[
      ['稀有',100,2,2,64,68,'每个新目标发2，集齐额外发62'],
      ['史诗',50,5,5,125,135,'每个新目标发5，集齐额外发120'],
      ['传说',10,10,10,250,270,'每个新目标发10，集齐额外发240'],
    ])
    p('三种奖励档按100/50/10的权重抽取，平均一整轮101.5625鱼币；本次重分配不增加整轮预算。最后一种合计64/125/250鱼币，含该条基础奖与集齐大奖，不能再把合计额外发一次。鱼竿倍率对本批普通鱼＋目标鱼的总鱼币合计乘一次，向下取整；累计积分同额增加，兑换扣币不扣累计分。')
    table(['表 / 行 / 字段或逻辑','开发占位','候选正式值','依据'],[
      ['ActvFishingGameFish / Indigo32鱼 / Point','品质1/2/3/4＝2/4/10/50','保留2/4/10/50作为非重点鱼售价','沿旧稿Point，不暗增基础倍率'],
      ['Catch.PlanFishingCatch / ordinary coin','全部鱼Point，包含推进目标鱼','新命中目标每种扣除1条普通售价；本批同种多条的余鱼正常出售','用户明确目标不重复出售'],
      ['OrderRule / 19~22 / TARGET_HIT_REWARD','按鱼品质20/40/80/160','按本轮orderQuality配2/5/10鱼币，每种首次命中各一次','用户已定基础反馈；需98改匹配依据，并处理旧多余规则行'],
      ['OrderRule / 23 / TARGET_COMPLETE_REWARD','统一额外200','按本轮档配额外62/120/240鱼币，3种集齐仅一次；需要分档新行','用户已定主要价值放集齐；最后一种仍另有该条基础奖'],
      ['OrderRule / 24 / TARGET_REFRESH.MatchCount','1','1：集齐立即整组刷新','前两种同奖、最后一种大反馈；单批最多一轮'],
      ['OrderRule / 25 / TARGET_SCORE.MatchCount','1','1：目标奖励鱼币也计累计积分','一套币分，用户已定'],
      ['GenerateTargets / 抽目标','3种不重复；100/50/10轮档权重','保留开发不重复三种；旧重复模型已废弃，本文重算','不默改开发机制；已列模型差异'],
    ])
    p('精算在固定等级、不跨级、100%成功、同种每批只命中一次且批内最多一轮条件下，1级单条平均10.40饵/轮、50条批量50.21饵/轮；8级分别152.37和176.91。旧15.32等结果来自可重复槽位，不沿用。实际整期路径另做跨级模拟。')
    p('## 3. 图鉴、成就、BP与常规补给')
    table(['表 / 行 / 字段','原配置 / 旧稿','整理值','依据'],[
      ['ActvFishingGameCfg / 21219100 / GuideGroupIDs','21760001,21760002','仅21760001；服务端拒绝场2','用户已定单渔场'],
      ['Milestone / 原13770201~205及新增行 / RequiredUniqueFishCount,RewardID','旧5档4/8/16/24/32及材料奖','替换为以下10档；新ID由98按当前分支分配，不能保留旧奖励重复发','用户删末两档后保留10档'],
      ['Fish / 32鱼首次收集返饵','3/5/10/20按品质，单场总196','保持首次才返；32种仍保留，不因图鉴28种结束删鱼','已定'],
    ])
    table(['收集不同鱼种','本档信物','本档纪念卡','累计信物','累计卡'],[
      [s['target_unique_fish'],s['target_goods'].get('52003',0),s['target_goods'].get('NEW_FISH_CARD',0),s['cumulative'].get('52003',0),s['cumulative'].get('NEW_FISH_CARD',0)] for s in stage['active_stages']])
    p('移出的30/32种末两档不另加奖励入口，不自动把2卡10信物塞入BP或成就；新商店10张以本轮确认覆盖旧“18张不足”的讨论。')
    p('### 成就6档：沿已展示HTML候选，不额外扩大奖励')
    table(['累计成功鱼数','现金USD','鱼饵','纪念卡','钻石','100 VIP点道具'],[[z['successful_fish'],f"${z['usd']:.2f}",z['bait'],z['card'],z['gem'],z['vip']] for z in design['packs']])
    p('合计$186.94、1052饵、6卡。原8档4903063~4903070不能与新6档同时出售；具体Pack/Reward正式ID交98分配。门槛采用成功鱼数，×50成功计50；既有代码若只认等级解锁，需对齐计数，不能只改文案。本文情景在达标后才购包发饵，未提前借用未来奖励。')
    table(['模块 / 表字段','原值','整理值与条件'],[
      ['BP / AO10072107关联奖励组9204','满级2000XP；20档；$9.99','保留；免费总50饵＋10h通用，付费额外275饵＋5辅助'],
      ['每日任务 / 登录及BP任务','登录每日2饵；其他任务290XP；钓鱼1/5/10/20给10/50/100/200XP','7天14饵；每天满任务最多650XP；其他任务做满7天2030XP可满BP，不假设每饵固定经验'],
      ['存钱罐 / Pack4903076 / Price,Content / 主Cfg.PiggyScorePerFish,PiggyTargetScore','$2.99；50饵＋1503钻＋15个100VIP点；2/鱼，40点','保留：钓20条后获得一次购买资格；不是钓20条免费送50饵'],
      ['常规补给 / 4903077~4903084','旧价、数量及限购','原样保留；尤其4903081=$99.99、500饵、10辅助、50000钻、500VIP道具、限10'],
    ])
    p('## 4. 商店、排行、回收与累充')
    p('现有20位材料/主城兑换的价格、数量和限购先沿原稿，不把2800币互动道具当英雄皮肤重复投。以下是原商店完整摘录，新增3位单独列于第1节；未定美元价的外显不编造估值。')
    p('池深静态核对：旧20槽12种，新卡2槽与互动1槽后为23槽14种；全店价格×限购共1,147,700币，其中旧店1,138,340、新3槽9360。旧店已核美元价的15槽共930,540币；排除14天主城外显后，实用材料14槽7种共923,040币。若仅看金属/传奇书/传奇信物/高级木板四类核心材料，则10槽共166,875币；这不是玩家都需要的承诺。全部有有限限购，无无限槽。超R示例平均41,366币低于核心池深，尚未耗尽该池。')
    table(['Exchange行','现有奖励','数量','鱼币','限购'],[[z['id'],f"{z['x3_name']}({z['x3_item']})",z['x3_quantity'],z['x3_price'],z['x3_limit']] for z in model['exchange']])
    p('纪念卡10张全部兑换需6560币，加互动道具共9360币。若已从成就和图鉴拿12张，只补满级缺的8张，按先低价后高价只需4960币，再加互动道具为7760币；商店上限10张不是强制买10张。')
    p('### 日榜：先按对应鱼种迁移，暴露原本的解锁门槛')
    fm={f['id']:f for f in model['fish']}
    dayrows=[]
    for z in snap['ActvFishingGameRank__ActvFishingGameRank']:
        if z['Scope']!='DAILY_TARGET_MAX_WEIGHT':continue
        fid=int(z['FishID'])-32;f=fm[fid]
        level=next(l['level'] for l in model['pool_model'] if l['farm']==21760001 and any(int(r['FishID'])==fid for r in __import__('closeout_20261109').table('ActvFishingGameDrop__ActvFishingGameDrop') if int(r['PoolID'])==l['pool']))
        dayrows.append([z['ID'],int(z['DayIndex'])+1 if 'DayIndex' in z else '?',z['FishID'],fid,f['min_g'],f['max_g'],level])
    table(['Rank规则行','活动第几日','原场2鱼ID','FishID正式候选','DailyTargetMinGram','DailyTargetMaxGram','最早解锁等级'],dayrows)
    p('此处按同鱼种迁移，不擅自重设计每天目标。注意第1日原目标对应鱼需6级、第5日需8级；这是原配置已有的参与限制，若希望每天低付费玩家也能参榜，另作一轮目标调整。总榜按累计鱼币，日榜按指定鱼最大重量。')
    table(['榜单 / 名次','原材料已知USD','鱼币','整理意见'],[[z['scope']+' '+str(z['begin'])+'~'+str(z['end']),f"${z['known_usd']:.2f}",int(z['fish_coin']),'保留原奖；按名次追加，不摊给每个人'] for z in old['rank']])
    p('日榜第1名每天10000币，不能当成人人固定收入；一场额外奖励就高于上述补卡＋互动7760币。整期ROI主表不含任何榜奖，拿奖情景须在同一钱包增加榜币后重新分配，不能把榜币既兑换又回收。')
    table(['表 / 行 / 字段','旧','正式口径'],[
      ['Retake / 21371366 / Reward82062012','旧回收奖需替换','每1未用鱼饵按R2100回收1钻；旧200钻终值作废'],
      ['Retake / 21371367 / Reward82062013','旧3分钟通用加速路线','每1鱼币回收1008冒险阅历×1'],
      ['Retake / Item鱼9201038~069及9201092~123','原鱼有奖励回收','鱼不发回收奖励；鱼走消耗，不保留旧鱼回收估值'],
      ['AO10072106 / ItemRecycle','仍列旧饵、币、鱼回收链','与Retake同步，去掉所有旧鱼发奖路径；不能只改一张表'],
      ['节日累充 / W2同窗AO / RechargePointPackWhitelist','原钓鱼SKU不在白名单；旧试算用100652/629（P1）','用户允许接入现有累充；须确认W2实际同窗活动并补钓鱼有效SKU及新成就SKU；不得将P1钥匙参考直接当W2已生效'],
    ])
    p('累充示例只展示旧模板钥匙链的条件价值，单列不纳入钓鱼自身ROI。实际W2同窗活动、白名单、钥匙对应奖池需要98/leader确认；若不是该池，应重新计价。鱼竿全购只按实际全购价计充值积分，不能把三子包虚拟购买再计一次。')
    p('## 5. 17:18历史整期显式路径试算（不是50%建议）')
    p('本节币数、卡数与ROI沿17:18旧奖励模型保留，未套用本次50%建议；当前体验分析在第2节。用户定最终数后再重算此整期账，不能把本节当成新方案兑现承诺。')
    p('这是5条可复核购买路线，**不是线上R级行为预测**。1000条随机轨迹/路线，种子20261109。7天登录与非钓鱼BP任务做满；100%成功；先钓后领首次返饵；成就/罐达标后才购；辅助只替换每批第1条。按“先补纪念卡至20→互动道具→剩余币换材料”使用唯一钱包。皮肤、卡、互动、鱼竿便利、未用辅助均不编美元价；已知材料ROI是下界。')
    table(['路线','明确购买内容','现金USD'],[
      ['免费','7天登录＋免费BP，无付费',0],
      ['小R示例','×5竿＋付费BP＋存钱罐',17.97],
      ['中R示例','全购竿＋付费BP＋罐＋前4档成就',99.93],
      ['大R示例','全购竿＋付费BP＋罐＋全部6档成就＋1个$99.99补给',349.90],
      ['超R示例','同上，但$99.99补给共8个，未超限10',1049.83],
    ])
    table(['路线','平均成功鱼','鱼币P50〔P10~P90〕','平均总卡','可兑互动比例','皮肤'],[
      [z['path']['name'],f"{z['mean']['catches']:.0f}",f"{z['coin_p10_p50_p90'][1]:.0f}〔{z['coin_p10_p50_p90'][0]:.0f}~{z['coin_p10_p50_p90'][2]:.0f}〕",f"{z['mean']['total_card']:.2f}",f"{z['interaction_rate']:.0%}",'有' if z['skin_owned'] else '无'] for z in sim['paths']])
    table(['路线','直接已知材料USD¹','换材料USD²','钓鱼已知合计USD','钓鱼自身ROI下界','条件累充钥匙/参考USD³'],[
      [z['path']['name'],f"{z['mean']['direct']:.2f}",f"{z['mean']['special_route_material_usd']:.2f}",f"{z['mean']['isolated_known_usd']:.2f}",'不适用' if z['known_roi_fishing_only'] is None else f"{z['known_roi_fishing_only']:.2f}×",f"{z['mean']['keys']:.0f} / ${z['mean']['key_usd']:.2f}"] for z in sim['paths']])
    p('¹含钻石、VIP点道具、免费BP加速、图鉴传奇信物；不含卡/皮肤/互动等缺价物。²每条轨迹实际币余额经原商店有限兑换动态规划后求均值，不拿平均币线性乘单价；先买卡和互动的币不再计材料。³旧100652/629累充模板，是否同窗未核，故仅条件旁列。使用掉的饵不再按$0.4回收叠加。')
    p('当前按单条小奖、集齐大奖重算：'+ '；'.join(f"${z['cash_usd']:.2f}路径平均约{z['mean']['coins']:.0f}鱼币" for z in sim['paths'])+'。这些是固定购包路径，不是最低满级成本；买卡与互动共用一个钱包，不把两件都写成必得。')
    p('另有“只换材料”路线，在相同5条轨迹上材料兑换期望分别为'+ '、'.join(f"${z['mean']['material_route_usd']:.2f}" for z in sim['paths'])+'；这是放弃卡/互动的替代选择，不与主表相加。')
    p('**历史ROI验收边界**：当前能复核路径内部现金、奖励与兑换守恒，但尚未取得同模块、同窗口、同渠道范围的历史整期ROI基准，不能据此判定“ROI未投爆已通过”。不拿P2旧回收单饵估值或大富翁阶段实付成本冒充钓鱼整期ROI基准。三目标金额确认后，本文仍需由负责人接受这一未核边界或补同口径基准再作整案验收。')
    p('## 6. 交98的程序差异与实施边界')
    for s in [
      '优先对齐已定普通鱼与目标结算：只有非推进目标的鱼出售；第一/第二目标同奖，第三显示该条小奖＋完成额外奖；按本轮档位而非鱼品质选奖励。',
      '鱼币/累计分共用一次最高竿倍率；总榜累计获得不因兑换下降；全购不重复记账。',
      '新纪念卡满级后服务端禁止兑换，客户端同步状态；保持用户允许的10张限购上限，不擅自改为库存够用即禁买。',
      '皮肤真道具替换占位9201126；2800币位接互动窗口正式道具ID和效果，不把占位无效果道具上线。',
      '成就成功鱼数门槛、新10档图鉴、单渔场日榜鱼ID及重量区间同步，正式新ID由98分配；旧8档和旧图鉴奖不能并发。',
      '失败扣饵是用户11-06已定要求；旧报告曾是失败不扣，需98核当前失败路径，本文100%成功模型不证明失败路径已实现。',
      '累充核W2同窗实际AO后补白名单；不按旧P1快照宣称已联动。回收同时反查AO.ItemRecycle与Retake，旧鱼奖励链必须断开。',
    ]:p('- '+s)
    p('正式配置执行后：98在本人WT跑官方本地导表exit0，按引用链反查实际导出值；本窗没有改TSV、导表、提交、推送或部署。数值与程序状态分开汇报。')
    p('## 7. 数据与复算入口')
    p('用户确认真源：`数值收口_用户确认_20261109.md`；原对话01a1ab8f及本轮01a1bf64。历史10档真源为`图鉴阶段_当前调整.json`，旧12档/独立累计投卡线已废弃。')
    p('复算：`python -X utf8 tools/closeout_20261109.py` → `python -X utf8 tools/render_closeout_20261109.py`。输出冻结摘录、三目标精算及逐路径情景JSON均在`收口_20261109/`；脚本不修改游戏仓库或旧报告。')
    if (OUT/'兑换美元成本/兑换美元成本_模型.json').exists():
        from exchange_cost_report import md_section
        section=md_section()
        p(section)
        (OUT/'兑换美元成本/兑换预期美元_说明.md').write_text(section,encoding='utf-8')
    md='\n'.join(lines)
    (ROOT/'正式值_给98_20261109.md').write_text(md,encoding='utf-8')
    body=markdown.markdown(md,extensions=['tables','fenced_code'])
    body=body.replace('<table>','<div class="table-wrap"><table>').replace('</table>','</table></div>')
    css='''*{box-sizing:border-box}body{margin:0;background:#f0f2f4;color:#22313a;font:16px/1.8 "Microsoft YaHei",sans-serif}main{max-width:1260px;margin:0 auto;padding:42px;background:white}h1{font-size:30px;line-height:1.4;color:#123f50;border-bottom:4px solid #c89b53;padding-bottom:22px}h2{font-size:24px;color:#135567;margin-top:46px}h3{font-size:20px}p{margin:15px 0}strong{color:#764219}table{border-collapse:collapse;width:100%;font-size:15px;line-height:1.65}th,td{padding:12px;border:1px solid #ced6dc;text-align:left;vertical-align:top;overflow-wrap:anywhere}th{background:#e8f0f3;color:#123f50}tr:nth-child(even){background:#f7f9fa}.table-wrap{overflow:auto;margin:24px 0}code{font-size:14px;overflow-wrap:anywhere}@media(max-width:700px){main{padding:22px 16px}h1{font-size:25px}h2{font-size:22px}table{min-width:700px}}'''
    output=f'<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>钓鱼数值收口 · 20261109</title><style>{css}</style></head><body><main>{body}</main></body></html>'
    output=output.replace('</style>','p{overflow-wrap:anywhere}</style>')
    (OUT/'字段长表_历史排版.html').write_text(output,encoding='utf-8')
    from render_fishing_dashboard import render
    render()
    print('Rendered MD and paginated dashboard',len(md))

def main():
    from render_slot_style_fishing import main as current_main
    current_main()

if __name__=='__main__':main()
