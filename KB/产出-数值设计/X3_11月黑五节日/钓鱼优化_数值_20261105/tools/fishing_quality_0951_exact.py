"""Exact target-composition renewal rates. Rewards depend on round quality, never level."""
from pathlib import Path
import json,itertools,math,hashlib
import numpy as np
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'收口_20261110/品质三目标与逐条_0951'
QW=np.array([[70,28,2,0],[55,40,4,1],[35,55,8,2]],np.int64)
ORDER=np.array([100,50,10],float)/160
HITS=np.array([[11,11,12],[22,22,23],[45,45,45]],np.int64)
COMPS=np.array([34,68,135],np.int64)
def composition(counts,weights):
 states={(0,0,0,0):1.}
 for slot in range(3):
  nxt={}
  for used,pr in states.items():
   options=[q for q in range(4) if counts[q]>used[q] and weights[q]>0];den=sum(weights[q] for q in options)
   assert den>0
   for q in options:
    z=list(used);z[q]+=1;key=tuple(z);nxt[key]=nxt.get(key,0)+pr*weights[q]/den
  states=nxt
 assert abs(sum(states.values())-1)<1e-12
 return states
def waits(ps):
 a=sum(1/p for p in ps);b=sum(1/(ps[i]+ps[j]) for i,j in [(0,1),(0,2),(1,2)]);s=1/sum(ps)
 return s,b-2*s,a-b+s
def curve(prob,qualities,points,weights):
 result=[]
 for l,pr in enumerate(prob):
  counts=[int(((qualities==q)&(pr>0)).sum()) for q in range(1,5)];pq=[float(pr[(qualities==q)&(pr>0)][0]) if counts[q-1] else 0 for q in range(1,5)]
  for q in range(1,5):assert len(set(np.round(pr[(qualities==q)&(pr>0)],12)))<=1,'extend to individual species before using non-uniform quality pools'
  et=np.zeros((3,3));slotq=np.zeros((3,4));tr=[]
  for grade in range(3):
   st=composition(counts,weights[grade])
   for used,p in st.items():
    ps=[pq[q] for q in range(4) for _ in range(used[q])];et[grade]+=p*np.array(waits(ps));slotq[grade]+=p*np.array(used)/3
   tr.append({'round_quality':grade+1,'mean_first_hit':et[grade,0],'mean_second_hit':et[grade,1],'mean_round_bait':et[grade,2],'fish_quality_per_slot':slotq[grade].tolist()})
  meanwait=float(ORDER@et[:,2]);base=float(ORDER@HITS.sum(axis=1))/meanwait;comp=float(ORDER@COMPS)/meanwait
  result.append({'level':l+1,'point_ev':float(pr@points),'mean_first_hit':float(ORDER@et[:,0]),'mean_second_hit':float(ORDER@et[:,1]),'mean_round_bait':meanwait,'target_base_points_per_bait':base,'target_completion_points_per_bait':comp,'target_points_per_bait':base+comp,'target_fish_quality_per_slot':(ORDER@slotq).tolist(),'by_round_quality':tr})
 return result
def main():
 OUT.mkdir(parents=True,exist_ok=True);p=ROOT/'收口_20261109/基础表统一重算_1846/基础表输入.json';b=json.loads(p.read_text('utf8'));prob=np.array(b['prob']);q=np.array(b['qualities']);pts=np.array(b['points']);new=curve(prob,q,pts,QW);old=curve(prob,q,pts,np.array(b['qweights']))
 # With target point conversion fixed at 1%, choose the smallest 500-bp ordinary conversion
 # that limits adjacent-level decreases to 5%; do not hide a level-dependent reward table.
 candidates=[]
 for normal_bp in range(500,10001,500):
  y=np.array([x['point_ev']*normal_bp/10000+x['target_points_per_bait']*.01 for x in new]);adj=min(y[1:]/y[:-1]-1)
  if adj>=-.05:candidates.append((normal_bp,y,adj))
 assert candidates
 nbp,y,adj=candidates[0]
 for x,v in zip(new,y):x['base_rod_coin_per_bait']=float(v);x['base_rod_usd_per_bait']=float(v*.048);x['base_rod_gross_return']=float(v*.048/.1996)
 d={'status':'QUALITY_ONLY_REWARD_PROPOSAL','coin_usd':.048,'ordinary_coin_bps':nbp,'target_coin_bps':100,'round_quality_weights':[100,50,10],'target_fish_quality_weights':QW.tolist(),'hit_points_by_round_quality_and_hit_order':HITS.tolist(),'completion_points_by_round_quality':COMPS.tolist(),'hit_coin_by_round_quality_and_hit_order':(HITS*.01).tolist(),'completion_coin_by_round_quality':(COMPS*.01).tolist(),'point_ev_and_fish_probabilities_unchanged':True,'selected_adjacent_drop_limit':.05,'worst_adjacent_change':float(adj),'levels':new,'old_weights_same_proposed_rewards':old,'basis_input_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'method':'Exact without-replacement quality compositions; equal per-species probability verified within quality at every level; E reward/E cycle by renewal theorem; no Monte Carlo. Fractional coins credited through integer numerator remainder, never silently floored per hit.','configuration_written':False}
 (OUT/'品质曲线精算.json').write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf8');print(json.dumps({'ordinary_bps':nbp,'worst_adjacent_change':adj,'rows':[(x['level'],round(x['mean_round_bait'],3),round(x['base_rod_coin_per_bait'],5),round(x['base_rod_gross_return']*100,3)) for x in new],'q8':new[-1]['target_fish_quality_per_slot']},ensure_ascii=False))
if __name__=='__main__':main()
