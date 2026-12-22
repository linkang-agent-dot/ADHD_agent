"""Read-only phase-one candidates; never changes game configuration or branch."""
from pathlib import Path
from fractions import Fraction
import collections,csv,datetime,hashlib,io,json,subprocess
R=Path(__file__).resolve().parents[1];O=R/'养成宝箱候选_2130';O.mkdir(exist_ok=True)
W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105');REF='114838bf63f053cd85c0c309568e237bb3b5aada';SLOT='7b9ae802ab0faf25ede8147715f56a0000836746'
def git(*args):return subprocess.check_output(['git','-C',str(W),*args])
assert git('branch','--show-current').decode().strip()=='feature/bf-slot-v1-df-20261105' and git('rev-parse','HEAD').decode().strip()==SLOT and not git('status','--porcelain').strip()
paths_by_ref={};sources={};cache={}
def table(name,ref=REF):
 k=ref,name
 if k not in cache:
  if ref not in paths_by_ref:paths_by_ref[ref]=git('ls-tree','-r','--name-only',ref,'--','gdconfig/tsv').decode().splitlines()
  match=[p for p in paths_by_ref[ref] if p.endswith('__'+name+'.tsv')];assert len(match)==1,(ref,name,match)
  path=match[0];raw=git('show',ref+':'+path);rows=list(csv.reader(io.StringIO(raw.decode('utf-8-sig')),delimiter='\t'))
  cache[k]=[dict(zip(rows[5],r)) for r in rows[6:] if r and r[0]];sources[ref+':'+path]=hashlib.sha256(raw).hexdigest()
 return cache[k]
items={r['ID']:r for r in table('Item')};rewards=table('Reward');shop={r['ID']:r for r in table('ShopItemCfg')};packs=table('Pack')
off_path=R/'数值配置_v1_1502/整活动价值复核/官方完整道具价值摘录.json';off=json.loads(off_path.read_text(encoding='utf-8'))
meta=json.loads((R/'数值配置_v1_1502/整活动价值复核/整活动价值复核.json').read_text(encoding='utf-8'))['official_source'];snapshot=Path(meta['path']);assert snapshot.exists() and hashlib.sha256(snapshot.read_bytes()).hexdigest()==meta['sha256']
value={};value_source={}
for iid in ['19003','52003','11004','165901','165902','165903','165904','165905']:
 assert isinstance(off[iid]['gems'],(int,float));value[iid]=float(off[iid]['gems']);value_source[iid]={'kind':'same_v1_official_20261030_snapshot','sheet_row':off[iid]['row'],'gems':value[iid]}
for iid,rid in [('55100','30021'),('55101','30023'),('55102','1000041')]:
 r=shop[rid];assert r['ItemID']==iid and r['ConsumeItem']=='1002' and r['IsOn']==r['Open']==r['Show']=='1';value[iid]=int(r['Price'])/int(r['BuyNum']);value_source[iid]={'kind':'current_diamond_shop_same_v1_anchor','row':r,'gems':value[iid]}
assert value['19003']==1000 and value['165905']==300 and value['55102']==15000
candidates=[]
for iid in ['4302','9201004','165905']:
 item=items[iid];assert item['UseEffect']=='20' and item['UseType']=='3' and item.get('IsDelete') in ['', '0']
 g=item['UseParameter'];rr=[r for r in rewards if r['RewardID']==g];assert rr
 contents=[]
 for r in rr:
  assert r['ItemType']=='1' and r['DropType']=='1' and r['DropPara']=='10000' and not r['MaxNum'];cid=r['ItemID'];qty=int(r['MinNum']);assert cid in value
  contents.append({'reward_row':r['ID'],'item_id':cid,'name':items[cid]['Name'],'quantity':qty,'unit_gems':value[cid],'option_value_gems':qty*value[cid]})
 gems=max(x['option_value_gems'] for x in contents);groups={r['RewardID'] for r in rewards if r['ItemID']==iid and r['ItemType']=='1'}
 pp=[{k:p[k] for k in ['ID','Name','IsOn','Content','Price']} for p in packs if p.get('Content') in groups and p.get('IsOn')=='1']
 entry={'item_id':iid,'name':item['Name'],'item_row':item,'reward_group':g,'select_exactly_one':True,'contents':contents,'unit_gems_same_v1_ledger':gems,'maximizing_options':[x for x in contents if x['option_value_gems']==gems],'existing_icon':item['DK_Icon'],'Reward_groups_containing_item_count':len(groups),'Reward_group_sample':sorted(groups)[:8],'enabled_Pack_reference_count':len(pp),'enabled_Pack_reference_sample':pp[:5],'live_deployment_or_inventory_verified':False,'exact_two_same_quantity':str(Fraction(int(value['19003']),int(gems))),'exact_three_same_quantity':str(Fraction(int(value['19003']*3),int(gems))),'fixed_integer_both_exact':(1000%int(gems)==0 and 3000%int(gems)==0)}
 candidates.append(entry)
assert [x['unit_gems_same_v1_ledger'] for x in candidates]==[15000,6400,300]
assert items['8501003']['UseParameter']==items['9201004']['UseParameter']=='85360'
current=table('Reward',SLOT);pool=[x for x in table('ActvSlotMachineReward',SLOT) if x['Group']=='103791'];total=sum(int(x['Weight']) for x in pool);assert total==1000000
book_groups={r['RewardID']:r for r in current if r['RewardID'] in ['379204','379205']};assert len(book_groups)==2
assert book_groups['379204']['ItemID']==book_groups['379205']['ItemID']=='19003' and book_groups['379204']['MinNum']=='1' and book_groups['379205']['MinNum']=='3'
weights=collections.Counter();n=collections.Counter()
for x in pool:
 if x['RewardID'] in book_groups:weights[x['RewardID']]+=int(x['Weight']);n[x['RewardID']]+=1
assert dict(weights)=={'379204':45000,'379205':3000}
book_per_draw=sum(Fraction(weights[g],total)*int(r['MinNum']) for g,r in book_groups.items());assert book_per_draw==Fraction(54,1000)
ev_source=R/'福箱期望返还_2042/福箱对老虎机_期望返还测算.json';ev=json.loads(ev_source.read_text(encoding='utf-8'));before=ev['slot']['EV_gems'];box=ev['box']['EV_gems'];assert abs(before-351.65368)<1e-8
# Only a transparent discussion sensitivity; no configuration changes are made.
fixed_delta=Fraction(45000,1000000)*(3*300-1000)+Fraction(3000,1000000)*(10*300-3000);after=before+float(fixed_delta)
exact_two=Fraction(2,3)*3*300+Fraction(1,3)*4*300;assert exact_two==1000 and 10*300==3000
sensitivity={'status':'hypothetical_not_selected_not_applied','material_bag_fixed_counts':[3,10],'two_same_value':900,'three_same_value':3000,'per_hit_two_same_change_fraction':-.1,'pool_EV_delta_gems_per_draw':float(fixed_delta),'pool_EV_gems_before':before,'pool_EV_gems_after':after,'pool_EV_change_fraction':after/before-1,'box_reference_EV_gems':box,'slot_vs_box_before':before/box-1,'slot_vs_box_after':after/box-1,'exact_EV_random_quantity_alternative':{'two_same_3bags_probability':'2/3','two_same_4bags_probability':'1/3','two_same_expected_gems':1000,'three_same_bags':10,'three_same_gems':3000,'pool_EV_delta':0,'not_implemented':'需用户确认随机数量；需核奖励展示及既有代码支持，当前不改概率/配置。'},'skin_cash_cost_reasoning':'候选内容均无老虎机币或勋章回流；若最终仅换此材料奖且不改礼包/供币/消费门槛，取皮采购输入不变。用户选定后仍按实际落表重新计算，当前不把推导写成新实测最低价。'}
stage=[r for r in current if r['RewardID'] in ['379302','379305'] and r['ItemID']=='19003'];store=[r for r in table('ActvExchange',SLOT) if r['ContentID']=='103791' and r['ChangeItem']=='19003'];assert len(stage)==2 and len(store)==1
live=json.loads((O/'官方价值表_本轮只读核验.json').read_text(encoding='utf-8'))
result={'created_at':datetime.datetime.now().astimezone().isoformat(),'phase':'先给候选，用户选择前不改配置','slot_ref':SLOT,'current_reference_ref':REF,'GPU':500,'valuation_policy':'与老虎机v1和福箱对比同一价册；自选箱取最大选项，不相加/不平均；面值不等于实付价或回收价。','official_snapshot':meta,'official_values_excerpt_path':str(off_path),'official_values_excerpt_sha256':hashlib.sha256(off_path.read_bytes()).hexdigest(),'live_official_sheet_read_succeeded':live['live_read_succeeded'],'live_official_sheet_read_note':'OAuth401 invalid_grant，未刷新实时报价；已明确用v1原20261030价册保持前后同口径。','unit_values':value,'unit_value_sources':value_source,'candidates':candidates,'same_contents_other_name':{'item_id':'8501003','name':items['8501003']['Name'],'same_pool':'85360','not_a_fourth_independent_candidate':True},'wood_price_sensitivity':{'normal_diamond_shop_row':'1000040','normal_wood_gems':400,'same_v1_wood_gems':300,'wood_20_normal_shop_gems':8000,'wine_box_same_v1_gems':6400,'wine_box_normal_wood_upper_scale_gems':8000,'note':'两种价尺分列；不把木板400临时混入同v1主列。'},'current_skillbook':{'official_unit_gems':1000,'two_same_reward':book_groups['379204'],'three_same_reward':book_groups['379205'],'result_weights':dict(weights),'result_row_counts':dict(n),'probability_two_same':.045,'probability_three_same':.003,'quantity_EV_per_draw':float(book_per_draw),'gem_EV_contribution_per_draw':54},'untouched_scope':{'stage_book_rewards':stage,'exchange_book_row':store,'SymbolDKs_second_slot_remains_empty':True,'shared_chest_contents_must_not_change':True},'hypothetical_sensitivity':sensitivity,'source_sha256':sources,'config_modified':False,'code_modified':False,'pushed':False,'merged':False,'deployed':False}
(O/'候选内容_估值_约束_证据.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
def flist(c):return '；'.join(x['name']+'（'+x['item_id']+'）×'+str(x['quantity']) for x in c['contents'])
rows='\n'.join('|'+c['name']+'（'+c['item_id']+'）|'+flist(c)+'，任选一项|'+str(int(c['unit_gems_same_v1_ledger']))+'|'+c['exact_two_same_quantity']+' / '+c['exact_three_same_quantity']+'|' for c in candidates)
detail='\n\n'.join('### '+c['name']+'（'+c['item_id']+'）\n\n- Item.UseEffect=20，UseParameter→Reward组'+c['reward_group']+'；原图标`'+c['existing_icon']+'`，不新出图。\n- 同v1最优选项估值：'+str(int(c['unit_gems_same_v1_ledger']))+'钻；最大项：'+', '.join(x['name']+'×'+str(x['quantity']) for x in c['maximizing_options'])+'。\n- 当前Reward配置中'+str(c['Reward_groups_containing_item_count'])+'组引用，启用Pack直接引用'+str(c['enabled_Pack_reference_count'])+'个；这是静态配置流通度，不是已核线上投放次数/持有量。' for c in candidates)
md=f'''# 主池技能书改养成宝箱：三候选（待用户选，不改配置）

leader/用户关心：箱内到底是什么、值多少、能否守住原技能书价值。

已找到3个现有道具。**用户选定前不改配置**；当前分支仍为`{SLOT}`，主池第2位仍是传奇技能书19003。若优先控制返还变化，165905英雄装备材料袋粒度最细；若优先“growthbox_select”宝箱表现，4302/9201004更接近，但价值明显高于原1/3本技能书，不能不换算就整箱替换。

## 可选道具与主估值

原基准：传奇技能书19003为**1000钻/本**，两同×1=1000钻，三同×3=3000钻。沿用本案v1与福箱对比的同一价册，1美元=500钻；以下是价值标尺，不是箱子可回收成钻或实际现金售价。

|候选|开出内容（全部）|每件估值：钻|严格等值所需数量：两同 / 三同|
|---|---|---:|---|
{rows}

**三个候选均不能用固定整数数量同时精确对齐1000/3000钻。** 表中分数只用于说明约束，不能直接写进Reward整数数量；不把近似值说成严格不变。

## 怎么选、数量有什么代价

- **英雄装备材料袋165905（300钻）**：是“袋”而非宝箱名称，原图标也沿用系统。固定两同3袋/三同10袋可将三同对齐3000钻，两同变900钻（−10%）；整个单抽共同24钻标尺EV由{before:.8f}降到{after:.8f}钻，**−1.2797%**，这是未实施的小幅降值备选，须用户确认。若要求期望严格不变，可讨论两同3袋/4袋按2:1随机、三同固定10袋，期望1000/3000不变；这会引入数量随机及展示核验，未经确认不落配置。
- **养成材料自选宝箱4302（15000钻）**：是使用此前`growthbox_select`图标的现有道具之一。保护液55102在当前Shop1000041为15000钻/件，故不能沿旧6000钻。两同只值1/15箱、三同1/5箱，整箱数量没解；若用户选它，还需另拍投放方式，不能擅改概率或新建小箱，也不能修改共享箱内容。
- **酒窖自选箱9201004（6400钻，同v1）**：同样使用growthbox_select图标，五项养成任选一项，没有保护液；最贵为8小时通加=6400钻。内容与深海自选箱8501003同Reward85360，不把同内容另包装冒充第四个独立选择。若以常规木板400钻/件而非v1所用300钻标尺，木板×20为8000钻；此敏感性单列，主比较不混价尺。

## 估值依据与限制

- 配置来自已fetch的origin/dev_festival固定SHA`{REF}`：Item→Reward组选项→子道具，至少两层。Shop30021木板300钻（限50）、30023神秘金属600钻（限20）、1000041保护液15000钻；三行均IsOn/Open/Show=1、ConsumeItem1002。
- 技能书1000、信物5000、1小时通加800、装备石30钻/颗：沿用本案原官方价册快照（2026-10-30；Sheet道具表，技能书row708、装备石row1529～1532、材料袋row1533）。袋内四种石均10×30=300；价表袋自身300也交叉一致。
- 本轮尝试只读刷新官方价表遇401 invalid_grant，**没有取得实时价表**；使用原价册是为与现有v1同口径，不冒称新抓到官方当前价。原快照SHA和所有配置blob哈希见[完整证据](候选内容_估值_约束_证据.json)。未定价项不补零。
- 同v1面值与纯直购成交价另一本账，不能临时混用50钻木板/125钻金属等成交值压低宝箱。现役Shop30018的一小时400钻也不临时替换原v1的800面值，以免把“换道具”误做成整本价册改价。

{detail}

## 若用户选定，才执行的配置范围

1. 只换ActvSlotMachine103791.SymbolItems第2位；SymbolDKs第2位继续空串，回落新候选原道具图标，不新出图。
2. 仅主池两同Reward379204（当前19003×1）与三同379205（19003×3），以及确有必要的专属奖励数量结构。两同15行合计45000/百万=4.5%，三同1行3000/百万=0.3%，原贡献54钻/抽；外层概率不擅自改变。
3. **阶段Reward379302技能书×1、379305技能书×2和兑换3791009技能书×1/20勋章限300均不动**。不改共享候选宝箱的内容组1506/85360/1501。
4. 用户选定并确认整数/随机量方案后，再实配、导表、独立复核，重算单抽EV、同福箱返还比，以及普通皮/私密皮全渠道最低花费。候选均不产老虎机币/勋章；若其它供币、礼包、消费门槛不动，采购输入不变，但当前不把推导当作已实测新最低价。

## 待用户拍板

选哪一个实际道具；是否接受材料袋两同900钻的小幅降值，或接受数量随机以保持期望等值。若选高价自选箱，需要额外确定如何解决整箱不能等值的问题；这不在本轮自动决策范围。

本轮只写候选与证据，配置、代码、MR源分支、环境均未修改。后续验收按实际选定方案，不把这里的假设敏感性写成现行配置。
'''
(O/'养成宝箱三候选_待选.md').write_text(md,encoding='utf-8')
assert git('rev-parse','HEAD').decode().strip()==SLOT and not git('status','--porcelain').strip()
print(json.dumps({'candidates':[{'id':c['item_id'],'name':c['name'],'value_gems':c['unit_gems_same_v1_ledger'],'quantity_two':c['exact_two_same_quantity'],'quantity_three':c['exact_three_same_quantity']} for c in candidates],'pool_book_EV_gems':54,'fixed_bag_sensitivity':sensitivity,'config_modified':False},ensure_ascii=False))
