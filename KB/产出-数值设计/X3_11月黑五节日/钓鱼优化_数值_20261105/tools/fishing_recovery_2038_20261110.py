"""R2100 correction: terminal stock only; frozen gameplay ledgers stay unchanged."""
from pathlib import Path
import json,hashlib,collections,markdown
import numpy as np
from bs4 import BeautifulSoup
from fishing_daily_clone_20261110 import tab
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'收口_20261109/鱼饵回收1钻_2038'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def table(h,rows):return '| '+' | '.join(h)+' |\n| '+' | '.join(['---']*len(h))+' |\n'+'\n'.join('| '+' | '.join(map(str,r))+' |' for r in rows)+'\n\n'
def prepare():
 OUT.mkdir(exist_ok=True);basis=json.loads((ROOT/'收口_20261109/基础表统一重算_1846/基础表输入.json').read_text(encoding='utf-8'));cases=[];sources=[]
 for name,file,sep in [('18:46基础','基础表统一重算_1846/基础表逐批总账.npz','__'),('20:37新罐情景','存钱罐_大富翁对齐_2037/存罐逐日重放.npz','_'),('20:38新BP情景','BP_大富翁对齐_2038/BP逐日重放.npz','_')]:
  p=ROOT/'收口_20261109'/file;z=np.load(p);sources.append(dict(path=str(p),sha256=sha(p)))
  for key in z.files:
   if not key.endswith(sep+'stats'):continue
   s=z[key];stock=s[:,17];cases.append(dict(scope=name,route=key[:-len(sep+'stats')],players=len(s),cash_usd=float(s[:,0].mean()/100),fish=float(s[:,1].mean()),stock_mean=float(stock.mean()),stock_p95=float(np.percentile(stock,95)),stock_max=int(stock.max()),retake_gems=float(stock.mean()),retake_usd=float(stock.mean()/500)))
 # A deterministic end-of-period stress test, not a claimed player behavior distribution.
 cat=basis['catalog'];pack=next(x for x in cat if x['sku']=='4903081');stress=[]
 for count in [0,1,10]:
  stock=2+count*pack['bait'];stress.append(dict(case='末日不再钓鱼，仍领2日饵'+('，再购最高补给'+str(count)+'包' if count else '，不再补购'),new_packs=count,pack_cash=count*pack['cents']/100,stock=stock,new_gems=stock,new_usd=stock/500,obsolete_200_gems=stock*200))
 # Loose supply bound for the listed single-farm fishing channels only, not a feasible simultaneous no-catch route.
 supply=sum(x['bait']*x['limit'] for x in cat[14:])+sum(x['bait'] for x in cat[6:14])+cat[5]['bait']+85+275+50+14+sum(basis['first_bait'])
 rw,h=tab('f32baeb0b1d5461a36b515cbfd4b76796fe02d2d','Reward__Reward');r2100=[x for x in rw if x['RewardID']=='2100'];assert len(r2100)==1 and r2100[0]['ItemID']=='1002' and r2100[0]['MinNum']=='1'
 retake,rh=tab(basis['source_commit'],'ActvFishingGameRetake__ActvFishingGameRetake');old=[x for x in retake if x['ID'] in ['21371366','21371367']]
 vals=json.loads((ROOT/'sources/per_bait/官方完整道具价值摘录.json').read_text(encoding='utf-8'))
 d=dict(status='USER_DECISION_DOCUMENT_ONLY_NOT_CONFIGURED',decision='未用鱼饵1钻/个；鱼不回收；鱼币→1008冒险阅历1保持',coin_usd=.048,bait_terminal_gems=1,bait_terminal_usd=.002,fish_recovery_reward=0,coin_recovery_item='1008',coin_recovery_count=1,coin_recovery_unit_gems=vals['1008']['gems'],reward2100=r2100,source_reward_commit='f32baeb0b1d5461a36b515cbfd4b76796fe02d2d',source_reward_sha256=h,current_retake_at_basis=old,current_retake_sha256=rh,stock_sources=sources,cases=cases,stress=stress,scope_supply_upper_bound=supply,scope_supply_upper_bound_usd=supply/500,source_high_pack=pack,scope='一期7日、单渔场21760001、已列专属22SKU/免费BP/每日/首获渠道；不含共享3731/榜/邮件及其他外部赠饵。新BP和新罐分别列情景，不混叠',no_resimulation_required='原模型耗尽饵且不计未用饵回收，所有余额/消费/鱼币及ROI原账保持；本稿只给期末现存未用饵补偿，不再给已用饵加价',configuration_written=False)
 (OUT/'回收模型.json').write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8');return d
def report(d):
 b='## 期末回收：未用鱼饵1钻/个（用户20:38纠正，R2100）\n\n'
 b+='**唯一新口径：未使用鱼饵9201070 → 钻石1002×1／个，即$0.002／个。旧200钻／$0.40的未用饵终值作废。鱼不发回收奖励；每1鱼币仍回收1008冒险阅历×1。**当前仅修改文档与估算，未改TSV或代码。\n\n'
 b+=table(['期末剩余资产','回收所得','互斥边界'],[['未用鱼饵','1钻/个，现役Reward2100','只按期末库存；消费、已回收的部分不能再回收'],['鱼','不发回收奖励','不恢复旧鱼→15分钟加速链'],['鱼币','1008冒险阅历×1/币，保持用户指令','只回收兑换后剩余币；已兑换币不能再回收']])
 b+='鱼饵有三种不同数字：礼包毛成本约$0.20/饵、使用后的游戏期望收益（基础表4随鱼竿/批次变化）、到期未用终值$0.002/饵。**1钻只改最后一项，不把基础表的消费收益、VIP道具每件200钻或P2历史鱼回收误改成1钻。**新ROI只计“已经使用的饵产生的奖励＋期末剩饵×$0.002”，不能给消耗过的饵再补1钻。\n\n'
 b+='### 1. 一期回收敞口：现有路径库存重算\n\n'
 b+='期望回收钻＝E[期末未用鱼饵数]×1；美元面值＝该钻数÷500。直接读取已交付逐人总账的最终stock列，而不是总发饵或钓鱼条数。下表以最新BP情景为主，其余基线/新罐一并复核，共'+str(len(d['cases']))+'条路线。\n\n'
 rows=[x for x in d['cases'] if x['scope']=='20:38新BP情景']
 b+=table(['路径','实际付费USD','一期钓鱼条数','期末余饵期望／P95／最大','应回收钻／USD'],[[x['route'],f"${x['cash_usd']:.2f}",f"{x['fish']:.2f}",f"{x['stock_mean']:.2f}／{x['stock_p95']:.0f}／{x['stock_max']}",f"{x['retake_gems']:.2f}钻／${x['retake_usd']:.4f}"] for x in rows])
 b+='以上全部0来自模型明确采用“领到鱼饵就继续钓到用完”，**不是实服超R剩余库存预测，也不能拿0断言没有风险。**这些路径原本就没计未用饵回收，因此新BP/存罐/体验曲线/原始币总账数值不因本次终值改动而改变；无需重跑随机钓鱼或改冻结账。\n\n'
 b+='<details><summary>展开18:46基线与20:37新罐路径的期末库存</summary>'+markdown.markdown(table(['情景','路径','样本人数','期末余饵均值/P95/最大','1钻应付'],[[x['scope'],x['route'],x['players'],f"{x['stock_mean']:.2f}/{x['stock_p95']:.0f}/{x['stock_max']}",f"{x['retake_gems']:.2f}"] for x in d['cases'] if x['scope']!='20:38新BP情景']),extensions=['tables'])+'</details>\n\n'
 b+='### 2. 超R末日停钓压力：不能只看全用完的0\n\n'
 b+='以下是假设情景，不是没有行为数据支撑的“期望人均”。条件为前六日库存已用尽，第七日停止钓鱼，仅领每日2饵；选择是否额外购买500饵的$99.99最高补给。源Bindings中4903081按UTC日计数、每日限10，故列1包及10包压力；未把该回收扣饵算成真实钓鱼、BP或拼图进度。\n\n'
 b+=table(['停钓情景','末日新增礼包实付','期末鱼饵数','新回收钻／USD','旧200钻误设会补多少（作废）'],[[x['case'],f"${x['pack_cash']:.2f}",x['stock'],f"{x['new_gems']:,}钻／${x['new_usd']:.3f}",f"{x['obsolete_200_gems']:,}钻"] for x in d['stress']])
 b+='最高档买10包且完全不用，新增花$999.90，连每日2饵回收5002钻≈$10.004；仅买包部分约1%的钻石面值补偿，不能再按旧200钻补100.04万钻。统一从200降至1，回收敞口降低99.5%，没有为超R另设更高回收倍率。若未通过每日合格单笔额外5饵或拼图40饵的方案后续获批，剩多少就每饵另加1钻，不能在这里先默认叠入。\n\n'
 b+='### 3. 已列渠道的宽松投放上界与结论\n\n'
 b+='已列专属补给7日全限购、8档成就、旧罐、单套鱼竿、旧BP两线、每日14饵、单渔场首获最多196饵，加总供饵上界为'+f"{d['scope_supply_upper_bound']:,}"+'饵；即使把已发数量全部当期末库存的极宽松上界，也只对应'+f"{d['scope_supply_upper_bound']:,}钻＝${d['scope_supply_upper_bound_usd']:.3f}"+'。这里有成就/BP/首获必须先钓才能领取，所以该值**不代表实际可同时囤下的库存、模拟期望或全游戏总渠道上限**。'+d['scope']+'。\n\n'
 b+='判断：本次1钻规则把高额回收套利口显著压低；在5000饵末日囤积压力下补偿约$10，未见需要给超R额外抬回收价的依据。真实超R是否剩太多饵，仍应看活动结束前库存及付费分布，当前没有实服预测可冒充。\n\n'
 b+='### 4. 配置落点与鱼币回收单列项\n\n'
 b+=table(['对象','文档正式建议','本轮状态'],[['ActvFishingGameRetake21371366','CostCount1、Mode EXCHANGE，RewardIDs由82062012改用现役2100（1002钻×1）','仅接手清单，不写表；不用再造1钻组'],['AO10072106 ItemRecycle／回收执行链','同9201070→21371366映射追通到Reward2100；只按剩余库存封顶','43验证结束时间/邮件、幂等、兑换/回收互斥'],['21371367／鱼币9201077','每币→1008×1不变','按用户指令保留'],['鱼9201038～069等','不发回收奖励','不恢复旧兑换奖'],['消耗事件','期末回收扣饵不得推进新BP、拼图、消耗榜','43核Task440与真正钓鱼结算的事件边界，不能因改回收奖励漏查']])
 b+='Reward2100已在固定节日分支核到：Reward行16007099，Item1002、MinNum1、必得。无需新Reward ID；实际钓鱼表仍以80583a2基础提交为事实源，本稿没有把建议当已生效。\n\n'
 v=d['coin_recovery_unit_gems'];b+=f"鱼币单列供审：1008×1的既有面值为{v}钻（${v/500:.8f}），远低于统一兑换标尺24钻/鱼币，差约{24/v:.0f}倍。这里反映漏兑币的期末补偿很低，并不改变鱼币用于商店时$0.048的比较尺；是否提升补偿由用户另定，本轮不改。\n\n"
 b+='### 5. 全文纠错范围与未做项\n\n当前MD/HTML新增本节及代币价值页回收提示；生成器中的未用饵200钻/$0.40常量和相关收益比较改为1钻/$0.002，旧“存50饵回收$20／免费BP回收$20／付费275饵回收$110”分别更正为$0.10／$0.10／$0.55。已封存的历史文件保留审计原数并加显著作废提示，不能当本轮ROI或配置依据。消耗期望、P2历史鱼回收与VIP200钻不受此项纠正影响。TSV、代码、资源、导表、部署均未改；本页仅完成文档、回收预算及接手说明。\n'
 return b
def integrate():
 if not (OUT/'回收模型.json').exists():return
 d=json.loads((OUT/'回收模型.json').read_text(encoding='utf-8'));md=report(d);p=ROOT/'正式值_给98_20261109.html';s=BeautifulSoup(p.read_text(encoding='utf-8'),'html.parser')
 for k in ['tab-retake','panel-retake','recovery-anchor-note']:
  if s.select_one('#'+k):s.select_one('#'+k).decompose()
 tab=s.new_tag('button',attrs={'id':'tab-retake','role':'tab','aria-controls':'panel-retake'});tab.string='期末回收（已定）';s.select_one('#tab-exchange').insert_after(tab)
 body=BeautifulSoup(markdown.markdown(md,extensions=['tables']),'html.parser')
 for t in body.find_all('table'):t.wrap(body.new_tag('div',attrs={'class':'table-wrap'}))
 htmlbody=str(body);panel=s.new_tag('article',attrs={'id':'panel-retake','role':'tabpanel','aria-labelledby':'tab-retake'});panel.append(body);s.select_one('#panel-exchange').insert_after(panel)
 note=s.new_tag('blockquote',attrs={'id':'recovery-anchor-note'});note.string='期末未用鱼饵按R2100回收1钻/个＝$0.002；旧200钻未用饵终值作废。鱼不回收；鱼币仍→1008冒险阅历×1。此终值不替代消耗鱼饵的基础表期望收益。';s.select_one('#panel-basis').insert(0,note)
 data=s.select_one('#fishing-emission-budget-combined');model=json.loads(data.string);model['recovery_policy']=d;data.string=json.dumps(model,ensure_ascii=False).replace('</',r'<\/');s.style.string+='\n#panel-retake table{min-width:1000px}\n'
 p.write_text(str(s),encoding='utf-8');(OUT/'回收方案.md').write_text(md,encoding='utf-8');sp=OUT/'鱼饵回收1钻_单文件.html';sp.write_text('<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>钓鱼期末回收｜R2100 1钻</title><style>'+s.style.string+'main{max-width:1440px;margin:auto;padding:24px}article{overflow:visible}article table{min-width:1000px}</style><main><article>'+htmlbody+'</article></main><script id="fishing-recovery-model" type="application/json">'+json.dumps(d,ensure_ascii=False).replace('</',r'<\/')+'</script></html>',encoding='utf-8')
 m=ROOT/'正式值_给98_20261109.md';txt=m.read_text(encoding='utf-8');mark='# 附：18:46基线（不含上方新投放参数）';assert mark in txt;m.write_text(txt.replace(mark,md+'\n\n'+mark,1),encoding='utf-8');(OUT/'生成记录.json').write_text(json.dumps({'html_sha256':sha(p),'standalone_sha256':sha(sp),'model_sha256':sha(OUT/'回收模型.json')},indent=2),encoding='utf-8')
if __name__=='__main__':
 d=prepare();print(json.dumps({'routes':len(d['cases']),'mean_stock_max':max(x['stock_mean'] for x in d['cases']),'supply_upper':d['scope_supply_upper_bound']},ensure_ascii=False))
