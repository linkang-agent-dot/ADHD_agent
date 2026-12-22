"""Decision report: direct coin results, unaligned routes and existing-parameter tradeoffs."""
from pathlib import Path
import json,hashlib,copy
import markdown
from bs4 import BeautifulSoup
from fishing_direct_1038_inputs import ROOT,OUT
def table(h,rs):return '| '+' | '.join(h)+' |\n| '+' | '.join(['---']*len(h))+' |\n'+'\n'.join('| '+' | '.join(map(str,r))+' |' for r in rs)+'\n\n'
def plot(c):
 colors=['#1e5360','#9a6f20','#b34d36','#455da8'];w=860;h=310;left=58;top=20;pw=770;ph=245
 def x(l):return left+(l-1)*pw/7
 def y(v):return top+ph-v/4*ph
 s='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 860 340" role="img" aria-label="8等级鱼币毛成本返还率，四根鱼竿随等级下降；虚线为福箱主池标尺" style="width:100%;height:auto;max-width:1000px"><title>直接发鱼币：等级返还曲线</title>'
 for n in range(5):s+=f'<path d="M{left},{y(n)}H{left+pw}" stroke="#d4d0c5"/><text x="48" y="{y(n)+4}" text-anchor="end" font-size="12">{n*100}%</text>'
 by=y(c['box_main_pool_return']);s+=f'<path d="M{left},{by}H{left+pw}" stroke="#777" stroke-dasharray="7 5"/><text x="{left+pw}" y="{by-6}" text-anchor="end" font-size="12">福箱主池312.38%（内容不同，仅标尺）</text>'
 for i,col in enumerate(colors):
  pts=' '.join(f"{x(z['level']):.2f},{y(z['rod_rows'][i]['gross_return']):.2f}" for z in c['base']);s+=f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-width="3"/>'
  s+=f'<text x="{left+i*190}" y="320" fill="{col}" font-size="14">{c["base"][0]["rod_rows"][i]["rod"]}竿</text>'
 for l in range(1,9):s+=f'<text x="{x(l)}" y="286" text-anchor="middle" font-size="13">Lv{l}</text>'
 return s+'</svg>'
def main():
 d=json.loads((OUT/'当前底数.json').read_text('utf8'));c=json.loads((OUT/'直接发币曲线.json').read_text('utf8'));p=json.loads((OUT/'直接发币路径.json').read_text('utf8'));cases=p['cases'];free=cases['free'];opt=cases['optimal'];general=cases['general']
 md='# 直接发鱼币重算：曲线已出，整期尚未对齐\n\n'
 md+='**结论先说：直接发币口径已完整重算；Lv1单饵价值接近福箱主池标尺，但整期免费、小额和有限最优产币明显偏高，一般路线接近并不代表全盘对齐。礼包直接赠鱼币保持0，先不落。**没有新转换系数，没有累计实付补差，也没有改TSV或代码。\n\n'
 md+='## 1. 本次唯一口径与边界\n\n'
 md+='- 1鱼币＝1勋章＝24钻＝$0.048。普通鱼每Point发1币，鱼竿按ScoreBonusBp乘1／1.2／1.6／2，不足1币按既有余数累计。稀有/史诗/传说/非凡鱼的Point仍2/4/10/50。\n- 每轮品质命中11／22／45，三次合计33／66／135；集齐再给34／68／135；整轮67／134／270。奖励直接整数币，目标不吃竿加成，首获只返3／5／10／20饵且不加成。\n- 实际默认渔场21760002，冻结e8提交`'+d['source_commit']+'`；目标权重4/5/6为70/28/2/0、55/40/4/1、35/55/8/2，轮品质100/50/10。三种不重复、集齐立即刷新；现TARGET_SCORE=1，目标币也计排行，不能沿用旧“只算普通Point”的榜门槛。\n- 路径使用常规BP新结构（常规任务积分＋每耗饵20分的候选）；**BP奖励51／89／326饵仍沿既有待审奖量做情景，不是已核定现金等价或现服分布。**日常分为免费1280、小额2410、中大额4000的明确行为输入，购买不送任务分；新罐/拼图/额外每日5饵不叠入，旧2.99罐亦不在本次有限路径内。礼包、免费BP和图鉴直接赠币均0。\n\n'
 md+='## 2. 返还率随等级：先看固定级单饵\n\n以下是固定等级稳态：按真实鱼概率精确枚举3种目标组合，长期目标币/饵＝每轮奖励期望÷每轮耗饵期望。不是成长中的一次集齐等待或含免费饵的整期ROI。毛成本统一取补给$4.99/25＝$0.1996/饵。\n\n'+plot(c)+'\n\n'
 md+=table(['等级','普通Point/饵','基础币/饵','集齐币/饵','免费竿总币/饵','鱼币价值USD/饵','毛成本返还','集齐平均耗饵'],[[z['level'],f"{z['point_ev']:.5f}",f"{z['rod_rows'][0]['hit']:.5f}",f"{z['rod_rows'][0]['complete']:.5f}",f"{z['rod_rows'][0]['total']:.5f}",f"${z['rod_rows'][0]['usd']:.5f}",f"{z['rod_rows'][0]['gross_return']:.2%}",f"{z['round_wait']:.2f}"] for z in c['base']])
 md+=table(['竿/合法模式','Lv1毛成本返还','Lv8毛成本返还','Lv8普通／基础／集齐币每饵'],[[c['base'][0]['rod_rows'][i]['rod'],f"{c['base'][0]['rod_rows'][i]['gross_return']:.2%}",f"{c['base'][-1]['rod_rows'][i]['gross_return']:.2%}",'／'.join(f"{c['base'][-1]['rod_rows'][i][k]:.5f}" for k in ['ordinary','hit','complete'])] for i in range(4)])
 md+='免费竿Lv1→2降约45.29%，之后到Lv7约107.79%，Lv8回到110.75%。原因是普通Point均值Lv1/2同为2.2，但单种目标鱼变稀：平均一轮从9.88饵拉长到21.98饵；固定67/134/270被更多鱼饵摊薄。直接发币解决了反馈值偏小的问题，**没有消除成长后返还下滑**。最高竿因普通币×2更高，同一鱼序列的×5／×10逐条结算不扣目标收益。路径为可实际选择的手动单条/最高自动1；不将批量跨升级时的整批掉落池冒充逐鱼换池。\n\n'
 md+='## 3. 和福箱比：单饵标尺与整期勋章分开\n\n福箱主池返还约312.3822%，包含其主池道具；本图只计钓鱼鱼币。故可以观察Lv1免费竿297.94%接近此标尺、Lv8明显低于此标尺，但不能据此宣称全材料ROI对齐或钓鱼“整活动只有110%”。BP、礼包中的钻石/VIP/养成物及外显没有加入本图。真正检验兑换压力，应看下面同预算预期兑换币。\n\n'
 names={'free':'免费（常规1280分/日）','small':'小额：4.99低竿＋4.99补给','small_bp':'小额：低竿＋9.99高级BP','general':'一般：高级BP＋逐档竿＋补给','optimal':'有限最高币：双BP＋中竿＋高饵效率包','single_499':'已接受不强行校准：单买4.99竿','double_2498':'已接受不强行校准：24.98双竿','free_high_activity_control':'高活跃免费对照（4000分/日）','weight_option_free':'80/20备选：免费','weight_option_general':'80/20备选：一般'}
 order=['free','small','small_bp','general','optimal','single_499','double_2498','free_high_activity_control']
 md+=table(['路径','实际USD','钓鱼条数','集齐轮数','普通／命中／集齐币','总鱼币','同预算福箱勋章','总币差异'],[[names[k],f"${cases[k]['cash']:.2f}",f"{cases[k]['fish']:.2f}",f"{cases[k]['rounds']:.2f}",'／'.join(f"{cases[k][v]:.2f}" for v in ['ordinary','hit','complete']),f"{cases[k]['coin']:.2f}",f"{cases[k]['reference_medals']:.2f}",f"{cases[k]['same_budget_coin_gap']:+.2%}"] for k in order])
 md+='免费来自实际7日每日2饵＋按级免费BP饵＋及时领取首次返饵；不额外补鱼币。1,024人独立重放（免费等固定路线种子20261038；最优种子20261238），所有币分账。BP新规则和奖量是明确情景，不冒称实服平均。不同免费/小额/中额的常规活跃量也不同，不能把整段差异都归因于花费；另给高活跃免费对照，证明多做常规任务也会提前领BP饵、增加产币。\n\n'
 md+=table(['付费路径','钓鱼实际USD／福箱实际USD','鱼币/实际美元','勋章/福箱实际美元','实际每美元差异'],[[names[k],f"${cases[k]['cash']:.2f}／${cases[k]['reference_cash']:.2f}",f"{cases[k]['coins_per_actual_dollar']:.3f}",f"{cases[k]['reference_medals_per_actual_dollar']:.3f}",f"{cases[k]['coins_per_actual_dollar']/cases[k]['reference_medals_per_actual_dollar']-1:+.2%}"] for k in order if cases[k]['cash']])
 md+='福箱参考冻结114838，按合法10日礼包/BP/阶段链在相同预算上限购买，实际支出可能少几美分或几美元；不能混淆“同预算总币差”和“实际每美元差”。这里的币/美元含免费产出，不是扣免费后的边际付费ROI。福箱与钓鱼分别10日/7日，不当同期运营统计。\n\n'
 md+='## 4. 最优路线含BP：怎么花钱、能换到什么\n\n'
 md+='有限筛选包含4种BP模式×5种竿方案（含49.99全购）×2种补给顺序×2种期初购买，共80种，每种128人。先选筛选最高币策略，再用新种子1024人验证，**不是逐玩家事后选最优，也不称全局最优**。范围内赢家是双BP＋4.99/19.99双竿，按饵/美元选成就包，而不是先买最高竿。\n\n'
 md+=table(['BP模式','范围内最高币/128人筛选','实际USD','竿/购买策略'],[[['不买','高级9.99','至尊19.99','双购29.98'][m],f"{max([x for x in p['screen'] if x['mask']==m],key=lambda x:x['coin'])['coin']:.2f}",f"${max([x for x in p['screen'] if x['mask']==m],key=lambda x:x['coin'])['cash']:.2f}",max([x for x in p['screen'] if x['mask']==m],key=lambda x:x['coin'])['policy']] for m in range(4)])
 md+=table(['礼包SKU','一般路线次数','有限最优次数'],[[x['sku'],f"{general['purchases'][i]:.2f}",f"{opt['purchases'][i]:.2f}"] for i,x in enumerate(d['catalog']) if i not in [4,5] and (general['purchases'][i] or opt['purchases'][i])])
 md+='BP单列：一般高级9.99；有限最优高级＋至尊29.98。模型索引4903085只是双轨购买状态的虚拟槽，不是让旧单档275饵BP再卖一遍。只有已达等级才领对应BP饵，至尊免费翻倍在领取前购买；不回溯补之前已领免费奖。购买配额、逐日限购、成长门槛均在账本检查。\n\n'
 def tokens(coin):
  low=min(5,int(coin//100));return low+min(100,int((coin-low*100)//200))
 md+=table(['路径','总币','按已定照抄货架可选示例（非同时拿完整商店）'],[[names[k],f"{cases[k]['coin']:.2f}",f"若只换万能传奇信物，可换约{tokens(cases[k]['coin'])}个"] for k in ['free','small','general','optimal','free_high_activity_control']])
 md+='示例按福箱主表同款信物100币折扣限5＋200币常规限100，非独占信物，未将全部130/105个旧限购混淆。按平均币算档位仅示意：真实玩家币量有波动，不能把平均471币理解为每人必拿4个。福箱免费72.25币未够100币首档，钓鱼免费约471币已越过该档，兑换体验显著更甜；这比只看Lv8单饵返还更能暴露免费投放压力。\n\n'
 md+='## 5. 仅动现有权重/轮比例的备选：有改善，也有代价\n\n精算48组有限组合，只改OrderRule1～6，命中/集齐与Point不变。以下不是参数已拍板；保留三种轮品质且Lv1免费竿不超过福箱标尺110%的筛选线是本次敏感性标准，不是用户新增硬限制。\n\n'
 alt=c['suggestion'];tight=next(x for x in c['sensitivity_candidates'] if x['name']=='现权重' and x['round_weights']==[100,10,1]);more=next(x for x in c['sensitivity_candidates'] if x['name']=='现权重' and x['round_weights']==[100,100,10])
 md+=table(['方案','目标鱼权重（各轮）','轮品质比例','Lv1返还','Lv8返还','判断'],[['裁决基线','70/28/2/0；55/40/4/1；35/55/8/2','100/50/10','297.94%','110.75%','直接发币，等级回落明显'],['控早期币：降低高轮占比','保持基线','100/10/1',f"{tight['lv1_return']:.2%}",f"{tight['lv8_return']:.2%}",'早期降币，后期更低；不是压平'],['保留目标权重，增加史诗轮','保持基线','100/100/10',f"{more['lv1_return']:.2%}",f"{more['lv8_return']:.2%}",'后期提升很小，前期也涨'],['便于集齐：目标统一80/20', '80/20/0/0，三轮同配','100/50/10',f"{alt['lv1_return']:.2%}",f"{alt['lv8_return']:.2%}",'后期提升，但免费整期更超']])
 md+=table(['80/20备选重放','基线币→备选币','福箱同预算','备选差异'],[[names[k],f"{cases[base]['coin']:.2f}→{cases[k]['coin']:.2f}",f"{cases[k]['reference_medals']:.2f}",f"{cases[k]['same_budget_coin_gap']:+.2%}"] for k,base in [('weight_option_free','free'),('weight_option_general','general')]])
 md+='**建议：先保留裁决的整数奖励，不因一般路线接近就追加礼包币；80/20只作为体验备选，不能当全盘对齐方案落表。**把轮品质降到100/10/1可控早期目标投放，但会让高等级更苦；把目标配得更容易则增加免费币。两类现有参数都能调整，却没有在本次48组里同时解决等级曲线和整期免费/最优超量；不冒称已穷尽全部权重或证明任何配置都不可能。\n\n'
 md+='## 6. 为什么这次不能靠“礼包补币”收口\n\n'
 md+=table(['同一已重放鱼序列的下限检查','普通鱼币（不含任何目标奖）','福箱整期勋章','含义'],[['免费',f"{free['ordinary']:.2f}",f"{free['reference_medals']:.2f}",f"普通币已高{free['ordinary']/free['reference_medals']-1:.2%}"],['有限最优',f"{opt['ordinary']:.2f}",f"{opt['reference_medals']:.2f}",f"普通币已高{opt['ordinary']/opt['reference_medals']-1:.2%}"]])
 md+='权重只能改变目标部分，不能扣掉同一鱼序列已经按Point发出的普通币；礼包加币也只能增加，不能补负差。因此本轮结果不能宣布代表A已对齐。若还要求免费也对齐福箱，需要进一步选择调整**既有鱼饵供给/BP奖量或鱼种Point数值**，或者接受免费档更甜；这些是现有配置参数的预算取舍，不是新机制，本窗没有擅自更改。不能默默把Point改成50%转换、把目标奖除100，或恢复39档累计实付来遮蔽差异。\n\n'
 md+='用户已接受4.99/24.98两条不强行拟合，但本次新差异分别约+268.58%／−0.82%，不是之前撤出的+20.75%／−15.64%；接受校准策略不等于已批准任意新的偏差规模，应把新数字交leader核。普通鱼币111.21高于免费参考72.25的下限结论，也依赖本稿明确的免费BP饵候选与及时返饵情景，不冒称所有未来奖量下都同样超量。\n\n'
 md+='**交付状态：曲线、福箱对照、各合法有限路径和权重备选重算完成；币量尚未对齐，礼包加鱼币继续0。**没有改TSV/代码或配置发布，也没有把BP未确认奖量当正式ROI。当前图鉴/成就/BP直接币0；鱼竿加成、命中/完成整数奖、首返与排名口径均按裁决和e8冻结源读取。下一步由leader先确定可调整的已有供给预算，再重求路径；无需再设计转换系数。\n'
 (OUT/'直接发币重算报告.md').write_text(md,encoding='utf8')
 mainp=ROOT/'正式值_给98_20261109.html';s=BeautifulSoup(mainp.read_text('utf8'),'html.parser');old=s.select_one('#panel-direct1038')
 if old:old.decompose();s.select_one('#tab-direct1038').decompose()
 nt=copy.copy(s.select_one('#tab-basis'));nt['id']='tab-direct1038';nt['aria-controls']='panel-direct1038';nt.string='直接鱼币 / 曲线与未对齐';s.select_one('#tab-basis').insert_after(nt)
 body=BeautifulSoup(markdown.markdown(md,extensions=['tables']),'html.parser')
 for t in body.select('table'):t.wrap(body.new_tag('div',attrs={'class':'table-wrap'}))
 content=str(body);panel=s.new_tag('article',attrs={'id':'panel-direct1038','role':'tabpanel','aria-labelledby':'tab-direct1038'});panel.append(body);s.select_one('#panel-basis').insert_after(panel)
 tag=s.select_one('#direct1038-model')
 if tag:tag.decompose()
 tag=s.new_tag('script',attrs={'id':'direct1038-model','type':'application/json'});tag.string=json.dumps({'inputs':d,'curve':c,'paths':p},ensure_ascii=False).replace('</',r'<\/');s.append(tag)
 for sc in s.find_all('script'):
  if sc.get('type')!='application/json' and 'show(i<0?' in sc.get_text():sc.string=sc.get_text().replace("t.id==='tab-bp'","t.id==='tab-direct1038'")
 s.title.string='钓鱼数值｜直接鱼币重算与投放缺口';s.select_one('header h1').string=s.title.string;s.select('header p')[-1].string='裁决：普通Point100%＋三目标整数币，礼包赠币0；曲线及路径已重算，免费/小额/有限最优仍超同预算福箱，未对齐即不落礼包加币。'
 mainp.write_text(str(s),encoding='utf8');css='\n'.join(z.get_text() for z in s.find_all('style'));(OUT/'直接发币重算_单文件.html').write_text('<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>钓鱼直接发币重算</title><style>'+css+'</style><main><article>'+content+'</article></main></html>',encoding='utf8')
 mp=ROOT/'正式值_给98_20261109.md';snap=OUT/'重算前正式稿.md'
 if not snap.exists():snap.write_bytes(mp.read_bytes())
 mp.write_text(md+'\n\n<details><summary>其他模块与历史稿（以当前裁决覆盖为准）</summary>\n\n'+snap.read_text('utf8')+'\n</details>\n',encoding='utf8')
 policy=ROOT/'收口_20261109/ACTIVE_NUMERIC_POLICY.json';v=json.loads(policy.read_text('utf8'));v.update(revision='DIRECT_COIN_RECALC_1038',renderer='tools/fishing_direct_1038_report.py',current_model='../收口_20261110/直接鱼币重算_1038/直接发币路径.json',current_scope='普通Point100%+命中11/22/45+集齐34/68/135，礼包直接币0；新常规BP奖励候选情景下免费/小额/最优超同预算福箱，不能称已对齐',downstream_results_valid=True,downstream_results_valid_scope='仅本次直接币+常规BP候选情景，不含新罐/拼图/额外每日与三轨奖励ROI定稿',conversion_fields_selected=False,full_emission_alignment_completed=False,gift_coin_selected=False);policy.write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf8');print(json.dumps({'html_sha256':hashlib.sha256(mainp.read_bytes()).hexdigest(),'tables':len(BeautifulSoup(content,'html.parser').select('table'))},ensure_ascii=False))
if __name__=='__main__':main()
