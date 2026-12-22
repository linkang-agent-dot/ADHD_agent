# 异族大富翁 X3 奖池：按现役黑五P2大富翁 700外部罗盘产出向量 相对守恒 反推每事件奖励，再用真实16格规则引擎复跑核对
import json,subprocess,sys,math
sys.stdout.reconfigure(encoding='utf-8')
SRC='D:/CodexEvidence/MonsterMonopoly_20261125/board16_comparison/'
W='D:/X3Work_mm_num/sim/'
cur=json.load(open('D:/X3Work_mm_num/calc_current.py'.replace('calc_current.py','current_vector.json'),encoding='utf-8'))
V=cur['island_vector']
ROLL_ITEMS=['55100','55101','11004','11003','11002','19003','165905']  # 单抽材料池 + 钻石大奖
QTY={'55100':2,'55101':1,'11004':1,'11003':2,'11002':2,'19003':1,'165905':2}
RECOV={'3-6':10,'7-14':20,'15-18':40}  # 复活奖 节日航海代币
def run(tag,fx,exe='bin16'):
  d=json.load(open(SRC+fx,encoding='utf-8'))
  return d
def markers(tag):
  r=json.load(open(W+f'marker_{tag}_result.json',encoding='utf-8'))['Funded']; return r
plans={}
for tag,fx in [('w50','fixture16_attack50.json'),('w75','fixture16_attack75.json'),('w100','fixture16.json')]:
  m=markers(tag); it=m['RewardItemsPer700ExternalDice']
  nR=it['9000001']; nS=[it['90001%d'%k] for k in (1,2,3,4)]; nK=it['9000003']; nD=it['9000004']
  # 单抽池
  pool=[]; tot=0
  for i in ROLL_ITEMS:
    w=V[i]/nR/QTY[i]*10000; pool.append([i,QTY[i],w]); tot+=w
  rem=10000-sum(round(p[2]) for p in pool)
  pool=[[i,q,round(w)] for i,q,w in pool]
  dia_q=round(V['1002']/nR/(rem/10000))
  pool.append(['1002',dia_q,rem])
  # 阶段奖 代币 1:2:3:4，扣复活奖
  recov_coin=nD*20  # 近似：三骰和7-14占~84%，按均值20估，复跑核
  coin=V['1202']-recov_coin
  d0=json.load(open(SRC+fx,encoding='utf-8'))
  p2med=json.load(open(SRC+{'w50':'result16_attack50.json','w75':'result16_attack75.json','w100':'result16.json'}[tag],encoding='utf-8'))['Funded']['MedalsPer700ExternalDice']['Mean']
  # P2 勋章里还含投骰奖勋章(R 0.133/投)，阶段勋章=总-投骰部分
  p2roll=sum(v.get('11112769',0) for k,v in d0['Rewards'].items() if k.startswith('R/'))/sum(1 for k in d0['Rewards'] if k.startswith('R/'))*nR
  f=coin/(p2med-p2roll)
  stage=f
  dice_p=round(V['1058']/nS[3]*10000)  # 指定骰 第4段概率
  kill52=round(cur['island_vector']['52003']/nK*10000)  # 击杀 信物×1 概率(宝藏信物迁入)
  plans[tag]=dict(stage_factor=f,p2_stage_medals=p2med-p2roll,nR=nR,nS=nS,nK=nK,nD=nD,pool=pool,stage=stage,dice_p=dice_p,kill52_p=kill52,attacks=m['TotalAttackDice']/300,recov=m['RecoveryDice']/300,refund=m['RefundedDice']/300,kills=m['KillsPer700ExternalDice']['Mean'],dmg_per_attack=m['DamagePerAttackDieIncludingOverkill'])
  # 生成X3夹具复跑
  d=json.load(open(SRC+fx,encoding='utf-8'))
  R={}
  rexp={}
  for i,q,w in pool: rexp[i]=rexp.get(i,0)+q*w/10000
  for k in d['Rewards']:
    p=k.split('/')
    if p[0]=='R': R[k]=dict(rexp,**{'11112769':1.0})
    elif p[0]=='S':
      s=int(p[2]); R[k]={'1202':round(d0['Rewards'][k].get('11112769',0)*f)}
      if s==4: R[k]['9100002']=dice_p/10000
    elif p[0]=='K': R[k]={'52003':kill52/10000}
    elif p[0]=='D': R[k]={'1202':{'D/21242184':10,'D/21242185':20,'D/21242186':40}[k]}
  d['Rewards']=R
  json.dump(d,open(W+f'x3_{tag}.json','w',encoding='utf-8'))
  pr=subprocess.run([SRC+'bin16/MonsterMonopoly.Comparison.exe',W+f'x3_{tag}.json',W+f'x3_{tag}_result.json'],capture_output=True,text=True)
  res=json.load(open(W+f'x3_{tag}_result.json',encoding='utf-8'))['Funded']['RewardItemsPer700ExternalDice']
  tgt=dict(V); tgt['9100002']=V['1058']
  plans[tag]['sim_out']=res
  plans[tag]['dev_vs_target']={i:(res.get(i if i!='1058' else '9100002',0)/tgt[i]-1) for i in tgt}
  plans[tag]['exit']=pr.returncode
json.dump(plans,open(W+'plans.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
for t,p in plans.items():
  print(t,'exit',p['exit'],'kills',round(p['kills'],2),'attacks',round(p['attacks'],1),'refund',round(p['refund'],1),'recov',round(p['recov'],1))
  print('  pool',p['pool']); print('  stage',p['stage'],'spec%',p['dice_p'],'kill52%',p['kill52_p'])
  print('  dev',{k:round(v*100,2) for k,v in p['dev_vs_target'].items()})
