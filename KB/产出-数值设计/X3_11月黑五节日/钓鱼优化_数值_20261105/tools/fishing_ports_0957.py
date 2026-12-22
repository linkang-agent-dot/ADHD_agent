"""Bind 09:57 handoff numbers to e8's existing API; never mutate the worktree."""
from pathlib import Path
import csv,json,hashlib,subprocess,copy
import markdown
from bs4 import BeautifulSoup
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'收口_20261110/既有配置口_0957'
WT=Path(r'C:\x3p-wt-fishing-opt-20261105')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 OUT.mkdir(parents=True,exist_ok=True);src=WT/'gdconfig/tsv/ActvFishingGameOrderRule__ActvFishingGameOrderRule.tsv';raw=src.read_bytes();a=csv.reader(raw.decode('utf-8-sig').splitlines(),delimiter='\t')
 for _ in range(6):h=next(a)
 ix=[(i,k) for i,k in enumerate(h) if k and not k.startswith('列')];rows={r[0]:{k:r[i] for i,k in ix if i<len(r) and r[i]} for r in a if r and r[0].isdigit()}
 values={4:[70,28,2,0],5:[55,40,4,1],6:[35,55,8,2]};out=[]
 for i,n in [(26,34),(27,68),(28,135)]:
  assert rows[str(i)]['RuleKind']=='TARGET_COMPLETE_REWARD' and int(rows[str(i)]['OrderQuality'])==i-25
  out.append({'ID':i,'field':'RewardOutcomeJson','old_value':rows[str(i)]['RewardOutcomeJson'],'value':json.dumps([{'itemID':9201077,'count':n,'weight':1}],separators=(',',':')),'coin':n,'coin_usd':n*.048,'scope':'整数鱼币，集齐发一次，不乘1%或新增转换字段'})
 for i,weights in values.items():
  assert rows[str(i)]['RuleKind']=='FISH_QUALITY_WEIGHT'
  for q,n in enumerate(weights,1):out.append({'ID':i,'field':f'FishQuality{q}Weight','old_value':int(rows[str(i)][f'FishQuality{q}Weight']),'value':n,'scope':'相对权重，不是归一化概率'})
 code=WT/'server/GameServer.Hotfix/PlayerMeta/Activity/FishingGame/FishingGameRules.cs';text=code.read_text('utf8');assert 'TargetRewards(string kind, int quality)' in text and 'OrderQuality == quality' in text
 hit=[json.loads(rows[str(i)]['RewardOutcomeJson'])[0]['count'] for i in [19,20,21]]
 assert hit==[11,22,45] and '命中奖励与集齐奖励都传本轮档位' in text
 assert src.read_bytes()==raw,'worktree changed during read; retry with a fresh snapshot'
 d={'status':'EXISTING_PORT_HANDOFF_VALUES','source_commit':subprocess.check_output(['git','-C',str(WT),'rev-parse','HEAD']).decode().strip(),'source_path':str(src),'source_sha256':hashlib.sha256(raw).hexdigest(),'rules_code_sha256':sha(code),'table':'ActvFishingGameOrderRule__ActvFishingGameOrderRule','values':out,'coin_usd':.048,'conversion_fields_selected':False,'reuses_26_28_for_hits':False,'target_hit_current':hit,'target_hit_key':'round quality1/2/3, no hit ordinal','target_complete_key':'round quality1/2/3','requires_recalibration':True,'configuration_written':False,'numeric_budget_basis':'集齐34/68/135整数币；最新e8命中每次按轮品质11/22/45，基础合计33/66/135，基础占49.25%/49.25%/50%，满足50/50允许±2%的取整口径。整期/逐级对齐需重算。'}
 (OUT/'行号_字段_正式值.json').write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf8')
 md='# 09:57 既有配置口：行号 → 字段 → 交接值\n\n'
 md+='本轮只使用 e8 已实现的配置口，**集齐直接发34／68／135整数鱼币**，不加PointCoinBp／TargetCoinBp，不再把26／27／28复用为命中奖励。币价仍为$0.048/鱼币。本表覆盖09:51的新增字段、按命中序号查奖和小数币执行映射；此前80策略校准结果仅对应已撤出的候选，不能套到本表。\n\n'
 md+='## 集齐奖励：直接给e8填这三行\n\n表：`ActvFishingGameOrderRule__ActvFishingGameOrderRule.tsv`。RuleKind均为`TARGET_COMPLETE_REWARD`；OrderQuality分别1／2／3；MatchCount保持现有0。只修改RewardOutcomeJson的count，itemID及weight保持。\n\n'
 md+='| 行ID | 本轮档位 | 字段 | 占位 → 交接值 | 集齐价值 |\n|---|---|---|---|---|\n'
 for i,n in [(26,34),(27,68),(28,135)]:md+=f'| {i} | {dict(zip([26,27,28],["稀有","史诗","传说"]))[i]} | RewardOutcomeJson[0].count | {dict(zip([26,27,28],[200,400,800]))[i]} → **{n}** | ${n*.048:.3f} |\n'
 md+='\n“占位”取09:57派送的200／400／800；复核时e8工作树已落为34／68／135，本窗未重复修改。JSON可直接复制，不能把`.count`当作独立TSV列：\n\n'
 for z in out[:3]:md+=f'行 {z["ID"]}：\n```json\n{z["value"]}\n```\n\n'
 md+='依据：沿已有约五五分预算的集齐部分34／68／135，替换200／400／800占位；本轮不擅加1%折损。第三种命中还会另领其自己的基础命中奖励，集齐币不是把第三种基础奖覆盖掉。\n\n'
 md+='## 目标抽取权重：4／5／6行\n\n| 行ID | 本轮品质 | FishQuality1Weight 稀有 | FishQuality2Weight 史诗 | FishQuality3Weight 传说 | FishQuality4Weight 非凡 |\n|---|---|---|---|---|---|\n| 4 | 稀有轮 | **70** | **28** | **2** | **0** |\n| 5 | 史诗轮 | **55** | **40** | **4** | **1** |\n| 6 | 传说轮 | **35** | **55** | **8** | **2** |\n\n'
 md+='相较原占位的传说／非凡权重20/0、30/10、40/20，分别下调至2/0、4/1、8/2。前两列一并给全，避免只改后两列后分母混用。已解锁、仍有未选鱼的品质内归一化；0权重通常不抽，代码在可选品质权重和全为0时会回退，不能表述为所有状态下绝对禁出。轮品质抽取1/2/3行RandomWeight保持100／50／10。读取工作树时4/5/6已是本矩阵，本窗没有再次修改。\n\n'
 md+='## 最新命中奖励与约五五分：不需要新增命中序号\n\n已复核e8新提交`6f4835490a8`：命中和集齐都按本轮档位读取；第1/2/3次打勾发相同基础奖。此前读取旧代码时的“命中按鱼品质20/40/80/160”已被此提交覆盖。\n\n| 本轮品质 | 命中行ID | 每次基础币 | 3次基础合计 | 集齐币 | 基础／集齐占比 | 整轮币 |\n|---|---|---|---|---|---|---|\n| 稀有 | 19 | 11 | 33 | 34 | 49.25%／50.75% | 67 |\n| 史诗 | 20 | 22 | 66 | 68 | 49.25%／50.75% | 134 |\n| 传说 | 21 | 45 | 135 | 135 | 50%／50% | 270 |\n\n相对原11/11/12、22/22/23拆分，稀有和史诗整轮各少1币；基础占比最大偏离50%约0.75个百分点，符合用户允许±2%的近似比例。无需再新增按命中序号读取，22旧第4档不会被本轮1～3档调用，26～28专作完成不能复用。第三次基础奖与完成奖同时发，均是整数币。\n\n'
 md+='## 现有代码与测算边界\n\n- ×5／×10已批内逐条，最高竿手动10、自动每次1按用户已定口径；本窗不重复要求开发。\n- 09:51的普通5000bp／目标100bp、免费BP14币、逐礼包新增币校准，**不是本次现有码口下的正式发币方案**；旧7×2048路径、最差相邻-4.71%及+2.73%对齐数字不得当当前结果。还需基于直接整数奖励重算，不能说表已经满足逐级返还和福箱同预算对齐。\n- e8当前默认渔场已改为21760002；旧模型Farm21760001不是当前渔场证据。后续重算应读取新默认渔场，不能只改一列奖励后沿用旧路径数字。\n\n'
 md+='**交付状态：6行具体交接数已列出，命中/完成近似五五通过；本窗只改文档，不改TSV或游戏代码。整期投放与逐级返还对齐仍待按现有口重算，不作为本表已通过项。**\n'
 (OUT/'行号_字段_正式值.md').write_text(md,encoding='utf8')
 p=ROOT/'正式值_给98_20261109.html';s=BeautifulSoup(p.read_text('utf8'),'html.parser');old=s.select_one('#panel-ports0957')
 if old:old.decompose();s.select_one('#tab-ports0957').decompose()
 nt=copy.copy(s.select_one('#tab-basis'));nt['id']='tab-ports0957';nt['aria-controls']='panel-ports0957';nt.string='09:57 现有码口 / 正式行值';s.select_one('#tab-basis').insert_after(nt)
 body=BeautifulSoup(markdown.markdown(md,extensions=['tables','fenced_code']),'html.parser')
 for t in body.select('table'):t.wrap(body.new_tag('div',attrs={'class':'table-wrap'}))
 content=str(body);panel=s.new_tag('article',attrs={'id':'panel-ports0957','role':'tabpanel','aria-labelledby':'tab-ports0957'});panel.append(body);s.select_one('#panel-basis').insert_after(panel)
 oldtab=s.select_one('#tab-quality0951')
 if oldtab:oldtab.string='09:51候选（撤执行映射）'
 for key in ['quality0951','basis','emission','target','paths','experience','exchange']:
  pp=s.select_one('#panel-'+key)
  if pp and not pp.select_one('.ports0957-note'):
   note=s.new_tag('blockquote',attrs={'class':'ports0957-note'});note.string='09:57现有码口覆盖：26/27/28为集齐整数34/68/135，4/5/6目标权重见新页；旧1%转换与命中行映射不执行，旧路径对齐不适用于当前接口。';pp.insert(0,note)
 for sc in s.find_all('script'):
  if sc.get('type')!='application/json' and 'show(i<0?' in sc.get_text():sc.string=sc.get_text().replace("t.id==='tab-quality0951'","t.id==='tab-ports0957'")
 tag=s.select_one('#ports0957-model')
 if tag:tag.decompose()
 tag=s.new_tag('script',attrs={'id':'ports0957-model','type':'application/json'});tag.string=json.dumps(d,ensure_ascii=False).replace('</',r'<\/');s.append(tag)
 s.title.string='钓鱼数值｜09:57现有配置口';s.select_one('header h1').string=s.title.string
 s.select('header p')[0].string='1鱼币＝1勋章＝$0.048；目标奖直接发整数币，无新增转换系数；首次只返饵、不加成。'
 s.select('header p')[-1].string='当前交接：26/27/28集齐34/68/135整数币；目标权重三档；5/10逐条、最高手动10自动1。旧转换候选撤执行，现有口下整期对齐待重算。'
 style=s.select_one('#ports0957-css')
 if not style:style=s.new_tag('style',attrs={'id':'ports0957-css'});s.append(style)
 style.string='pre{white-space:pre-wrap;overflow-wrap:anywhere;max-width:100%;box-sizing:border-box}code{overflow-wrap:anywhere}'
 p.write_text(str(s),encoding='utf8');css=s.style.get_text()+style.string;(OUT/'既有配置口_单文件.html').write_text('<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>09:57既有配置口</title><style>'+css+'</style><main><article>'+content+'</article></main></html>',encoding='utf8')
 mp=ROOT/'正式值_给98_20261109.md';snap=OUT/'历史主文_0951.md'
 if not snap.exists():snap.write_bytes(mp.read_bytes())
 mp.write_text(md+'\n\n<details><summary>历史候选（旧转换/行映射不执行）</summary>\n\n'+snap.read_text('utf8')+'\n</details>\n',encoding='utf8')
 policy=ROOT/'收口_20261109/ACTIVE_NUMERIC_POLICY.json';v=json.loads(policy.read_text('utf8'));v.update(revision='EXISTING_PORTS_0957',renderer='tools/fishing_ports_0957.py',current_model='../收口_20261110/既有配置口_0957/行号_字段_正式值.json',current_scope='完成26/27/28=34/68/135整数币，命中19/20/21按轮档11/22/45，近似50/50在±2%内；权重4/5/6；不新增转换字段。现口整期及逐级对齐待重算',conversion_fields_selected=False,downstream_results_valid=False,emission_budget_candidate=False,emission_candidate_scope='09:51转换及SKU拟合对齐撤出执行，当前源口不兼容；旧模型只历史',highest_auto_coin_ev=None,highest_auto_usd_ev=None);policy.write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf8')
 assert src.read_bytes()==raw
 print(json.dumps({'rows':len(out),'source_unchanged':True,'html_sha256':sha(p)},ensure_ascii=False))
if __name__=='__main__':main()
