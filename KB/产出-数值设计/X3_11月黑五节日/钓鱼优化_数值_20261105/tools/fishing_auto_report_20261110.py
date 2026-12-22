"""Present effective highest-rod auto policy; frozen historical models are retained."""
from pathlib import Path
import json,hashlib,markdown,re
from bs4 import BeautifulSoup
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'收口_20261109/最高竿自动逐条_2039'
def table(h,rows):return '| '+' | '.join(h)+' |\n| '+' | '.join(['---']*len(h))+' |\n'+'\n'.join('| '+' | '.join(map(str,r))+' |' for r in rows)+'\n\n'
def report(d):
 f=d['farms']['21760001'];b='## 最高竿：自动逐条连续钓（20:39用户已定）\n\n'
 b+='**$49.99最高竿改为自动钓鱼：跳过动画，每次消耗1饵、钓1条并独立结算，连续进行，鱼饵不足或玩家停止即止。取消一次50条批量。×5／×10竿按原规则保留。**最高竿与单条手动共用普通鱼币、目标命中、集齐刷新和首获返饵的结算；自动只省操作和动画，不打包或吞掉中间轮次。\n\n'
 b+='沿已定倍率，**普通Point币×2，三目标奖励不乘竿倍率，首次奖励仍只返饵且不加成**。因此最高自动不等于把“普通＋目标总收益”粗暴乘2；它等于免费单条的目标收入，加两倍普通Point收入。若以后要让三目标也吃加成，是另一项改奖励决定，本轮没有擅自加入。\n\n'
 b+='### 1. 同一底数推导，不用两次随机误差判断自动优劣\n\n'
 b+='引用独立基础表4同一条免费竿序列：普通'+f"{f['point']:.9f}"+'币、命中'+f"{f['hit']:.9f}"+'币、集齐'+f"{f['complete']:.9f}"+'币/饵。最高自动只把普通部分乘2，目标抽取、钓到、打勾与下一轮刷新都与单条一致；因此在相同鱼序列下，目标所得严格相同，最高币数逐条不低于免费，而不是依赖两个独立MC均值的大小。\n\n'
 b+=table(['口径（满级、无首获返饵）','普通币/饵','命中币/饵','集齐币/饵','总币/饵','USD/饵','按$4.99/25饵毛成本返还'],[['免费竿·单条',f"{f['point']:.6f}",f"{f['hit']:.6f}",f"{f['complete']:.6f}",f"{f['free_coin']:.6f}",f"${f['free_usd']:.8f}",f"{f['free_usd']/(4.99/25):.2%}"],['最高竿·自动（新）',f"{2*f['point']:.6f}",f"{f['hit']:.6f}",f"{f['complete']:.6f}",f"{f['auto_coin']:.6f}",f"${f['auto_usd']:.8f}",f"{f['auto_usd']/(4.99/25):.2%}"],['最高竿·同倍率单条手动',f"{2*f['point']:.6f}",f"{f['hit']:.6f}",f"{f['complete']:.6f}",f"{f['auto_coin']:.6f}",f"${f['auto_usd']:.8f}",'与自动严格同口径'],['旧最高竿·50条（已撤出新权益）','—','—','—',f"{f['old50_coin']:.6f}",f"${f['old50_usd']:.8f}",f"{f['old50_usd']/(4.99/25):.2%}"]])
 b+=f"新最高自动＝2×{f['point']:.9f}＋{f['hit']:.9f}＋{f['complete']:.9f}＝{f['auto_coin']:.6f}币/饵＝${f['auto_usd']:.8f}；比免费单条高{f['auto_coin']/f['free_coin']-1:.2%}。旧50批为8.174780币/$0.39238944，现自动提高{f['auto_coin']/f['old50_coin']-1:.2%}，旧50行只作历史差异。鱼币仍1币=$0.048，单饵毛成本仍是基础表5的实付÷包内饵，未扣钻/VIP。\n\n"
 b+='以上三目标金额来自基础表现配置20/40/80/160命中＋集齐200，**不是把新50/50奖励或1%换币候选当作已生效**。自动逐条等于手动逐条这一性质，对50/50也成立，后面的配对账用原50/50专门验证了该性质。基础表原文件保留80583a2事实；主表自动行是从其单条数据推导的新设计，不伪称旧代码已经逐条自动。\n\n'
 b+='### 2. 各等级：目标奖励不再被50条批量截断\n\n'
 b+=table(['等级','免费单条币/饵','新最高自动币/饵','旧最高50批币/饵（历史）','自动USD/饵','自动毛返还（$0.1996/饵）','每轮平均饵数：单条＝自动'],[[x['level'],f"{x['free_coin']:.5f}",f"{x['auto_coin']:.5f}",f"{x['old50_coin']:.5f}",f"${x['auto_coin']*.048:.6f}",f"{x['auto_coin']*.048/.1996:.2%}",f"{x['round_bait']:.2f}"] for x in d['levels']])
 b+='各等级表与满级主表分别引用基础表perlevel和steady的原始样本，样本数/随机种子不同；不把它们微小差异当玩法变化。每行自动与该行免费共用底数，普通翻倍、目标完全相同，故不再出现“自动基础目标收益反而低于单条”的采样假象。第二渔场目标为0的原有问题仍属于基础表#4，不在本次自动改动里假装修好。\n\n'
 b+='### 3. 按现有各包毛成本重算返还率\n\n'
 b+=table(['来源包','实付／饵数','每饵毛成本','免费单条返还','最高自动返还'],[[x['sku']+' '+x['name'],f"${x['cash']:.2f}／{x['bait']}",f"${x['gross_cost']:.6f}",f"{x['free_return']:.2%}",f"{x['auto_return']:.2%}"] for x in d['costs']])
 b+='这是基础表5的同口径更新：分子仅普通＋目标鱼币的稳态价值，不含包内钻/VIP、首获、榜、拼图等；分母整包实付全归到饵，只是上限毛成本，不是完整礼包/活动ROI。BP轨道还带材料，不在本表强行把价格摊成一个独立饵价。\n\n'
 b+='### 4. 同种子配对验证，×5／×10不动\n\n'
 b+=table(['离线检查','结果'],[[x['name'],'通过' if x['passed'] else '失败'] for x in d['paired_checks']])
 b+=table(['同预算隔离场景','实付','鱼数','原50/50币','完成轮数','结算次数'],[[{'old_manual':'旧手动单条（最高竿）','new_auto':'新最高自动','old50':'旧最高50批（仅对照）','no_bonus':'新单条，倍率关闭验证'}[name],f"${x['cash']:.2f}",f"{x['fish']:.2f}",f"{x['coin']:.2f}",f"{x['rounds']:.2f}",f"{x['actions']:.2f}"] for name,x in d['paired_paths'].items()])
 b+='每场128人；新自动与旧同倍率单条手动，在同一随机种子下逐人现金、鱼数、普通币、目标币、首获、BP、库存、购买和轮数都完全一致。关闭倍率时只有普通币减半，目标与首返不变；×5/×10各自的整条状态账与原模型一致。这是本轮离线数值规则验证，**不是游戏自动功能实机验收**。'+d['regression_scope']+'。\n\n'
 b+='### 5. 既有礼包提案不扣饵，当前自动下的ROI重估\n\n'
 b+='本次用户改的是最高竿权益，没有要求削减BP或存罐奖励。故保留上一轮51/89/326与115/288/573等候选饵量，在新的最高自动EV下重估稳态已知部分。罗盘V=$1/VIP旧面值及外显未估的限制保持；以下仍是情景，不是最终等ROI或整活动收益。\n\n'
 b+=table(['模块','保持的额外饵量','实付','原50批稳态ROI（历史）','新自动稳态ROI'],[[x['module'],x['bait'],f"${x['cash']:.2f}",f"{x['old_roi']:.5f}×",f"{x['new_roi']:.5f}×"] for x in d['linked_fixed_rewards']])
 b+=f"每日额外5饵若以后获批，在新自动下的稳态鱼币价值为5×${f['auto_usd']:.8f}＝${5*f['auto_usd']:.8f}，不是旧$1.9619472。礼物数量不变，但旧50批条件下的体验曲线、BP/新罐整期路径和39档发币候选尚不能直接当新自动全过程结果；这些旧页已标出边界，组合方案确认后再统一联算。\n\n"
 b+='### 6. 43接手：连续自动不是把50条改成1条后就结束\n\n'
 b+=table(['位置','新规则与注意点'],[['最高竿权益/按钮/说明','文案“自动钓鱼、跳过动画”，不再卖“一次50条”；×5/×10的礼包、判定区、加成不改'],['跨端FishingGameRodRules/CatchLimit','automatic路径每次只允许1条；手动×5/×10按原规则。805表里实际只有MaxCatchCount，没有AutoMaxCatchCount字段；该字段同时参与手动上限，不能简单把最高MaxCatchCount改1误伤手动能力'],['连续循环','一条扣饵→普通币→目标勾选/集齐→刷新下一轮→首获可领标记等完成后，再检查余饵与停止标记开下一条；最高自动跳过小游戏/动画'],['倍率字段','已定最高普通Point×2写ScoreBonusBp10000；FishCoinBonusBp不读，不能填错。目标/首返不乘竿'],['辅助与停止','辅助按单条手动同规则消耗；不能默认1辅助覆盖原50条。停止后不再扣下一饵，断线/重试必须幂等，不能并发多条导致重复结算'],['验收','同一鱼序列下自动＝同竿手动单条；重复目标与本条集齐后下一条可入新轮；余饵1/0、停止重开、×5/×10原样、BP/拼图只按实际耗饵、R2100到期回收不当钓鱼']])
 b+='用户决策来源：`钓鱼优化方向_讨论记录_20261105.md` §13。没有新增礼包或道具ID，不涉及新号段分配。最高真皮肤/全购同款权益、判定区与重量下限按此前已定保留。本轮改文档、自动规则离线模型和主表；TSV、游戏代码、资源、导表/部署均未改。\n'
 return b
def integrate():
 if not (OUT/'自动竿模型.json').exists():return
 d=json.loads((OUT/'自动竿模型.json').read_text(encoding='utf-8'));md=report(d);p=ROOT/'正式值_给98_20261109.html';s=BeautifulSoup(p.read_text(encoding='utf-8'),'html.parser');basis=s.select_one('#panel-basis')
 for key in ['tab-auto','panel-auto','auto-policy-note']:
  if s.select_one('#'+key):s.select_one('#'+key).decompose()
 tab=s.new_tag('button',attrs={'id':'tab-auto','role':'tab','aria-controls':'panel-auto'});tab.string='最高竿·自动（已定）';s.select_one('#tab-basis').insert_after(tab)
 body=BeautifulSoup(markdown.markdown(md,extensions=['tables']),'html.parser')
 for t in body.find_all('table'):t.wrap(body.new_tag('div',attrs={'class':'table-wrap'}))
 htmlbody=str(body);panel=s.new_tag('article',attrs={'id':'panel-auto','role':'tabpanel','aria-labelledby':'tab-auto'});panel.append(body);basis.insert_after(panel)
 note=s.new_tag('blockquote',attrs={'id':'auto-policy-note'});note.string='20:39用户已定：最高竿改自动逐条、每次1饵1鱼独立结算，取消50批。下方最高自动行和返还列由基础表单条底数推导；原805基础文件只保留旧实现事实。×5/×10不改。当前自动8.46864币/$0.40649472每饵，普通×2、目标与首返不加成。';basis.insert(0,note)
 for h in basis.find_all(['h2','h3']):
  if '单条／×5／×10／×50' in h.get_text():h.string='单条／×5／×10／最高自动：源表底数＋20:39自动推导'
  if h.get_text().startswith('表4-A'):h.string='表4-A 单饵期望：基础配置与新自动权益对照（自动行非代码现值）'
 for tr in basis.find_all('tr'):
  c=tr.find_all(['th','td'])
  if len(c)==9 and '跳过动画竿（50条/批）' in c[1].get_text():
   farm='21760001' if '碧海' in c[0].get_text() else '21760002';f=d['farms'][farm];values=['最高竿·自动（新设计，逐条）',f"{f['point']:.3f}",f"{f['hit']:.3f}",f"{f['complete']:.3f}",f"{f['free_coin']:.3f}",f"${f['free_usd']:.4f}",f"{f['auto_coin']:.5f}",f"${f['auto_usd']:.8f}"]
   for cell,v in zip(c[1:],values):cell.string=v
  elif len(c)==9 and c[0].name=='th' and '合计鱼币/饵：现配置' in c[5].get_text():c[5].string='合计币/饵：源表×1，自动行推导';c[6].string='USD/饵：源表×1，自动行推导'
  elif len(c)==10 and c[0].name=='th' and '返还率' in c[-1].get_text():c[-1].string='返还率：新最高自动×2（8.46864币/饵）'
  elif len(c)==10 and c[0].name=='td' and re.match(r'49030\d+',c[0].get_text()):
   price=float(c[1].get_text().replace('$',''));bait=int(c[3].get_text());c[-1].string=f"{d['farms']['21760001']['auto_usd']/(price/bait):.2%}"
  elif len(c)==7 and '合计（跳过动画竿×50）' in c[-1].get_text():c[-1].string='合计（最高竿·自动，普通×2）'
  elif len(c)==7 and c[0].name=='td' and re.match(r'Lv\d',c[0].get_text()):
   lv=int(re.search(r'Lv(\d+)',c[0].get_text()).group(1));c[-1].string=f"{d['levels'][lv-1]['auto_coin']:.5f}"
  elif len(c)==9 and '跳过动画竿同N' in c[-1].get_text():c[-1].string='最高竿·自动同N（普通×2）币/饵'
  elif len(c)==9 and c[0].name=='td' and c[0].get_text().isdigit():
   row=next((x for x in d['newplayer'] if x['n']==int(c[0].get_text())),None)
   if row:c[-1].string=f"{row['auto_coin_per_bait']:.5f}"
 for q in basis.find_all('p'):
  if '跳过动画竿反而' in q.get_text():q.string='旧805的50批损失不再作为新权益：新最高自动按相同单条序列结算，普通Point×2，约8.46864币/饵＝$0.40649472；其他三目标/首返不加成。'
 for q in basis.find_all('li'):
  if '跳过动画竿反而' in q.get_text():q.string='旧50批的历史值约8.17币/$0.392；20:39最高自动逐条改为8.46864币/$0.40649472。自动行×1列仅无加成设计对照，不是旧50批代码现值。'
  elif '一批50条' in q.get_text():q.string='新最高自动每条独立结算，新号同N列亦按免费单条的相同鱼序列推导普通×2，不再引用旧50批吞目标的结果。'
 warning='20:39覆盖说明：最高竿已改自动逐条。本页涉及原50批最高竿的EV/整期路径仅作上一轮对照，不能当新自动全过程；原赠饵候选数量未扣减，新自动稳态ROI重估见“最高竿·自动（已定）”。未改游戏实现。'
 for key in ['bp','piggy','daily','puzzle','emission','paths','experience','exchange','diff']:
  a=s.select_one('#panel-'+key);n=s.new_tag('blockquote',attrs={'class':'auto-supersession-note'});n.string=warning;a.insert(0,n)
 data=s.select_one('#fishing-emission-budget-combined');model=json.loads(data.string);model['auto_rod_policy']=d;data.string=json.dumps(model,ensure_ascii=False).replace('</',r'<\/');s.style.string+='\n#panel-auto table{min-width:1100px}\n';p.write_text(str(s),encoding='utf-8')
 (OUT/'自动竿方案.md').write_text(md,encoding='utf-8');sp=OUT/'最高竿自动逐条_单文件.html';sp.write_text('<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>最高鱼竿｜自动逐条结算</title><style>'+s.style.string+'main{max-width:1440px;margin:auto;padding:24px}article{overflow:visible}article table{min-width:1100px}</style><main><article>'+htmlbody+'</article></main><script id="fishing-auto-model" type="application/json">'+json.dumps(d,ensure_ascii=False).replace('</',r'<\/')+'</script></html>',encoding='utf-8')
 m=ROOT/'正式值_给98_20261109.md';txt=m.read_text(encoding='utf-8');mark='# 附：18:46基线（不含上方新投放参数）';assert mark in txt;txt=txt.replace(mark,md+'\n\n'+mark+'\n\n> 20:39最高竿已定自动逐条。以下旧50批期末路径只作历史对照；主表的自动行是源单条推导，非旧代码已生效。\n',1)
 lines=[]
 for line in txt.splitlines():
  cells=[x.strip() for x in line.split('|')[1:-1]] if line.startswith('|') else []
  if len(cells)==9 and '跳过动画竿（50条/批）' in cells[1]:
   f=d['farms']['21760001' if '碧海' in cells[0] else '21760002'];cells[1:]=['最高竿·自动（新设计，逐条）',f"{f['point']:.3f}",f"{f['hit']:.3f}",f"{f['complete']:.3f}",f"{f['free_coin']:.3f}",f"${f['free_usd']:.4f}",f"{f['auto_coin']:.5f}",f"${f['auto_usd']:.8f}"];line='| '+' | '.join(cells)+' |'
  elif len(cells)==9 and cells[0]=='渔场' and '合计鱼币/饵：现配置' in cells[5]:
   cells[5]='合计币/饵：源表×1，自动行推导';cells[6]='USD/饵：源表×1，自动行推导';line='| '+' | '.join(cells)+' |'
  if len(cells)==10 and re.match(r'49030\d+',cells[0]):
   cells[-1]=f"{d['farms']['21760001']['auto_usd']/(float(cells[1].replace('$',''))/int(cells[3])):.2%}";line='| '+' | '.join(cells)+' |'
  elif len(cells)==10 and '返还率' in cells[-1]:
   cells[-1]='返还率：新最高自动×2（8.46864币/饵）';line='| '+' | '.join(cells)+' |'
  if len(cells)==7 and '合计（跳过动画竿×50）' in cells[-1]:
   cells[-1]='合计（最高竿·自动，普通×2）';line='| '+' | '.join(cells)+' |'
  elif len(cells)==7 and re.match(r'Lv\d',cells[0]):
   lv=int(re.search(r'Lv(\d+)',cells[0]).group(1));cells[-1]=f"{d['levels'][lv-1]['auto_coin']:.5f}";line='| '+' | '.join(cells)+' |'
  if len(cells)==9 and '跳过动画竿同N' in cells[-1]:
   cells[-1]='最高竿·自动同N（普通×2）币/饵';line='| '+' | '.join(cells)+' |'
  elif len(cells)==9 and cells[0].isdigit():
   row=next((x for x in d['newplayer'] if x['n']==int(cells[0])),None)
   if row:cells[-1]=f"{row['auto_coin_per_bait']:.5f}";line='| '+' | '.join(cells)+' |'
  if line.startswith('## 表4-A'):line='## 表4-A 基础配置与新自动权益对照（自动行为推导，非旧代码现值）'
  lines.append(line)
 txt='\n'.join(lines)+'\n'
 intro='> **20:39最高竿新口径：自动逐条，不再50批；当前单饵8.46864币/$0.40649472。下方前轮BP/罐/路径的最高50批EV及全过程数只作上一轮审核对照，当前自动重估见本稿“最高竿：自动逐条连续钓”一节。赠饵候选数量保持，不因权益提高削奖。**\n\n'
 pos=txt.index('\n\n')+2;txt=txt[:pos]+intro+txt[pos:]
 txt=txt.replace('- 现配置下买竿不多给币：跳过动画竿反而因为批量结算降到5.05币/饵；按11-09倍率落表后最高竿≈8.17币/饵≈$0.392。','- 旧50批实现的历史值：最高竿按×2约8.17币/饵≈$0.392；20:39新自动逐条为8.46864币/饵＝$0.40649472。表中自动行的×1列仅为无加成设计对照，不是旧50批代码现值。')
 txt=txt.replace('- 跳过动画竿在前期吃亏最大：一批50条最多推进一轮目标，前20条平均鱼币只有免费竿的一半左右。','- 最高新自动按同N单条底数推导，普通Point×2、目标相同；旧50批前期吞轮次的结论只作历史，不再对应当前自动权益。')
 m.write_text(txt,encoding='utf-8');(OUT/'生成记录.json').write_text(json.dumps({'html_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'standalone_sha256':hashlib.sha256(sp.read_bytes()).hexdigest(),'model_sha256':hashlib.sha256((OUT/'自动竿模型.json').read_bytes()).hexdigest()},indent=2),encoding='utf-8')
