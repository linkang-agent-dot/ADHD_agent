"""17:54当前稿：照抄商店、原新投放表、独立验证与未齐组合，不渲染旧A/B。"""
from pathlib import Path
import json,hashlib,html
import markdown
from bs4 import BeautifulSoup

ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'收口_20261109/同店同币反推_1754'

def table(head,rows):return '\n'.join(['| '+' | '.join(head)+' |','| '+' | '.join(['---']*len(head))+' |']+['| '+' | '.join(str(x).replace('|','／') for x in r)+' |' for r in rows])+'\n\n'

def report(d):
    p=d['proposal'];cases=d['cases'];parts=[]
    def add(key,label,title,body):parts.append({'key':key,'label':label,'md':'## '+title+'\n\n'+body})
    b='**方向已定：1鱼币＝1兑换勋章，先锁商店，再调币投放。具体投放参数及钓鱼专属同类价仍是待评审数值，未写TSV。**旧独立调价A/B、0.03264鱼币标尺和旧兑换美元表全部转历史，不与本版混用。\n\n'
    b+=table(['统一对象','本稿','来源/单位'],[['兑换币参考美元','$0.048/鱼币＝$0.048/勋章','25币换1神秘金属，600钻/个，500钻/美元；整份兑换且限100'],['基础商店','16档','福箱1357的15档，完整复制道具/数量/价/限购；再抄老虎机3791016的1币/分钟不限购'],['钓鱼专属','另3档','纪念卡150/300币同类档，新互动10000币同类档；卡总10，互动限1'],['鱼饵/入场物','不是兑换币','福箱钥匙1242、老虎机入场币3791001、鱼饵9201070不能与勋章/鱼币数量混乘'],['一期窗口','钓鱼7日；福箱10日','本版对齐一期期末币体验；不是每日免费强度完全相同']])
    b+='### 照抄后的商店表\n\n'
    b+=table(['来源行','道具/显示名','每份数量','鱼币价（同勋章）','整期限购','变化依据'],[[z['source'],z['name']+'（'+z['item']+'）',z['quantity'],z['price'],'不限购' if z['limit']==0 else z['limit'],'福箱原值逐格复制' if z['source']!='slot3791016' else '老虎机现行分钟兜底'] for z in d['shop_base']]+[['钓鱼专属',z['name'],z['quantity'],z['price'],z['limit'],z['basis']] for z in d['shop_specific']])
    b+=f"基础有限池120848币，加钓鱼卡2550及互动10000，共**{d['finite_depth']:,}币**，另有1币/分钟无限兜底。信物仍是100币限5＋200币限100；木板仍1000个/1币限9999——9999次数本身不是错，原来错在每份给16666个。原两个10万币、龙骸、小时加速双档与重复大份材料全部由上述模板替换。\n\n"
    b+='卡320/800改为150/300，沿老虎机同类返场卡价，不把不同卡说成同一属性；总限3＋7不变。新互动2800改10000，同类参照万能互动信物但不是同功能；使用前置/正式ID由内容窗确定。基础15档含福箱原头像框与万能互动信物，均照原道具ID列出；最高鱼竿赠送阿米娜皮肤仍保留，不将其替换成商店同款。\n\n'
    add('shop','照抄后的商店','同店同币与16＋3货架',b)
    b='本表是一期末**指定代表路径**的投放校准，不是“任何同价包、任何购买顺序都完全一样”。福箱本身有累充/阶段跳档；静态礼包赠币无法保证所有组合一致。低价单包偏差在末页完整列出，不能据四条路径接近就交98全量落地。\n\n'
    b+=table(['模块/字段','原值（上一体验稿）','新值提案','依据/实施边界'],[
        ['普通鱼Point→鱼币','Point全额发币；2/4/10/50 Point',f"Point保持；每10 Point兑1鱼币（{p['point_to_coin_bps']}bps），跨批累计余数",'降低常规币；保留每种鱼价值比。新兑换余数规则需98承接，TARGET_SCORE现行是计分开关，不能当倍率字段'],
        ['三目标各档','稀有68、史诗135、传说270/轮','各档基础1＋1＋1，集齐另3；整轮6','三条基础合3、大奖3，50/50；本轮品质只影响目标池/等待，不再放大币预算'],
        ['鱼竿倍率','游戏获得币/积分×1.2/1.6/2','保持；只取最高，乘一次','普通/基础/集齐各自保留余数；完整循环期望50/50，期末残轮不保证累计比正好50/50'],
        ['BP免费线','50饵＋10小时加速，无鱼币',f"原饵/加速不变；新增{p['free_bp_total_coin']}鱼币分20级",'免费任务按实际等级领取，不第1天预领整期币；原有XP规则不变'],
        ['BP付费线','9.99美元，275饵＋5辅助，无鱼币','原鱼饵/辅助不变；追加鱼币见下礼包表','付费币只发一次，不再同时按BP每级重复记一份'],
        ['图鉴阶段','10档到28种，6卡＋30通用信物；无直接鱼币','原卡/信物暂保留；新增币见下表','首返鱼饵已经进入真实钓鱼数量，不能再折一份币重复累计；30信物属额外实物另账，不称全活动ROI已对齐'],
        ['每日补给/任务','每日2饵、任务XP','不增加直接鱼币','已通过供饵/XP→BP进入模型，避免再加一层免费币'],
        ['六档成就包/存罐/竿/补给','赠饵/辅助与原实物；无鱼币','原内容不变，新增鱼币见下20包表','既有入口追加投放，不新建付费/领奖入口；同价补给赠币一致'],
        ['累计积分','游戏鱼币同额计分，兑换不扣分','保留；新增渠道币计榜的承接需98核定','不能只加背包币就宣称排行榜已同步。这里不改98代码'],
        ['回收','未用饵1钻（R2100）；鱼无回收；鱼币→阅历1','保持原已定规则','复制分钟即时兑换不会让同一余额再回收一次；分钟兜底与期末阅历回收是玩家互斥选择']])
    b+='### BP免费线逐级新增币\n\n'+table(['等级','本档新增鱼币','累计鱼币'],[[i+1,v,sum(p['free_bp_by_level'][:i+1])] for i,v in enumerate(p['free_bp_by_level'])])
    stages=[2,4,6,8,12,16,20,22,24,28];stagecoins=dict(zip(p['collection_gates'],p['collection_coin']))
    b+='### 图鉴币：已有10档内投放\n\n'+table(['收集鱼种','原直接币','新直接币'],[[g,0,stagecoins.get(g,0)] for g in stages])
    b+='### 礼包/成就/BP/存罐追加币\n\n'+table(['礼包ID/渠道','实付USD','原赠饵/辅助','原鱼币→新鱼币','依据/覆盖'],[[z['sku']+'/'+z['name'],f"${z['cents']/100:.2f}",str(z['bait'])+'/'+str(z['assist']),'0 → '+str(z['new_coin']),'四代表与中档策略拟合后取整；同价补给共享给量' if z['train_observed'] else '高门槛未实际购买到；仅首档边际先验，未验证'] for z in p['pack_coin']])
    b+='三目标白话：每轮3种不重复目标；钓到自动打勾，每种一批只算一次。海蚌给1币、海星给1币、鲭鱼给基础1＋集齐3＝4币，整轮6；最高竿分别2、2、8，整轮12。普通鱼按Point累计换币，推进目标的一条不再重复出售；一批最多完成一轮，新目标下一批起算。\n\n'
    b+='**这不是只有改Reward整数就能实现的稿。**Point兑币余数、按来源一次计倍率/计积分，以及图鉴新增币需98核对真实规则与事务；具体参数获批后再落字段和端到端验证。\n\n'
    add('emission','投放原值→新值','鱼币投放调整表',b)
    b='### 一期总表与每美元验证\n\n均按100%成功、任务做满、按实际领取解锁；免费只比期末总币，无付费分母。福箱10天，钓鱼7天。参考福箱含每日主链、BP可选付费/免费满轨、真实白名单累充和开箱阶段，不能只看单抽。\n\n'
    b+=table(['路径','钓鱼实付/期末币','福箱同预算实际实付/勋章','钓鱼币/美元','福箱勋章/美元','每美元差异','鱼数/集齐轮'],[[z['label'],f"${z['cash']:.2f} / {z['coin']:.2f}",f"${z['reference']['cash']:.2f} / {z['reference']['medals']:.2f}",'免费' if z['coins_per_usd'] is None else f"{z['coins_per_usd']:.3f}",'免费' if z['reference_coins_per_usd'] is None else f"{z['reference_coins_per_usd']:.3f}",f"期末总币{z['same_budget_coin_ratio']-1:+.2%}" if z['per_usd_ratio'] is None else f"{z['per_usd_ratio']-1:+.2%}",f"{z['fish']:.1f} / {z['rounds']:.2f}"] for z in cases.values()])
    b+='### 免费先扣，再看付费增量\n\n'+table(['路径','钓鱼：扣免费后新增币/美元','福箱：扣免费后新增勋章/美元'],[[z['label'],f"{z['increment_coins_per_usd']:.3f}",f"{(z['reference']['medals']-cases['free']['reference']['medals'])/z['reference']['cash']:.3f}"] for k,z in cases.items() if k!='free'])
    b+='### 钓鱼币来源合计\n\n'+table(['路径','普通','基础','集齐','免费BP','付费礼包/BP/成就','图鉴币','总币'],[[z['label']]+[f"{z[k]:.2f}" for k in ['ordinary','base','complete','bp_free_coin','pack_bp_paid_achievement_coin','collection_coin','coin']] for z in cases.values()])
    b+='### 买法与可兑换档位\n\n'
    for key,z in cases.items():
        buys='；'.join(f"{q['sku']} {q['name']}×{n:g}" for q,n in zip(p['pack_coin'],z['purchases']) if n>0) or '仅免费来源'
        mean=int(z['coin']);book=min(300,mean//20);metal=min(100,mean//25);promo=min(5,mean//100);regular=min(100,max(0,mean-promo*100)//200)
        b+=f"**{z['label']}：**{buys}。{'手动单条' if z['policy'][1]==0 else '按当前鱼竿1/5/10/50分批'}。平均币预算独立选择可买{book}本技能书，或{metal}个金属，或{promo+regular}个通用信物；这些互斥选择不能相加。卡优先的商店卡P10/P50/P90＝{z['exchange']['card_p10_p50_p90']}；买卡后再兑新互动概率{z['exchange']['interaction_after_cards_rate']:.1%}。卡满级者停售，示例不假设已有库存满级。\n\n"
    b+='### 福箱参考来源拆分（可复算）\n\n'+table(['路径','主链钥匙','BP钥匙','白名单积分/累充钥匙','实际开箱','主池勋章','阶段勋章','包内勋章'],[[z['label'],z['reference']['main_keys'],z['reference']['bp_keys'],str(z['reference']['recharge_score'])+'/'+str(z['reference']['recharge_keys']),z['reference']['opens'],f"{z['reference']['pool_medals']:.3f}",z['reference']['stage_medals'],z['reference']['pack_medals']] for z in cases.values()])
    b+='福箱BP来源为参考稿固定114838bf的免费7/高级35/至尊128钥匙；BP130114/130115也在629白名单，已把100/200积分计入。不是当前另一开发WT的旧58至尊值。实际参考消费可能比预算少几分，表内按各自实际现金算每美元，不拿预算冒充实付。\n\n'
    b+='老虎机主池5.478445勋章/入场币、当前首档25币/$4.99，福箱主池4.249964勋章/钥匙、首档付费20＋后置免费5钥匙/$4.99；主链每美元分别约27.45/21.29勋章，源发行量本来不同。此版以福箱完整来源为主，不可能同时与两种不同发行率严格相等；老虎机仅作同价商店与发行上沿参考。\n\n'
    add('paths','四条路径对齐','同预算与同实付的期望投放验证',b)
    b='### 本轮验证范围\n\n'
    b+=f"先以{d['train_players_per_fixed_case']}人/指定路径、另102策略×128样本及20个单渠道观察设计数值；冻结给量及候选后，使用独立seed {d['validation_seed']}的每路{d['players_per_case']}人验证。新验证样本没有进入系数拟合。所谓最优只是在声明候选内选一期币最多，不是全部玩法/时间成本的全局最优。\n\n"
    b+='### 仍未闭合的购买组合：不掩盖\n\n四条代表路径接近，不代表各包单买也一致。下表来自训练诊断，尚不能当全路径独立验证；不足福箱$4.99首档的价格，本来没有同实付合法购买，另用首档边际供币先验，不把参考0实付说成相同每美元。\n\n'
    outliers=[z for z in d['diagnostics'] if z['cash']>=4.99 and abs(z['ratio']-1)>.1]
    b+=table(['观察编号','钓鱼实付','币期望','福箱参考币','相对差','状态'],[[z['i'],f"${z['cash']:.2f}",f"{z['coin']:.2f}",f"{z['ref_coin']:.2f}",f"{z['ratio']-1:+.1%}",'未齐；不作为正式投放依据'] for z in outliers])
    b+='要保证每个单包和每种购买顺序都与福箱相同，须进一步复制/统一累充和阶段返币规则，而不只改静态礼包Reward；这会改变付费机制，当前未擅自加入。已向用户提出“代表路径先校准”与“累计实付规则全路径对齐”的选择。本稿先按代表路径评审，以上组合保留未收口标记，不能交98当全量正式配置。\n\n'
    b+='### 使用鱼饵与既定回收面值\n\n只比较用饵产生的游戏币＋图鉴币，不把购买即到账的礼包币或不靠钓鱼也能做任务取得的BP币重复加进来。已定未用饵回收1钻＝$0.002/饵；旧200钻终值作废。\n\n'
    b+=table(['路径','整期每用1饵均摊的游戏/图鉴币价值（非下一饵边际）','不用该饵的回收面值'],[[z['label'],f"${(z['game_coin']+z['collection_coin'])*d['coin_usd']/z['fish']:.5f}",'$0.002'] for z in cases.values()])
    b+='这些整期币值均摊数不代表给定状态再钓1饵的边际收益；旧“低于200钻回收”的比较结论作废；图鉴临门一饵可能触发570币，不能把均摊数用于所有状态。图鉴信物/卡、玩法体验和皮肤等效用仍另账，因此不能据此断言完整玩法一定不值得钓。要判整体体验必须连这些实物与回收一起核；本稿不暗改已定回收，也不把“币数已对齐”说成完整收益已对齐。\n\n'
    b+='### 保留的已定规则与未决\n\n鱼竿仍35/45/60%判定区、1.2/1.6/2币分倍率、重量下限+3/9/15%；手动最多5/10/10、最高跳过动画min(余饵,50)，最高权益不叠加，单档买后不能全购。最高竿/全购只附一份皮肤，GuildGift仍空。纪念卡总供给成就6＋图鉴6＋商店10，满级20后禁兑，不扩大为库存足够即禁兑。\n\n'
    b+='图鉴原30通用信物、礼包钻石/VIP、卡/外观、榜奖仍是额外资产，**本版只对齐兑换币，不宣称整活动材料总ROI或全渠道投放已通过**。互动ID/效果/使用前置、同窗其他活动叠加、真实超R供需、小游戏成功率均未实测。用户认可方向不等于全部整数给量获批；源表、代码、导表、运行、发布均未修改或放行。\n\n'
    b+='参考固定版本：福箱源114838bf，含Item实际名称的12份TSV与原git字节绑定；基础16中第16是另一当前老虎机3791016兜底。来源清单、训练/独立验证参数、原始轨迹总账在同店同币反推_1754；旧17:18至17:53稿仅历史。\n\n'
    add('scope','边界/未齐组合','验收边界与待用户决定',b)
    return parts

def main():
    active=ROOT/'收口_20261109/ACTIVE_NUMERIC_POLICY.json'
    if active.exists() and json.loads(active.read_text(encoding='utf-8')).get('revision')=='BASIS_1846':
        if json.loads(active.read_text(encoding='utf-8')).get('emission_budget_candidate'):
            from render_fishing_emission_budget_20261110 import main as render_current
            return render_current()
        if json.loads(active.read_text(encoding='utf-8')).get('daily_clone_proposal_pending'):
            from render_fishing_daily_clone_20261110 import main as render_current
            return render_current()
        if json.loads(active.read_text(encoding='utf-8')).get('daily_proposal_pending'):
            from render_fishing_with_daily_20261109 import main as render_current
            return render_current()
        if json.loads(active.read_text(encoding='utf-8')).get('puzzle_proposal_pending'):
            from render_fishing_with_puzzle_20261109 import main as render_current
            return render_current()
        from render_fishing_basis_20261109 import main as render_current
        return render_current()
    if active.exists() and json.loads(active.read_text(encoding='utf-8')).get('revision')=='BP_1815':
        from render_bp_paths_20261109 import main as render_current
        return render_current()
    d=json.loads((OUT/'对齐模型.json').read_text(encoding='utf-8'));parts=report(d)
    md='# 钓鱼数值｜同店同币，反推投放（17:54当前稿）\n\n'+ '\n\n'.join(x['md'] for x in parts)
    (ROOT/'正式值_给98_20261109.md').write_text(md,encoding='utf-8');(OUT/'同店同币_审稿.md').write_text(md,encoding='utf-8')
    tabs=''.join(f'<button role="tab" id="tab-{z["key"]}" aria-controls="panel-{z["key"]}">{z["label"]}</button>' for z in parts);panels=[]
    for z in parts:
        soup=BeautifulSoup(markdown.markdown(z['md'],extensions=['tables']),'html.parser')
        for t in soup.find_all('table'):t.wrap(soup.new_tag('div',attrs={'class':'table-wrap'}))
        panels.append(f'<article role="tabpanel" id="panel-{z["key"]}" aria-labelledby="tab-{z["key"]}">'+str(soup)+'</article>')
    css='body{margin:0;background:#f4f1e9;color:#183047;font:16px/1.85 "Microsoft YaHei",sans-serif}header,main{max-width:1400px;margin:0 auto;padding:32px}header{padding-top:48px}h1{font:42px/1.3 serif}h2{font:30px/1.5 serif}h3,strong{color:#805e25}article{background:#fffdf8;border:1px solid #ded5c6;padding:28px}nav{position:sticky;top:0;background:#f4f1e9;padding:10px 0;display:flex;gap:8px;overflow:auto}button{cursor:pointer;background:transparent;border:0;padding:14px;color:#183047;white-space:nowrap;font:inherit}button[aria-selected=true]{background:#183047;color:white}.table-wrap{overflow:auto;margin:24px 0}table{border-collapse:collapse;min-width:1100px;width:100%;font-size:14px}td,th{padding:12px;border:1px solid #ded5c6;vertical-align:top}th{background:#e9e3d6}tr:nth-child(even){background:#f8f5ef}[hidden]{display:none!important}@media(max-width:600px){header,main{padding:12px}article{padding:18px}h1{font-size:30px}}@media print{nav,header button{display:none}article[hidden]{display:block!important}article{break-before:page}table{min-width:0;font-size:10px}td,th{padding:4px}}'
    js="const tabs=[...document.querySelectorAll('[role=tab]')],panels=[...document.querySelectorAll('[role=tabpanel]')];function show(i){tabs.forEach((t,j)=>{t.setAttribute('aria-selected',String(i===j));t.tabIndex=i===j?0:-1;panels[j].hidden=i!==j;});}function route(){let i=tabs.findIndex(t=>t.id==='tab-'+location.hash.slice(1));show(i<0?0:i);}tabs.forEach((t,i)=>{t.onclick=()=>{show(i);history.replaceState(null,'','#'+t.id.slice(4));};t.onkeydown=e=>{let n=i;if(e.key==='ArrowRight')n=(i+1)%tabs.length;else if(e.key==='ArrowLeft')n=(i+tabs.length-1)%tabs.length;else if(e.key==='Home')n=0;else if(e.key==='End')n=tabs.length-1;else return;e.preventDefault();tabs[n].click();tabs[n].focus();};});route();addEventListener('hashchange',route);"
    embedded=json.dumps(d,ensure_ascii=False).replace('</',r'<\/')
    doc='<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>钓鱼同店同币数值稿</title><style>'+css+'</style><header><h1>钓鱼同店同币<br>先锁商店，再反推投放</h1><p>1鱼币＝1勋章 · 16基础＋3专属 · 代表路径校准稿，仍有未齐组合</p><p>本版覆盖旧A/B。未改TSV或98代码；用户评审后才实施。</p></header><main><nav role="tablist">'+tabs+'</nav>'+''.join(panels)+'</main><script id="copy-medal-model" type="application/json">'+embedded+'</script><script>'+js+'</script></html>'
    target=ROOT/'正式值_给98_20261109.html';target.write_text(doc,encoding='utf-8');(OUT/'同店同币_审稿.html').write_text(doc,encoding='utf-8')
    meta={'html_sha256':hashlib.sha256(target.read_bytes()).hexdigest(),'model_sha256':hashlib.sha256((OUT/'对齐模型.json').read_bytes()).hexdigest(),'panels':[z['key'] for z in parts]}
    (OUT/'生成记录.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(meta,ensure_ascii=False))

if __name__=='__main__':main()
