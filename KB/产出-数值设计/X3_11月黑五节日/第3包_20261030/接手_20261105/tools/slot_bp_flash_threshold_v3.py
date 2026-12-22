"""Keep direct-sale quantities; model better flash sales and higher skin gates.

Only numerical reports are written. Main/flash points are kept separate because
their token yields now differ. Existing procurement + BP purchase rules remain.
"""
from pathlib import Path
import numpy as np
import json, copy, datetime, subprocess, markdown
import calculate_coin_unit_value as old
from slot_bp_plan_model import path as main_trace

R=Path(__file__).resolve().parents[1]
D=R/'BP累充_提高门槛_v3_20261106'
D.mkdir(exist_ok=True)
P=copy.deepcopy(old.PLANS['A'])
P['ratio']=1.;P['cum_coins'][5]=240
LEVELS=np.array([1+100*i for i in range(20)])
PRICE_FLASH=[('211241',50,499),('211242',200,1999),('211246',1000,9999),('211248',1000,9999)]

def flash_dp(windows, trace=False):
    cap=2250*windows//50
    dp=np.full(cap+1,10**12,dtype=np.int64);dp[0]=0
    states={0:(0,[])}
    for pid,pts,cents in PRICE_FLASH:
        for win in range(windows):
            k=pts//50;dp[k:]=np.minimum(dp[k:],dp[:-k]+cents)
            if trace:
                out=dict(states)
                for p,(cost,steps) in states.items():
                    q=p+pts;new=(cost+cents,steps+[{'pack':pid,'window':win+1,'points':pts,'cash_cents':cents,'coins':pts*3//5}])
                    if q not in out or new[0]<out[q][0]:out[q]=new
                states=out
    return dp,states

def procurement(days=7,windows=6):
    main=old.procurement(days=days,windows=0)
    fd,_=flash_dp(windows);j=np.flatnonzero(fd<10**12);nf=len(j);nm=len(main['cash'])
    return {'paid_cash':np.repeat(main['cash'],nf)+np.tile(fd[j],nm),
            'main_points':np.repeat(main['points_normal'],nf),
            'flash_points':np.tile(j*50,nm),
            'wine_points':np.repeat(main['wine_points'],nf),
            'wine_count':np.repeat(main['wine'],nf)}

def batches(paid,free,owned=0,cum=True,flags=None):
    mainq=paid['main_points']//2
    flashq=paid['flash_points']*3//5
    for adv,sup in (flags if flags is not None else [(0,0),(1,0),(0,1),(1,1)]):
        for common in range(6 if cum else 1):
            pts=paid['main_points']+paid['flash_points']+paid['wine_points']+adv*100+sup*200+common*50
            rebate=sum(np.where(pts>=t,q,0) for t,q in zip(P['cum_points'],P['cum_coins'])) if cum else np.zeros_like(pts)
            base=mainq+flashq+free+owned+rebate;n=base.copy()
            for _ in range(22):
                lv=np.searchsorted(LEVELS,n,side='right')
                grant=old.BPC['free'][lv]*(2 if sup else 1)+old.BPC['advance'][lv]*adv+old.BPC['super'][lv]*sup
                z=base+grant
                if np.array_equal(z,n):break
                n=z
            else:raise ValueError('Unbounded BP feedback')
            yield {'cash':paid['paid_cash']+adv*999+sup*1999+common*499,'coins':n,
                   'main_coins':mainq,'flash_coins':flashq,'cum':rebate,'bp':grant,'level':lv,
                   'main_points':paid['main_points'],'flash_points':paid['flash_points'],
                   'wine_points':paid['wine_points'],'wine_count':paid['wine_count'],'points':pts,
                   'adv':np.full_like(pts,adv),'sup':np.full_like(pts,sup),
                   'common':np.full_like(pts,common),'free':np.full_like(pts,free),'owned':np.full_like(pts,owned)}

def choose_many(paid,requests,free=7,owned=0,cum=True,flags=None):
    best={name:None for name,_,_ in requests}
    for a in batches(paid,free,owned,cum,flags):
        for name,kind,limit in requests:
            ix=np.flatnonzero(a['coins']>=limit if kind=='gate' else a['cash']<=limit)
            if not len(ix):continue
            if kind=='gate':
                v=a['cash'][ix];ix=ix[v==v.min()];ii=ix[np.argmin(a['coins'][ix])]
            else:
                v=a['coins'][ix];ix=ix[v==v.max()];ii=ix[np.argmin(a['cash'][ix])]
            row={k:int(v[ii]) for k,v in a.items()}
            key=(row['cash'],row['coins']) if kind=='gate' else (-row['coins'],row['cash'])
            cur=best[name]
            if cur is None or key<((cur['cash'],cur['coins']) if kind=='gate' else (-cur['coins'],cur['cash'])):best[name]=row
    assert all(v is not None for v in best.values())
    return best

def trace(row,days=7,windows=6):
    assert row['wine_count']==0,'Trace wine route explicitly if selected'
    mc,ms=main_trace(row['main_points'],days=days,windows=0)
    _,states=flash_dp(windows,trace=True);fc,fs=states[row['flash_points']]
    assert mc+fc+row['adv']*999+row['sup']*1999+row['common']*499==row['cash']
    return {'main':ms,'flash':fs,'BP_cents':row['adv']*999+row['sup']*1999,'common_cents':row['common']*499}

def run():
    paid=procurement();budgets=[('免费',0),('小R',499),('中R',4999),('中R深度',19996),('大R起步',29997),('普通皮预算',50000),('私密皮预算',80000),('超R',199999),('货架买满',350000)]
    req=[(str(g),'gate',g) for g in [2500,3400,3450,3500,4000,5400,5500,5550,5600]]+[(n,'budget',b) for n,b in budgets]
    best=choose_many(paid,req)
    for g in ['3500','5500']:best[g]['purchase_steps']=trace(best[g])
    assert [best[k]['cash'] for k in ['3500','5500']]==[50983,78984]
    preowned=choose_many(paid,[('ordinary','gate',3500),('private','gate',5500)],owned=75)
    late=[]
    for days in [1,3,5,7]:
        z=choose_many(procurement(days,3*min(days,2)),[('ordinary','gate',3500),('private','gate',5500)],free=days)
        late.append({'days':days,**z})
    no_flash=choose_many(procurement(windows=0),[('ordinary','gate',3500),('private','gate',5500)])
    tiers={}
    costreq=[(str(b),'budget',b) for b in [50000,80000,200000]]
    tiers['cum']=choose_many(paid,costreq,free=0,flags=[(0,0)])
    tiers['BP_cum']=choose_many(paid,costreq,free=0,flags=[(1,1)])
    data={'at':datetime.datetime.now().astimezone().isoformat(),'source_config_commit':subprocess.check_output(['git','-C','D:/X3Worktrees/bf-slot-df-b776-20261105','rev-parse','HEAD']).decode().strip(),
          'user_decision':'保留直购原币量，增加BP累充后提高皮肤累计条件；抢购ROI应高于主链；削直购80%与新增补钻作废',
          'proposed_gates':[3500,5500],'gates_more_exact_alternative':[3450,5550],
          'main_coin_ratio':1.,'flash_coin_ratio_vs_main':1.2,'flash_coin_rows':[30,120,600,600],
          'cum_points':P['cum_points'],'cum_coins':P['cum_coins'],'BP_levels':LEVELS.tolist(),
          'BP_track_coins':[10,44,160],'BP_all_claimed_coins':224,'main_states':len(old.procurement(windows=0)['cash']),'combined_paid_states':len(paid['paid_cash']),
          'skin_and_budget_paths':best,'budgets':budgets,'preowned75':preowned,'late_entry':late,'cost_tiers':tiers,
          'caps':{'main':9975,'flash':8100,'daily':7,'BP':224,'cum':2295,'new_total':20601,'including_preowned75':20676},
          'scope':['只更新数值讨论稿，不改游戏TSV，不部署、不占Unity。','主链和抢购分别建模：不再用所有付费积分乘统一比率。','抢购20%额外币、3500/5500为本次推荐值；BP累充保留上一版认可值。','皮肤固定累计条件，不是随机中奖；P50/P90不伪造差异。','完整活动ROI、真实需求、程序与环境未核单列。']}
    data['no_flash_skin_costs']=no_flash
    (D/'数值测算_v3.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
    oldmd=(R/'BP累充_无拜访推荐_v2_20261106/BP累充数值_v2.md').read_text(encoding='utf-8')
    bp=oldmd[oldmd.index('## 1. BP逐级奖励'):oldmd.index('## 2. 专属累充')]
    cum=oldmd[oldmd.index('## 2. 专属累充'):oldmd.index('## 3. 供币货架')]
    btable='\n'.join(f"|{name}|${best[name]['cash']/100:.2f}|{best[name]['main_coins']}＋{best[name]['flash_coins']}＋{best[name]['cum']}＋{best[name]['bp']}＋{best[name]['free']}|{best[name]['coins']:,}|Lv{best[name]['level']} / {'双BP' if best[name]['adv'] and best[name]['sup'] else '至尊BP' if best[name]['sup'] else '高级BP' if best[name]['adv'] else '免费轨'}|{'普通＋私密' if best[name]['coins']>=5500 else '普通' if best[name]['coins']>=3500 else '未到皮肤档'}|{best[name]['coins']*5.478445:,.2f}|" for name,b in budgets)
    lt='\n'.join(f"|{z['days']}天|${z['ordinary']['cash']/100:.2f}|${z['private']['cash']/100:.2f}|" for z in late)
    mat='\n'.join(f'|{label} / {n}耗币|{n*.108:.3f}|{n*.013453275:.4f}|{n*.027189975:.4f}|{n*.007799:.4f}|{n*5.478445:.4f}|' for label,n in [('旧普通',2500),('推荐普通',3500),('旧私密',4000),('推荐私密',5500)])
    align='\n'.join(f"|{g}耗币|${best[str(g)]['cash']/100:.2f}|{best[str(g)]['coins']}|" for g in [3400,3450,3500,5400,5500,5550,5600])
    st=[]
    for gate in ['3500','5500']:
        q=best[gate];st.append(f"|{gate}耗币|${q['cash']/100:.2f}|{q['main_coins']}|{q['flash_coins']}|{q['cum']}|{q['bp']}|7|{q['coins']}|")
    md=f'''# 星璃老虎机：保留直购、提高累计条件 v3

**本次用户已定方向：提高条件，不压低直购；抢购ROI高于主链。** 上一版80%直购币量及新增补钻方案全部作废，正式配置尚未执行过这项削减。BP、累充数值沿上一版已认可内容；新抢购优惠幅度与皮肤门槛如下推荐，未写游戏TSV。

## 先看本版改什么

|模块|本版方案|与上一稿区别|
|---|---|---|
|主链直购|保留25／50／100／250／500枚，原售价限购不变；高币档原限购2份|不再削到20／40／80／200／400；不新增“少币补钻”|
|末期抢购|建议30／120／600／600枚，对应$4.99／$19.99／$99.99／$99.99；12-05～06共六场|相对同价主链**多20%币**，每币现金约低16.67%；不拿减量后20枚作对比|
|BP|20级，$9.99/$19.99；三轨币10/44/160，全领224，首档1/满级1901|保留已认可数值；至尊不含高级，翻倍只影响后领免费|
|专属累充|10档2295枚，5000积分档单档240枚|保留已认可数值|
|普通皮5304403×1|建议累计2500→**3500耗币**，最低**$509.83**|靠提高累计条件守约$500价位|
|私密皮5304405×1|建议累计4000→**5500耗币**，最低**$789.84**|靠提高累计条件守约$800价位|
|中间阶段 / 榜资格|建议中间3000→4500；榜资格2500→3500|随普通皮条件对齐，奖励内容不借机重做|

3500/5500取整更易读，相对$500/$800偏差约+1.97%/-1.27%。如果希望现金更精确贴齐，可改3450/5550，最低$499.85/$799.82；两组都是供讨论推荐门槛，不会悄悄写进正式配置。

## 1. 为什么需要提高条件

BP和累充是额外供币，抢购又比主链更划算。若保留旧2500/4000耗币门槛，同一模型最低变为 **${best['2500']['cash']/100:.2f}/${best['4000']['cash']/100:.2f}**。本版保留玩家买到的币与优惠，只把拿皮肤所需的累计耗币门槛提高。

没有新增334500钻的“名义补偿”；那是旧削币案的产物，本版作废。礼包原来已有钻石和VIP保留，不能把它们也误删。

## 2. 抢购与主链逐档对比

|同价档|主链入场币3791001|抢购入场币3791001|币量增加|主链美元/枚|抢购美元/枚|
|---|---:|---:|---:|---:|---:|
|$4.99|25|30|20%|$0.1996|$0.1663|
|$19.99|100|120|20%|$0.1999|$0.1666|
|$99.99，抢购211246|500|600|20%|$0.2000|$0.1667|
|$99.99，抢购211248|500|600|20%|$0.2000|$0.1667|

按当前主池同标尺$0.70330736/耗币，$4.99主链的币对应期望$17.5827，抢购$21.0992；币项价值/售价约3.5236倍→4.2283倍。**这是入场币对应的主池期望ROI，提高20%；整礼包的钻石/VIP另加，完整活动ROI不由这个比值代替。** 其余礼包奖励数量本版沿当前，不拿整包“4.25”标签冒充已经精算的全活动ROI。

抢购有六场限购、有时段，主链常规供给仍能买。若玩家错过抢购，获取皮肤更贵，不能一边增加抢购优惠、一边仍把七天最省现金当所有人保证价。

## 3. 新门槛与最低现金

**时间条件要一起看：$509.83/$789.84是参加12-05～06末期抢购的最低路线。完全不参加抢购、只靠主链＋BP＋累充＋七日免费，最低为${no_flash['ordinary']['cash']/100:.2f}/${no_flash['private']['cash']/100:.2f}。** 抢购更甜带来晚期集中采购倾向，不能把最低价宣传成第一天仅主链也能拿到的价位。

表中全部实付包含实际买的BP；模型会选最省组合，新抢购比高级BP的纯币收益更高，因此最低路线往往只买至尊BP$19.99，高级BP的其它养成物单列，不能强迫算法买双轨。

|目标累计门槛|实际付费|主链币|抢购币|累充币|BP币含免费轨|每日币|可耗币|
|---|---:|---:|---:|---:|---:|---:|---:|
{chr(10).join(st)}

既有预购75枚不是新现金免费发；若已持有，当前阶段边际最低分别${preowned['ordinary']['cash']/100:.2f}/${preowned['private']['cash']/100:.2f}，此前获得预购资产的付费不计在这个边际价里。

|可选累计门槛|最低现金|可耗币|
|---|---:|---:|
{align}

推荐3500/5500；如更看重精准500/800，可选3450/5550。中间4500与榜资格3500也属于本次建议。当前实际9个阶段任务为25/125/250/500/1000/2000/2500/3000/4000：仅建议最后三档变3500/4500/5500，前六档奖励/门槛不变；界面不能继续硬写“7档”或旧2500/4000，须按真实配置节点承接。

## 4. BP与累充完整内容（保留上一版）

{bp}
{cum}

## 5. 各R级路径（主链和抢购分开计币）

来源拆分依次为主链＋抢购＋累充＋BP＋每日。沿用17款白名单，不含老虎机拜访；不是主链和抢购统一用一个积分兑币比例。

|预算代表|实际实付|各来源入场币3791001|总耗币|BP路径|皮肤|主池勋章3791002期望|
|---|---:|---|---:|---|---|---:|
{btable}

约$500预算差38枚未到3500，需小额追加；约$800预算达到5500。高级BP在纯币最省路径未必优先，但传奇技能书、信物等非币实物沿福箱，不能据“不是纯币最优”说它没有价值。

## 6. 单抽成本与返还

主链纯锚仍约$0.20/币；抢购纯币成本约$0.1667/币。BP、累充均是同预算额外来源，不能从现金里漏掉BP，也不能把累充返币当第二笔付费。模型JSON保留约$500/$800/$2000下“带累充”“带双BP＋累充”的实际现金和币量；其中不含每日7枚和预购。主池期望返还仍$0.70330736/耗币，福箱对标$0.77939358/钥匙；概率、两种宝箱内容和兑换单价均不变。

## 7. 提高累计条件带来的真实投放增加

提高拿皮条件会多抽，投放不能当作没有变化。普通2500→3500，主池养成多40%；私密4000→5500，多37.5%。以下是固定耗币门槛下主池展开后实物均值，不重复算箱本体，不含BP/阶段/商店/榜奖：

|固定耗币路径|同舟共济55015|传奇技能书19003|万能传奇信物52003|1h加速11004|勋章3791002|
|---|---:|---:|---:|---:|---:|
{mat}

七天主链最多9975币，抢购8100，每日7，BP全领224，累充2295，总新供币20601；含既有预购75为20676。新供币全部耗完主池期望勋章{20601*5.478445:,.2f}，不是实际期末余额。主池勋章极端结果独立上界含阶段180与每日175为{20676*40+355:,}分钟回收量；不能和其它道具极值合成同一玩家同时拿满。

兑换21档是20有限＋1无限；全有限152498，五卡全满级者有限120848，已核养成材料68848，核心信物/书/装备箱43600。约$2000最省供币路线主池勋章{best['超R']['coins']*5.478445:,.2f}，买满主池{best['货架买满']['coins']*5.478445:,.2f}；大R/超R会超过核心实用容量，需要外显、互动道具、返场卡和不限次加速承接。库存满卡/已有外显者实际需求会更少；“能花完币”不等于愿意继续花钱。

## 8. 七天/晚入场

11-30～12-06，抢购末两天各三场；同服同结束秒原则保留。下表均以在12-06结束前连续参与、覆盖能参加的末期抢购计：

|剩余参与天数|3500普通皮最低|5500私密皮最低|
|---|---:|---:|
{lt}

## 9. 配置与验证状态

当前正式配置分支仍eec0f714928，尚无任何80%削币或新补钻落表；本次只出修正版数值。下一步按用户确认的抢购幅度和皮肤门槛落最新WT：BP/累充采用已认可版，抢购四组加币；阶段最后三档、RankCondition与相关规则文案同步。不能把旧A草案整表覆盖当前新养成箱、回收和展示视频。

程序待办保留：BuyLv=0须服务端真拒绝；实际成功耗币/失败返还/退款/回收记分；子AO与主AO同服同秒结束；未领邮件按自身映射转换；预购D14采集入口。两新AO需独立iGame单，资源、GUI和运行均未验。完整活动ROI仍缺未知物品价值/实际需求，不能宣称全部数值验收或发布放行。

## 10. 本轮决策变化

用户已定：**不压低直购，通过提高累计条件对齐价位；抢购要比主链划算。** BP/累充数字此前已认可。当前待过的具体建议只剩抢购多20%币、皮肤3500/5500（或精确价3450/5550）、中间4500和榜资格3500。旧v2的主链/抢购80%及新增334500钻方案明确作废，不能用旧页直接落表。

复算工具：tools/slot_bp_flash_threshold_v3.py；主链与抢购二维付费状态共{len(paid['paid_cash']):,}组，保存每条最低皮肤路线的主链前缀、抢购SKU/场次和现金对账。只生成本目录报告和JSON，无游戏配置或环境写入。
'''
    review=D/'独立复查摘要.md'
    if review.exists():md+='\n'+review.read_text(encoding='utf-8')
    (D/'数值方案_v3.md').write_text(md,encoding='utf-8')
    css='body{max-width:1440px;margin:auto;padding:40px 32px 100px;background:#f5f1e8;color:#23313a;font:17px/1.7 "Microsoft YaHei",sans-serif}h1{font-size:32px;color:#153b49;border-bottom:5px solid #bd8c42;padding-bottom:18px}h2{font-size:25px;margin-top:45px;color:#153b49}table{border-collapse:collapse;width:100%;margin:20px 0;background:#fffdf8}th,td{border:1px solid #dcd3c2;padding:12px 14px;text-align:left;vertical-align:top}th{background:#153b49;color:white}tr:nth-child(even){background:#f0eadf}strong{color:#8c3717}@media(max-width:1000px){table{display:block;overflow:auto}body{padding:20px 14px}}'
    (D/'数值方案_v3.html').write_text('<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>老虎机·保留直购提高条件 v3</title><style>'+css+'</style><body>'+markdown.markdown(md,extensions=['tables'])+'</body></html>',encoding='utf-8')
    print(json.dumps({'report':str(D/'数值方案_v3.html'),'recommended':{g:best[g] for g in ['3500','5500']},'exact_alternative':{g:best[g] for g in ['3450','5550']}},ensure_ascii=False))
    return data

if __name__=='__main__':run()
