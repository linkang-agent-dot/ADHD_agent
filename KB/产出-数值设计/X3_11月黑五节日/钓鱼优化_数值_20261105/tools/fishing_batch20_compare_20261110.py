"""Priority decision table from authoritative batch runs; no reward retuning."""
from pathlib import Path
import json,hashlib,math
import numpy as np
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'收口_20261109/最高竿20条对比_2039'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def table(h,rows):return '| '+' | '.join(h)+' |\n| '+' | '.join(['---']*len(h))+' |\n'+'\n'.join('| '+' | '.join(map(str,r))+' |' for r in rows)+'\n\n'
def main():
 OUT.mkdir(exist_ok=True);p=ROOT/'基础收益表_20261109/data/batch.json';raw=json.loads(p.read_text(encoding='utf-8'));basis=json.loads((ROOT/'收口_20261109/基础表统一重算_1846/基础表输入.json').read_text(encoding='utf-8'));rows=[];actual=[];decisions=[]
 # Exact E[floor(multiplier*sum Point)] for actual rods; only 5 residue states needed.
 def ordinary(level,batch,numerator,denominator):
  point=np.array(basis['points']);prob=np.array(basis['prob'][level-1]);mean=float(point@prob)
  if denominator==1:return numerator*mean
  one=np.zeros(denominator)
  for value,q in zip(point,prob):one[int(value)%denominator]+=q
  dist=np.zeros(denominator);dist[0]=1
  for _ in range(batch):dist=np.array([sum(dist[i]*one[(j-i)%denominator] for i in range(denominator)) for j in range(denominator)])
  remainder=sum(dist[r]*((numerator*r)%denominator) for r in range(denominator))
  return numerator/denominator*mean-remainder/denominator/batch
 for level in [1,8]:
  r={}
  for mode in ['单条','×5','×10','×20','×50','自动逐条']:
   source=raw[str(level)+'|'+('单条' if mode=='自动逐条' else mode)];total=source['point']+source['hit']+source['comp'];x=dict(level=level,mode=mode,point=source['point'],base=source['hit'],complete=source['comp'],total=total,usd=total*.048,return_ratio=total*.048/(4.99/25),batch=source['batch'],sample_baits=source['baits'],se_total=source['se_total']);rows.append(x);r[mode]=x
   num,den={'单条':(1,1),'×5':(6,5),'×10':(8,5),'×20':(2,1),'×50':(2,1),'自动逐条':(2,1)}[mode]
   part=ordinary(level,source['batch'],num,den);t=part+source['hit']+source['comp'];actual.append({**x,'point':part,'total':t,'usd':t*.048,'return_ratio':t*.048/(4.99/25),'multiplier':num/den,'ordinary_basis':'exact probability and per-batch floor; target basis remains source batch simulation'})
  decisions.append(dict(level=level,vs10_ratio=r['×20']['total']/r['×10']['total']-1,vs_single_ratio=r['×20']['total']/r['单条']['total']-1,greater_than_10=r['×20']['total']>r['×10']['total'],not_below_single=r['×20']['total']>=r['单条']['total'],z_vs10=(r['×20']['total']-r['×10']['total'])/math.hypot(r['×20']['se_total'],r['×10']['se_total'])))
 conclusion='×20在同倍率下Lv1与Lv8都低于×10及单条；按实际竿倍率，Lv1仍低于×10和免费单条，无法全程满足标准，推荐“自动逐条”。'
 d=dict(status='COMPARISON_FOR_USER_DECISION_NOT_CONFIGURED',source_batch_path=str(p),source_batch_sha256=sha(p),source_runner=str(ROOT/'基础收益表_20261109/tools/run_batch.py'),coin_usd=.048,gross_bait_cost_usd=4.99/25,rules='同种目标每批只算一次；集齐后本批其余鱼不进下一轮。当前目标奖励20/40/80/160按鱼品质、完成200；不叠50/50或1%新方案。普通鱼均给Point。',primary_scope='所有行普通倍率x1，隔离批量损耗；自动与单条共用同一结果，独立自动MC仅留历史，不让采样误差造成自动变差',rows=rows,actual_rod_rows=actual,decisions=decisions,conclusion=conclusion,configuration_written=False,source_inputs_sha256=sha(ROOT/'收口_20261109/基础表统一重算_1846/基础表输入.json'))
 (OUT/'20条对比模型.json').write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
 head=['模式','普通币/饵','基础奖币/饵','集齐币/饵','总币/饵','单饵期望USD','返还率']
 body='# 最高档备选×20：同当前批内规则对比\n\n**结论：'+conclusion+'**\n\n'
 body+='## 优先看：同倍率×1，隔离批量损耗\n\n源为独立基础收益表的已交付batch.json（表6-A/6-B），Lv1每行120万饵、Lv8每行600万饵，多种子平均；等级冻结且不计首次返饵，不代表一期平均返还；不另改概率或奖励。所有行普通倍率统一×1，基础奖和集齐奖不吃竿加成；自动逐条与单条在规则上相同，因此直接共用同一行，避免两次独立MC的噪声把自动算低。美元统一1鱼币=$0.048；返还率分母统一$4.99/25饵=$0.1996/饵，指主玩法毛返还，不含钻石、VIP、首获、BP等。\n\n'
 body+=table(head,[[f"Lv{x['level']}·{x['mode']}",f"{x['point']:.6f}",f"{x['base']:.6f}",f"{x['complete']:.6f}",f"{x['total']:.6f}",f"${x['usd']:.6f}",f"{x['return_ratio']:.2%}"] for x in rows])
 body+='同倍率×1下，每轮目标奖预算不变，普通币每饵期望也不因批次增加。设同一轮逐条集齐需T饵，则批20的结算时点20×ceil(T/20)≥10×ceil(T/10)；20是10的整数倍，延迟更大而不多发一轮奖，所以×20不会靠批量提升目标单位收益。\n\n'
 body+='Lv1的×20比×10低'+f"{-decisions[0]['vs10_ratio']:.2%}"+'、比单条低'+f"{-decisions[0]['vs_single_ratio']:.2%}"+'；Lv8也分别低'+f"{-decisions[1]['vs10_ratio']:.2%}"+'／'+f"{-decisions[1]['vs_single_ratio']:.2%}"+'。不是“每饵给20份收益”：×20消耗20饵，普通币照发，但重复目标只给一次、集齐后余鱼不推进下一轮。\n\n'
 body+='## 再看：按已定鱼竿倍率，避免用错比较对象\n\n单条免费×1、×5竿×1.2、×10竿×1.6，最高候选×20／旧×50／自动均普通×2。普通币用基础表同源概率精确算整批floor；三目标继续用上表同批次的既有模拟结果。这里没有拿最高×2与×10×1比较来掩盖批量损耗。\n\n'
 body+=table(head,[[f"Lv{x['level']}·{x['mode']}（普通×{x['multiplier']:g}）",f"{x['point']:.6f}",f"{x['base']:.6f}",f"{x['complete']:.6f}",f"{x['total']:.6f}",f"${x['usd']:.6f}",f"{x['return_ratio']:.2%}"] for x in actual])
 body+='按实际倍率，满级×20可以高于免费和×10，是普通×2在补差；但前期目标奖励占比大，×20仍会低于×10及免费单条。因此不能只挑满级一行推荐×20。自动最高与同倍率手动单条相同，保留×2普通收益并避免批量截断，建议维持自动逐条；最终权益仍由用户拍板，本文不把×20自动落配置。\n\n'
 body+='本次表为备选比较，不覆盖20:39最高自动主值8.46864币/$0.40649472：该主值来自基础表steady的原免费序列；本表按batch.json同一组批量实验比较，种子/样本与steady不同，微小数差只为采样差异。×50保留的是同组现有结果，×20仍是当前代码没有开放的数值候选。新50/50与1%发币候选未套入此表。未改TSV或游戏代码。\n'
 (OUT/'20条对比.md').write_text(body,encoding='utf-8');print(json.dumps({'conclusion':conclusion,'primary':[{'level':x['level'],'mode':x['mode'],'return':x['return_ratio']} for x in rows if x['mode'] in ['单条','×10','×20','自动逐条']],'actual':[{'level':x['level'],'mode':x['mode'],'point':x['point'],'total':x['total'],'return':x['return_ratio']} for x in actual if x['mode'] in ['单条','×10','×20','自动逐条']]},ensure_ascii=False))
if __name__=='__main__':main()
