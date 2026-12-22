# 现役黑五P2大富翁(AO102816/Content2816/岛组11) 700外部罗盘口径产出向量（命中率均匀模型）
import json,sys
sys.stdout.reconfigure(encoding='utf-8')
EXT=700
# 珍珠贝: 场上恒4贝(不在起点/神秘岛)，落点≈4/24；17档NeedTime108累计132罗盘，之后按末档间距10贝重复给14罗盘(代码 progressRepeatCount)
# 解 R=132+1.4*((700+R)/6-108)
REFUND=(132+1.4*(EXT/6-108))/(1-1.4/6)
ROLLS=EXT+REFUND
cell=ROLLS/24.0; laps=ROLLS*3.5/24; draws=laps*2
ev={ # 期望(件/次)
 '273':{'55101':0.02*4+0.08*2,'55100':0.2*4+0.3*2+0.4*1},
 '274':{'11004':0.02*3,'11003':0.08*3+0.2*2+0.3*1,'11002':0.4*3},
 '275':{'19003':0.02*5+0.08*3,'165905':0.2*5+0.3*2+0.4*1},
 '272':{'1002':150},
 '276':{'1202':400*.02+200*.08+85*.2+55*.3+30*.4},
 '277':{'1202':170*.02+85*.08+35*.2+22*.3+11*.4},
 '278':{'1058':200/4700,'1202':(700*50+140*650+70*1800+15*2000)/4700},
}
# 过起点: 从幸运岛+钻石岛16座中均匀抽1座，发该岛奖励2次(代码 Group2FirstRewardLandIds 均匀 + FIRST_ISLAND_REWARD_COUNT=2)
hits={'273':4*cell+draws*4/16,'274':4*cell+draws*4/16,'275':4*cell+draws*4/16,'272':4*cell+draws*4/16,
      '276':cell,'277':3*cell,'278':3*cell}
V={}
# 神秘宝藏: 宝藏点在3座神秘岛之一，踩中(≈1/24每投)开1206→Reward2063权重单抽
tre=ROLLS/24.0
for i,q in {'52003':5*.03+2*.10+1*.15,'1202':600*.05+250*.12+125*.25,'11004':5*.1+3*.2}.items(): V[i]=V.get(i,0)+tre*q
for g,h in hits.items():
  for i,q in ev[g].items(): V[i]=V.get(i,0)+h*q
stage={'52003':2+2+3+3+4+5+5,'180098':4}  # 阶段奖按罗盘使用次数(含回流)<=888: 20,50,100,150,250,500,600 信物; 350/700 卡x2
VAL={'1002':1,'55100':50,'55101':125,'11004':800,'11003':400,'11002':67,'19003':500,'165905':170,'1202':1,'1058':500,'52003':1000}
out={'rolls':ROLLS,'laps':laps,'start_draws':draws,'hits':hits,'island_vector':V,'stage_vector':stage}
tot=sum(V[i]*VAL[i] for i in V)+stage['52003']*1000
out['treasure_hits']=tre
out['value_diamond_excl_card']=tot
for cp in (250,500):
  out[f'roi_at_compass_{cp}']=tot/(EXT*cp)
  out[f'roi_incl_refund_at_{cp}']=(tot+REFUND*cp)/(EXT*cp)
json.dump(out,open('current_vector.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
print(json.dumps(out,ensure_ascii=False,indent=1))
