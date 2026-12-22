"""Direct integer reward renewal curve and existing-weight-only sensitivity search."""
import json,itertools,hashlib
import numpy as np
from fishing_direct_1038_inputs import ROOT,OUT,prepare
from fishing_quality_0951_exact import composition,waits
def curve(d,weights,round_weights):
 prob=np.array(d['prob']);q=np.array(d['qualities']);pts=np.array(d['points']);mix=np.array(round_weights,float);mix/=mix.sum();result=[];hits=np.array(d['hit_coin']);comp=np.array(d['complete_coin'])
 for l,p in enumerate(prob):
  counts=[int(((q==k)&(p>0)).sum()) for k in range(1,5)];pq=[float(p[(q==k)&(p>0)][0]) if counts[k-1] else 0 for k in range(1,5)]
  for k in range(1,5):assert len(set(np.round(p[(q==k)&(p>0)],12)))<=1
  et=np.zeros((3,3))
  for grade in range(3):
   for used,pr in composition(counts,weights[grade]).items():et[grade]+=pr*np.array(waits([pq[k] for k in range(4) for _ in range(used[k])]))
  t=float(mix@et[:,2]);b=float(mix@(3*hits))/t;c=float(mix@comp)/t;point=float(p@pts);rods=[]
  for name,m in [('免费',1),('低竿',1.2),('中竿',1.6),('最高/自动',2)]:
   coin=point*m+b+c;rods.append({'rod':name,'ordinary':point*m,'hit':b,'complete':c,'total':coin,'usd':coin*.048,'gross_return':coin*.048/.1996})
  result.append({'level':l+1,'point_ev':point,'first_wait':float(mix@et[:,0]),'second_wait':float(mix@et[:,1]),'round_wait':t,'round_wait_by_quality':et[:,2].tolist(),'rod_rows':rods})
 return result
def main():
 d=prepare();base=curve(d,d['target_fish_weights'],d['round_weights']);candidates=[]
 # No new lookup keys: only existing three row weights and existing round-quality proportions.
 matrices={'现权重':d['target_fish_weights'],'只选稀有鱼':[[100,0,0,0]]*3,'目标稀有九成':[[90,10,0,0]]*3,'目标稀有八成':[[80,20,0,0]]*3,'目标稀有七成':[[70,30,0,0]]*3,'偏史诗目标':[[10,90,0,0]]*3,'均衡稀有史诗':[[50,50,0,0]]*3,'稀有史诗含传说':[[40,40,20,0]]*3}
 mixes=[[100,50,10],[100,10,1],[100,0,0],[100,100,10],[100,100,50],[0,0,100]]
 for name,w in matrices.items():
  for mix in mixes:
   rr=curve(d,w,mix);v=[x['rod_rows'][0]['gross_return'] for x in rr]
   candidates.append({'name':name,'fish_weights':w,'round_weights':mix,'curve':rr,'lv1_return':v[0],'lv8_return':v[-1],'max_adjacent_drop':min(v[i]/v[i-1]-1 for i in range(1,8)),'relative_range':max(v)/min(v)})
 # A finite comparison only; do not call it proof that every possible weight is impossible.
 allowed=[x for x in candidates if x['lv1_return']<=3.123822*1.1 and min(x['round_weights'])>0];best=max(allowed,key=lambda x:x['lv8_return']) if allowed else None
 out={'status':'DIRECT_COINS_NO_CONVERSION','source_commit':d['source_commit'],'farm':d['farm'],'coin_usd':.048,'bait_gross_cost':.1996,'box_main_pool_return':3.123822,'box_scope':'福箱主池基准312.3822%；不同主池内容，不等于整活动兑换币/付费预算对齐','base':base,'sensitivity_candidates':candidates,'suggestion':best,'scope':'固定等级长期renewal，不含首返/免费BP/礼包；总价值只含鱼币，福箱主池含其全部主池物品，二者仅作标尺。','configuration_written':False}
 (OUT/'直接发币曲线.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8');print(json.dumps({'base':[(x['level'],round(x['round_wait'],3),round(x['rod_rows'][0]['total'],5),round(x['rod_rows'][0]['gross_return']*100,2)) for x in base],'suggestion':None if not best else (best['name'],best['round_weights'],best['lv1_return'],best['lv8_return'])},ensure_ascii=False))
if __name__=='__main__':main()
