"""20:20 correction: common anchor, copied shelf ROI, explicit emission candidate."""
from pathlib import Path
import json,hashlib,markdown
from bs4 import BeautifulSoup
import render_fishing_daily_clone_20261110 as prior
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'收口_20261109/统一币价与投放_2020'
def table(head,rows):return '| '+' | '.join(head)+' |\n| '+' | '.join(['---']*len(head))+' |\n'+'\n'.join('| '+' | '.join(map(str,r))+' |' for r in rows)+'\n\n'
def report(d):
 shop_policy=json.loads((OUT/'商店15主表_21参考_2033.json').read_text(encoding='utf-8'))
 b='## 新商店与投放反推（20:20纠正版，参数待审）\n\n'
 b+='**唯一币价：1鱼币＝1勋章＝24钻＝$0.048。**商店先照抄福箱/老虎机，再以这个币价算成本和ROI。来源为同款神秘金属600钻÷25勋章÷500；下文没有第二个鱼币单价。\n\n'
 b+='### 1. 照抄后的新商店，先列价再算ROI\n\n福箱1357的15档原样复制；老虎机当前共21档，多出的6档全部列为未选可选项；同道具、同数量、同币价、同限购。价值用X3同一套美元面值，成本＝鱼币价×.048，ROI＝价值÷成本。无价道具标“无核定价”，不当0美元。\n\n'
 b+=table(['商品／ID','每份数量','鱼币价＝勋章价','限购','道具美元价值','兑换美元成本','ROI'],[[z['name']+'／'+z['item'],z['quantity'],z['price'],'无限' if z['limit']==0 else z['limit'],'无核定价' if z['goods_usd'] is None else f"${z['goods_usd']:.4f}",f"${z['cost_usd']:.4f}",'—' if z['roi'] is None else f"{z['roi']:.4f}×"] for z in shop_policy['main']])
 b+='以上不再包含旧钓鱼1250币/34金属、旧信物300/400价或旧10万币行。分钟加速、返场卡及钓鱼专属内容均不自动计入主表，详见下方独立可选与报价表；最高竿附送的同款皮肤不重复进店。整店材料价值与成本都不扣免费供给。\n\n'
 b+='### 2. 鱼币投放：当前值→建议值\n\n**以下是新的调参候选，尚未改配置或代码；不能把它冒充基础表查到的现值。**基础表的鱼种概率、Point、成长、首获返饵和已定竿倍率保留。为匹配勋章投放，把“钓鱼得分”和“最终鱼币”拆开：玩法得分先按原规则计算，鱼币按1%换算并累计余数；大部分兑换币预算移到免费BP和统一累充阶梯。\n\n'
 b+=table(['渠道','当前配置／18:46基线','建议配置','依据'],[
 ['普通Point','每Point直接1鱼币；倍率由ScoreBonusBp控制','普通发币基数×100/10000；余数跨批累计，成长Point不变','保留钓鱼活跃量，用统一系数控制兑换币；不改币单价'],
 ['三目标','现配置按鱼品质20/40/80/160＋完成200；已定50/50原始奖励分为68/135/270','用50/50原始奖励分×1%，与普通奖励共用余数累计','基础三次合计与完成大奖的额定价值仍约50/50，不额外乘鱼竿'],
 ['免费BP','50饵；鱼币0','50饵不变；鱼币65（1~19级各3，第20级8）','免费路径目标约72.25勋章，65加实际钓鱼约7.11币'],
 ['付费BP $9.99','275饵/5辅助；直接鱼币0','原内容不变，直接币仍0；购买实付计入新累充','把BP纳入最优/一般比较，实付仅记一次，不再逐SKU另补币'],
 ['图鉴','首次返3/5/10/20饵；直接币0','保持返饵、不吃加成、直接币0','返饵再钓已进入实际总账，不能再折一次币'],
 ['成就礼包/存钱罐/补给','原饵/辅助/钻/VIP等，额外币0','原内容及额外币0保持；实际购买计入统一累充','不采用已否决的每SKU拟合赠币'],
 ['每日免费','每日2饵及XP','不削活跃量，保持2饵/XP','已通过玩法币系数控制产币，不再靠减少玩法次数'],
 ['新增累计付费鱼币','无该专属鱼币阶梯','按同预算福箱预期勋章，扣免费与付费玩法预留后生成39档累计奖励','所有玩家同一金额同一表，不按R级、鱼竿或购买路径动态补差']])
 b+='普通鱼在免费竿下，稀有/史诗/传说/非凡的额定鱼币进度为0.02/0.04/0.10/0.50，成长Point仍2/4/10/50。每次用整数万分之一币记账：`合计＝旧余数＋本次发币基数×100；发币＝合计//10000；余数＝合计%10000`。普通基数先按既有竿倍率及整批规则计算；三目标不乘竿。**不能每次直接floor而丢掉余数，也不能把65BP币/累充币再乘1%。**首次返饵依然不吃加成。\n\n'
 b+=table(['目标轮档','三次基础额定币合计','集齐额定币','一轮合计'],[['稀有','(11＋11＋12)×1%＝0.34','34×1%＝0.34','0.68'],['史诗','(22＋22＋23)×1%＝0.67','68×1%＝0.68','1.35'],['传说','(45＋45＋45)×1%＝1.35','135×1%＝1.35','2.70']])
 b+='这些是进入统一余数池的额定值，背包仍发整数鱼币；不是新增小数道具。50/50指额定价值拆分，整数到账在多个反馈间由余数池衔接。此发币规则属于提案，须确认后由43做通用转换及存档。\n\n'
 b+='### 3. 累充阶梯怎么反推\n\n令F(c)为福箱固定114838来源在同样实际预算c美元下、含BP与629白名单累充/开箱阶段的期望勋章。先算`候选总奖＝round(max(0, F(c)－72.249388－0.7×c))`，再对从0到当前金额取历史最大值，保证后买不会降低已得奖。72.249388是福箱免费量；0.7币/美元是给付费增加的钓鱼产币留出的预算，**不是鱼币价格**。全部金额以美分计算，最多$174.96；完整39个跳点在模型及总账，以下只列常看金额。\n\n'
 b+=table(['路线实付','玩法币＋免费线币','累计付费奖','鱼币合计','同预算福箱勋章','差异'],[[f"${v['cash']:.2f}",f"{v['new_game_coin']:.2f}＋{v['free_bp_coin']:.0f}",f"{v['charge_coin']:.0f}",f"{v['new_coin']:.2f}",f"{v['reference_medals']:.2f}",f"{v['relative_error']:+.2%}"] for v in d['cases'].values() if v['kind']=='fixed2048'])
 b+='<details><summary>展开完整39档：累计门槛、累计鱼币、该档增量</summary>'+markdown.markdown(table(['累计实际付费USD','累计鱼币','本档新增鱼币'],[[f"${x['cash_cents']/100:.2f}",x['cumulative_coin'],x['increment_coin']] for x in d['cumulative_schedule']]),extensions=['tables'])+'</details>\n\n'
 b+='配置落地需要新增独立累充活动/奖励组，并把本次22个钓鱼SKU（含BP、竿、成就、存罐、补给）实际付款记入一次；现有礼包不改售价，不重给逐SKU奖励。**当前Task902统计充值积分，美分不能原样填进Count。**43需使用通用实际付款累计条件，或把本表完整映射到PackPrice.Points后重新验证；未完成这个映射前，此表是数学方案，不是可直接导入的TSV。各档配置发`本档累计奖－前档累计奖`，不能每档再发累计总额。新ID确认方案后统一跨dev/df/qa分配，本稿未占号。\n\n'
 b+='### 4. 同美元投放验证：免费／小额／一般／最优均含明确BP口径\n\n'
 b+=table(['路径','实付','50/50旧基线币→候选币','福箱同预算勋章','鱼币/美元→勋章/美元','差异'],[[v['label'],f"${v['cash']:.2f}",f"{v['old_coin']:.2f}→{v['new_coin']:.2f}",f"{v['reference_medals']:.2f}",'免费' if not v['cash'] else f"{v['new_coin']/v['cash']:.3f}／{v['reference_medals']/v['cash']:.3f}",f"{v['relative_error']:+.2%}"] for v in d['cases'].values() if v['kind']=='fixed2048'])
 b+=f"8条固定路线每条2048人，最大偏差{d['fixed_path_max_error']:.2%}；另以新种子重放22个合法单购/前置组合与40个策略，共62组×128人，最大偏差{d['heldout_max_error']:.2%}。这些样本在建议±5%审稿目标内；该目标仍待用户评审，有限策略验证不等于全局最优证明。最优比较同时含买BP/禁BP，本轮已测最高候选仍含BP。福箱按其10日期、钓鱼7日期同额预算比较，任务做满、BP领满；未假装是实服付费分布。\n\n"
 b+='为何不用每个礼包直接补币：八条旧组合能拟合到很小误差，但换成只买$4.99补给就会失真；该试算已否决。当前方案不读取玩家R级或路径来调奖励，只使用同一玩法系数、免费BP及同一累充表。\n\n'
 b+='### 5. 旧美元数纠正（旧店价已作废，仅用于追溯）\n\n旧稿0.03264/币来自钓鱼旧店，已废弃；不能再充当第0/1节锚点。下面只在**保持旧稿数量不变**的前提下乘`.048/.03264`定位换算错误；旧稿数量本身也不是独立基础表的新底数。\n\n'
 b+=table(['历史路径','旧总USD→按.048修正','旧USD/鱼→按.048修正'],[[z['path'],f"${z['old_total_usd']:.4f}→${z['corrected_same_old_quantity_total_usd']:.4f}",f"${z['old_usd_per_fish']:.6f}→${z['corrected_same_old_quantity_usd_per_fish']:.6f}"] for z in d['historical_dollar_corrections']])
 base=json.loads(Path(d['basis_path']).read_text(encoding='utf-8'));free=base['cases']['free'];now=d['cases']['free'];b+=f"因此，被点名的每条约$0.2205／一期$23.21，单修币价应为约$0.3243／$34.13。若同时采用独立基础表重放后的760.2686币/105.28125条，则18:46基线应为${free['coin']*.048/free['fish']:.6f}/条、一期${free['coin']*.048:.4f}；本轮进一步调投放后的候选则为一期{now['new_coin']:.2f}币＝${now['new_value_usd']:.4f}。币价修正、底数修正、投放调参是三件事，不能混成只改一个美元数字。\n\n"
 b+='### 6. 报告末尾的顾虑与放行边界\n\n1. 这份候选为了保留鱼饵活跃量，明显降低了逐条钓鱼直接产币，把兑换币移到BP/累充。多数单条先积余数，反馈会变弱；必须评审是否接受，再决定采用此规则还是调整免费供饵/目标奖励结构。这里没有擅自把新规则落到游戏。\n2. 原目标/体验/兑换首达页现明确标为18:46基线，不属于此新参数。新每日返5饵和活跃拼图仍待审，未叠入本次70组；确认后一并重放，旧“不跨400”结论不能套用。\n3. 同美元兑换币相近不等于整活动材料ROI相同；钻石、VIP、辅助、外显和其他奖励仍需同窗整体预算。福箱有限金属档也不是无限兑现出口。\n4. 精确现金累充条件、余数存档、BP新奖、39阶梯和日常实机均未实现；新SKU/分支冲突也仍需43核。**本稿是完成反推与验证的数值候选，未改TSV/代码，不是配置发布或用户已批准。**\n'
 b=b.replace('### 2. 鱼币投放：当前值→建议值',(OUT/'可选货架与专属报价_2033.md').read_text(encoding='utf-8')+'### 2. 鱼币投放：当前值→建议值',1)
 supplement=(OUT/'三方对标补核.md').read_text(encoding='utf-8')
 return b.replace('### 1. 照抄后的新商店，先列价再算ROI',supplement+'### 1. 照抄后的新商店，先列价再算ROI',1)
def main():
 d=json.loads((OUT/'反推共享预算候选.json').read_text(encoding='utf-8'));md=report(d);prior.main();p=ROOT/'正式值_给98_20261109.html';soup=BeautifulSoup(p.read_text(encoding='utf-8'),'html.parser')
 body=BeautifulSoup(markdown.markdown(md,extensions=['tables']),'html.parser')
 for t in body.find_all('table'):t.wrap(body.new_tag('div',attrs={'class':'table-wrap'}))
 body_html=str(body);panel=soup.select_one('#panel-emission');panel.clear();panel.append(body)
 # Put the copied store immediately after the common anchor.
 soup.select_one('#tab-basis').insert_after(soup.select_one('#tab-emission'));soup.select_one('#panel-basis').insert_after(panel)
 soup.select_one('#tab-emission').string='新商店 / 投放建议'
 for key in ['target','paths','experience','exchange']:
  tab=soup.select_one('#tab-'+key);tab.string=tab.get_text()+'（基线）';note=soup.new_tag('blockquote');note.string='本页为18:46基线，未使用本轮1%转换、65币免费BP及新累充。当前调参见“新商店 / 投放建议”，不能将两套路径混算。';soup.select_one('#panel-'+key).insert(0,note)
 for z in list(soup.select('#panel-basis p')):
  if '撤销$0.03264' in z.get_text():z.decompose()
  elif '$0.03264' in z.get_text():z.string=z.get_text().replace('$0.03264','旧币价')
 for z in soup.select('#panel-basis td'):
  if '$0.0267旧主口径作废' in z.get_text():z.string=z.get_text().replace('；$0.0267旧主口径作废','')
 note=soup.new_tag('blockquote');note.string='本页表4/5为当前配置事实；本轮拟调整发币规则及对齐结果见紧随其后的“新商店 / 投放建议”。两者并列，不冒称新参数已经生效。';soup.select_one('#panel-basis').insert(0,note)
 supplement=json.loads((OUT/'三方对标补核.json').read_text(encoding='utf-8'))
 shop_policy=json.loads((OUT/'商店15主表_21参考_2033.json').read_text(encoding='utf-8'))
 data=soup.select_one('#fishing-daily-clone-combined');combined=json.loads(data.string);combined['emission_candidate']=d;combined['shop_supplement']=supplement;combined['shop_current_policy']=shop_policy;combined['legacy_shop_snapshot_scope']='emission_candidate内16行仅为冻结快照，当前货架以shop_current_policy的15主表及6未选项为准';data['id']='fishing-emission-budget-combined';data.string=json.dumps(combined,ensure_ascii=False).replace('</',r'<\/')
 soup.title.string='钓鱼数值｜统一币价与投放反推';soup.select_one('header h1').string='钓鱼数值｜统一币价与投放反推'
 soup.select('header p')[-1].string='1鱼币＝1勋章＝24钻＝$0.048；商店照抄，投放给当前→建议值。新增数值为待审候选，旧目标/体验/首达页标为基线，未改配置。'
 html=str(soup);p.write_text(html,encoding='utf-8');(OUT/'钓鱼数值_统一币价与投放_审稿.html').write_text(html,encoding='utf-8');css=soup.style.string
 solo='<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>钓鱼统一币价与投放反推</title><style>'+css+'</style><main><article>'+body_html+'</article></main><script id="fishing-emission-budget-model" type="application/json">'+json.dumps(d,ensure_ascii=False).replace('</',r'<\/')+'</script></html>';sp=OUT/'统一币价与投放_单文件.html';sp.write_text(solo,encoding='utf-8')
 extra='<script id="fishing-shop-supplement" type="application/json">'+json.dumps(supplement,ensure_ascii=False).replace('</',r'<\/')+'</script>'
 policy_extra='<script id="fishing-shop-policy-current" type="application/json">'+json.dumps(shop_policy,ensure_ascii=False).replace('</',r'<\/')+'</script>'
 sp.write_text(solo.replace('</html>',extra+policy_extra+'</html>'),encoding='utf-8')
 old=(ROOT/'正式值_给98_20261109.md').read_text(encoding='utf-8');start=old.index('## 商店');new='# 钓鱼数值｜统一币价与投放反推（20:20纠正版）\n\n'+md+'\n\n# 附：18:46基线（不含上方新投放参数）\n\n'+old[:start]
 (ROOT/'正式值_给98_20261109.md').write_text(new,encoding='utf-8');(OUT/'统一币价与投放.md').write_text(md,encoding='utf-8')
 from fishing_piggy_report_20261110 import integrate
 integrate()
 from fishing_bp_report_20261110 import integrate as integrate_bp
 integrate_bp()
 from fishing_recovery_2038_20261110 import integrate as integrate_recovery
 integrate_recovery()
 from fishing_auto_report_20261110 import integrate as integrate_auto
 integrate_auto()
 if (ROOT/'收口_20261109/排行榜_P2投放_2047/排行榜模型.json').exists():
  from fishing_rank_2047_report import integrate as integrate_rank
  integrate_rank()
 soup=BeautifulSoup(p.read_text(encoding='utf-8'),'html.parser')
 meta={'html_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'standalone_sha256':hashlib.sha256(sp.read_bytes()).hexdigest(),'model_sha256':hashlib.sha256((OUT/'反推共享预算候选.json').read_bytes()).hexdigest(),'panels':[t['id'][4:] for t in soup.select('[role=tab]')]};(OUT/'生成记录.json').write_text(json.dumps(meta,indent=2),encoding='utf-8');print(json.dumps(meta))
if __name__=='__main__':main()
