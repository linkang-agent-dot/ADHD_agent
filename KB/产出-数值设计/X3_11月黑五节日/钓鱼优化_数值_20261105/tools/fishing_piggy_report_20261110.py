"""Integrate proposal into canonical report; never alter frozen emission models."""
from pathlib import Path
import json,hashlib,markdown
from bs4 import BeautifulSoup
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'收口_20261109/存钱罐_大富翁对齐_2037'
def table(head,rows):return '| '+' | '.join(head)+' |\n| '+' | '.join(['---']*len(head))+' |\n'+'\n'.join('| '+' | '.join(map(str,r))+' |' for r in rows)+'\n\n'
def report(d):
 ts=d['tiers'];c=d['cohorts'];labels={'free':'免费：只用免费来源','small':'小额：BP＋最低竿','medium':'中额：BP＋逐档选购','large':'大额：BP＋全购竿＋补给'}
 b='## 存钱罐：参考万圣大富翁三档复购模型（20:37提案）\n\n'
 b+='**先看结论：保留大富翁$19.99／$49.99／$99.99三档、共享进度、各档每日限1和买后跨UTC0清进度。钓鱼建议消耗60／120／180鱼饵解锁。**115／288／573奖励鱼饵仅是沿用旧报告“罗盘$1”面值时的情景候选，钻石和VIP复制源；罗盘净单价未核定，不能把该数量或约4.25倍ROI当成最终等价结论。\n\n'
 b+='**体验风险已经算出来：新最低价高于小额路径的全部预算，免费能攒满低档、$14.98小额能攒满三档，但都买不了；同预算允许购买新罐，与不买罐相比，中大额钓鱼次数还可能减少。**因此本稿完成的是对照、候选和风险测算，不把三档新罐宣称为“已增活跃”或可直接进MR的最终方案。是否保留旧低额首购入口，需要和三档方案一并评审；本次模拟严格替换，没有私自叠加旧罐。\n\n'
 b+='### 1. 从最近一期配置追到实际规则\n\n'
 b+=table(['环节','大富翁现役源','钓鱼现有／本次建议'],[
 ['活动链','万圣AO102811～102814，ActvType28 → ActvVoyage2811～2814 → Pack280002/280004/280005','沿钓鱼既有主活动，不新增伪ActvType；改钓鱼存罐绑定和进度模型'],
 ['存什么','累计掷出6的次数，不存罗盘余额、行走步数或奖励产出','改存实际成功结算消耗的鱼饵数；每消耗1饵＋1，×5/×10/×50分别＋5/10/50'],
 ['怎么积累','每个随机罗盘独立1～6均匀；指定罗盘选6也＋1，不能把一批当1次','普通随机玩法平均6罗盘出1次6 → 10/20/30次对应期望60/120/180饵；确定门槛移除了掷骰波动，不是概率分布完全相同'],
 ['何时开罐','达到各自门槛就可选该档；不要求先买低档','累计到60可买低档、到120可买中档、到180可买高档；解锁不等于自动购买'],
 ['买完与跨日','同日购买不扣共享进度；每档独立Group，ColdTime24h，UTC0日刷；买过任一档后下一UTC0清进度一次，不买则跨日保留','完整照搬此规则；买后返回的鱼饵再钓也计进度，次日按同样规则重攒'],
 ['原钓鱼罐','不使用Gift/PiggyBank通用资源罐系统','80583a2：每鱼＋2分、40分封顶＝20条解锁；Pack4903076 $2.99，50饵＋1503钻＋100VIP点数道具×15、一期限1；本案用三档候选替换']])
 b+='配置源快照：`'+d['source_branch']+'`。客户端和服务端仍需共同接入；不能把Pack的24h冷却单独改了就认为钓鱼共享进度和UTC0重置已经成立。源服务端 `ActivityMeta.Voyage.cs` 的NormalizeVoyagePiggyBank、OnVoyagePiggyPackBought、OnStartActivityVoyageReq可核此链；钓鱼现值见Catch.cs累计piggyScore和Bindings.cs门槛。\n\n'
 b+='历史回归来源：`'+d['source_regression']['memory']+'`，接管摘要记录2026-07-27用户Editor实测“买→切档→跨天清零→重攒→复购”闭环。**它是已验证的大富翁机制先例，不是本次钓鱼运行验收。**该记录同时说明中高档原为等比占位；本轮万圣配置仍沿用45/113/225，故只把它当现役参照，不冒称重新审定的行业标尺。\n\n'
 b+='### 2. 逐档内容、价格与ROI对照\n\n'
 b+='统一币价仍为**1鱼币＝1兑换勋章＝$0.048**，钻石按500钻/$。大富翁既有报告工具沿用1057＝500钻＝$1，但本轮反查发现其引用的13017～13020均为混合包，**不是纯罗盘售价锚**：13017为$4.99含5罗盘＋2500钻＋2022道具25个；13018为$19.99含20罗盘＋10000钻＋2022道具100个；中高档同样混钻/VIP。官方完整价值摘录中1057仍为空，故$1只能作为历史面值情景，不据此核定净单价。\n\n'
 b+='2022的显示名是“100 VIP点数”，50/125/250是**道具个数**，对应5000/12500/25000VIP点；旧工具沿用每个200钻＝$0.40，亦无纯直购锚。令罗盘面值为V美元、每件2022为U美元，则源同档ROI＝〔罗盘数×V＋钻石数/500＋2022件数×U〕÷实付。两边复制相同钻/VIP后，等价鱼饵数＝源罗盘数×V÷基础表单饵EV；这条相对式不依赖U，但仍依赖未核定的V。\n\n'
 b+=table(['只作敏感性、非新定价：V','对应低/中/高档奖励饵（最高竿）','源低/中/高面值ROI（U暂沿.4）'],[[f'${v:.2f}', '/'.join(str(round(t['source_compass']*v/d['basis_bait_ev_usd']['跳过动画竿'])) for t in ts),'/'.join(f"{(t['source_compass']*v+t['gem']/500+t['vip100_item']*.4)/t['price']:.4f}×" for t in ts)] for v in [.2,.5,1]])
 b+='钓鱼鱼饵不另造单价：直接引用基础表4满级稳态，免费竿每饵$'+f"{d['basis_bait_ev_usd']['免费竿']:.8f}"+'，已定最高竿每饵$'+f"{d['basis_bait_ev_usd']['跳过动画竿']:.8f}"+'（现配置三目标，不含首获返饵/BP/拼图）。候选鱼饵数＝四舍五入〔源罗盘数×$1÷最高竿单饵EV〕；用最高竿校准，避免免费竿校准后最高竿超投。\n\n'
 b+=table(['档','积累门槛：源→钓鱼','实付','源内容','钓鱼候选内容','源面值ROI','钓鱼稳态估算ROI：免费/×5/×10/最高'],[[i+1,f"掷6×{[10,20,30][i]} → {t['gate_bait']}饵",f"${t['price']:.2f}",f"{t['source_compass']}罗盘＋{t['gem']}钻＋100VIP道具×{t['vip100_item']}",f"{t['bait']}鱼饵＋{t['gem']}钻＋100VIP道具×{t['vip100_item']}",f"{t['source_roi']:.4f}×",'/'.join(f'{x:.4f}×' for x in t['roi_by_rod'].values())] for i,t in enumerate(ts)])
 b+='仅在V=$1、U=$0.40历史面值情景下：低档源价值＝45×$1＋10000/500＋50×$0.40＝$85；ROI＝85/19.99＝4.2521×。钓鱼最高竿＝〔115×$0.39238944＋$20＋$20〕/19.99＝4.2584×，取整相差+0.15%；三档情景差均小于0.2%。免费竿约3.47～3.48×，比该情景源低约18%；不能宣称所有鱼竿或实际完整ROI已对齐。\n\n'
 b+=table(['档','鱼饵毛成本USD/饵','兑换币等价值：免费→最高（稳态）','币价值USD：免费→最高'],[[i+1,f"${t['gross_bait_cost']:.6f}",f"{t['coin_ev_by_rod']['免费竿']:.2f}→{t['coin_ev_by_rod']['跳过动画竿']:.2f}",f"${t['coin_ev_by_rod']['免费竿']*.048:.2f}→${t['coin_ev_by_rod']['跳过动画竿']*.048:.2f}"] for i,t in enumerate(ts)])
 b+='此处ROI是**源入口道具面值与鱼饵满级兑现值的设计对照**，不是两边整活动的现金返还率；鱼饵毛成本包含整包钻/VIP，也不是剥离后的净价。首获返饵、等级、批量目标截断、三目标50/50改版、未选的1%换币、每日加饵和拼图都会改变实际总ROI。因此不能把表4现配置稳态直接冒充新50/50路径的收益；最终奖励仍须在统一发币方案确定后重算，不为填满本表再造一套币价。\n\n'
 b+='### 3. 一期能攒满几档，实际会买几次\n\n'
 b+=d['simulation_scope']+'。免费只用每日、免费BP、首次图鉴返饵；小额限买BP＋最低竿；中额逐档选购；大额全购竿＋按饵毛成本选补给。中大额是明确的模拟购买策略，不是实服R级分布，也不是全局最优证明。BP总价只计一次，按达到的级数领付费线。\n\n'
 b+=table(['路径／预算上限','实际花费：不买新罐→允许新罐','钓鱼条数：不买→允许','不买罐时攒满60/120/180的概率','允许购买后最高进度对应的期望解锁档数（最多3）','实际购买次数：低/中/高','其中存罐花费／发饵'],[[labels[k]+f" / ${c[k+'_with']['cap']:.2f}",f"${c[k+'_control']['cash']:.2f}→${c[k+'_with']['cash']:.2f}",f"{c[k+'_control']['fish']:.2f}→{c[k+'_with']['fish']:.2f}",'/'.join(f'{x:.1%}' for x in c[k+'_control']['reach_probability']),f"{c[k+'_with']['eligible_tiers']:.3f}",'/'.join(f'{x:.3f}' for x in c[k+'_with']['purchases']),f"${c[k+'_with']['piggy_cash']:.2f}／{c[k+'_with']['piggy_bait']:.2f}饵"] for k in labels])
 b+='“不买时攒满”按整期进度不清、每人是否触达各阈值统计；不是每60饵自动领一份。购买次数按真实逐批结算、预算、当日限购、买后跨日重置重放，既不使用平均鱼数先取整，也不忽略新罐返饵继续钓。每天实际消费才计进度；库存和第一次图鉴奖励到账都不直接加进度。\n\n'
 b+=table(['天','免费消耗饵／累积进度','小额消耗饵／累积进度','中额消耗饵／当日末共享进度','大额消耗饵／当日末共享进度'],[[day+1]+[f"{c[k+'_with']['daily_fish'][day]:.1f}／{c[k+'_with']['daily_progress'][day]:.1f}" for k in labels] for day in range(7)])
 delta=c['medium_with']['fish']-c['medium_control']['fish'];dl=c['large_with']['fish']-c['large_control']['fish']
 b+=f"结论：免费能触达低档但$0不购买，小额虽可触达三档也因$14.98预算低于最低档而0次购买；中额本策略买低档2次，大额约低档5次＋中档1次，高档均未买。允许新罐后，中额比不买罐对照少钓{-delta:.2f}条、大额少{-dl:.2f}条；这是新罐分走更高性价比成就包的预算，不能解读成活跃提升。三档价格直接照搬会牺牲小额覆盖，建议把这个取舍连同是否保留旧低额首购一并给用户审，而不是先落配置再解释。\n\n"
 b+='### 4. 配置与代码接手清单（候选号未占用，不写表）\n\n'
 b+=table(['对象','新增／修改项','接手要点'],[
 ['ActvFishingGameCfg ID21219100','原PiggyScorePerFish2、PiggyTargetScore40 → 建议每饵1、三门槛60/120/180及三个Pack绑定','新增通用字段或配置化映射；现有单门槛封顶40必须取消，不能只改Pack'],
 ['Pack三行','4903120/4903121/4903122；Price111/116/115；独立Group49120/49121/49122；ColdTime24h，UTC0每天各1','PackPrice111/116/115已存在，售价不新增；旧4903076从钓鱼绑定移除，是否保留首购另审，不删除共享数据'],
 ['Reward三组九行','82062600/601/602；行41009600～41009608','分别鱼饵115/288/573、钻10000/25000/50000、2022道具50/125/250；ItemType1，必得，Order按源'],
 ['AO／调度','沿用既有钓鱼主活动，不新增AO、不动排期','不得挂大富翁Type28假装就能累计钓鱼行为；沿真实钓鱼链实现'],
 ['Text／资源','三档名称、60/120/180进度说明、买后跨UTC0重攒说明','走Text/i18n新增正常键；键名由43按现行规范分配，未查重不得冒称已分配。不沿用罗盘或海妖铲图，奖励自动取现役鱼饵Item图'],
 ['服务端/存档/客户端','基于通用三档配置校验购买、共享进度及lastBuyUtcDay；大富翁原有UI交互作参考','不能依靠客户端门槛；购买退款/重连/跨日/邮件要幂等。消息字段变更需完整发版，禁止只说改表即生效']])
 b+=table(['候选对象','号段','查重范围／结论'],[[x['table']+'.'+x['column'],','.join(map(str,x['values'])),'dev / dev_festival / dev_festival_11 / qa 均未撞号；未占号'] for x in d['candidate_ids']])
 b+='上表由本轮fetch后的完整表键集合查重，涵盖要求的dev、df、qa，并加查当前df11，共16个“分支×键域”检查。只验证空闲，不预留号；43落表前再查，不能把本稿当抢号锁。分支快照：\n\n'+''.join(f'- `{k}`：`{v}`\n' for k,v in d['branches'].items())+'\n'
 b+='### 5. 放行边界与主对话下一步\n\n'
 b+='本轮已交付：现役链、三档逐项对照、引用基础表的稳态ROI候选、8192个玩家路径重放及ID检查。未做：TSV、游戏代码、UI资源、导表、部署、钓鱼实机回归。基础表模型与39档发币候选保持不变，本案作为独立情景页，**不覆盖其他页面已有美元路线结果**。用户评审价格覆盖与活跃损失后，先统一新发币、三目标和本罐数值，再由linkang-43落钓鱼MR；旧基线以及原22SKU累充白名单/最优路径需纳入三个新SKU重新求解，不可直接宣称仍对齐福箱。\n'
 return b
def integrate():
 if not (OUT/'存钱罐模型.json').exists():return
 d=json.loads((OUT/'存钱罐模型.json').read_text(encoding='utf-8'));md=report(d)
 p=ROOT/'正式值_给98_20261109.html';s=BeautifulSoup(p.read_text(encoding='utf-8'),'html.parser')
 for k in ['tab-piggy','panel-piggy']:
  if s.select_one('#'+k):s.select_one('#'+k).decompose()
 tab=s.new_tag('button',attrs={'id':'tab-piggy','role':'tab','aria-controls':'panel-piggy'});tab.string='存钱罐（提案）';s.select_one('#tab-daily').insert_after(tab)
 body=BeautifulSoup(markdown.markdown(md,extensions=['tables']),'html.parser')
 for t in body.find_all('table'):t.wrap(body.new_tag('div',attrs={'class':'table-wrap'}))
 body_html=str(body);panel=s.new_tag('article',attrs={'id':'panel-piggy','role':'tabpanel','aria-labelledby':'tab-piggy'});panel.append(body);s.select_one('#panel-daily').insert_after(panel)
 data=s.select_one('#fishing-emission-budget-combined');combined=json.loads(data.string);combined['piggy_proposal']=d;data.string=json.dumps(combined,ensure_ascii=False).replace('</',r'<\/')
 s.style.string=s.style.string+'\n#panel-piggy table{min-width:1100px}\n'
 p.write_text(str(s),encoding='utf-8');(OUT/'存钱罐方案.md').write_text(md,encoding='utf-8')
 css=s.style.string;solo='<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>钓鱼存钱罐｜大富翁对齐候选</title><style>'+css+'</style><main><article>'+body_html+'</article></main><script id="fishing-piggy-model" type="application/json">'+json.dumps(d,ensure_ascii=False).replace('</',r'<\/')+'</script></html>'
 solo=solo.replace('<style>','<style>main{max-width:1440px;margin:auto;padding:24px}article{overflow:visible}article table{min-width:1100px}',1)
 (OUT/'钓鱼存钱罐_单文件.html').write_text(solo,encoding='utf-8')
 m=ROOT/'正式值_给98_20261109.md';txt=m.read_text(encoding='utf-8');marker='# 附：18:46基线（不含上方新投放参数）';assert marker in txt;txt=txt.replace(marker,md+'\n\n'+marker,1);m.write_text(txt,encoding='utf-8')
 (OUT/'生成记录.json').write_text(json.dumps({'html_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'standalone_sha256':hashlib.sha256((OUT/'钓鱼存钱罐_单文件.html').read_bytes()).hexdigest(),'model_sha256':hashlib.sha256((OUT/'存钱罐模型.json').read_bytes()).hexdigest()},indent=2),encoding='utf-8')
