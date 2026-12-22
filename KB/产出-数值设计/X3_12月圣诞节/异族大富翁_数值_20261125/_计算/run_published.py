# 方案B 发布表复跑：阶段代币=P2勋章表1:1(系数1)，其余同 design.py w100
import json,subprocess,sys
sys.stdout.reconfigure(encoding='utf-8')
SRC='D:/CodexEvidence/MonsterMonopoly_20261125/board16_comparison/'; W='D:/X3Work_mm_num/sim/'
d=json.load(open(W+'x3_w100.json',encoding='utf-8')); d0=json.load(open(SRC+'fixture16.json',encoding='utf-8'))
for k in d['Rewards']:
  if k.startswith('S/'):
    d['Rewards'][k]['1202']=d0['Rewards'][k].get('11112769',0)
json.dump(d,open(W+'x3_w100_published.json','w',encoding='utf-8'))
p=subprocess.run([SRC+'bin16/MonsterMonopoly.Comparison.exe',W+'x3_w100_published.json',W+'x3_w100_published_result.json'],capture_output=True,text=True)
print('exit',p.returncode,p.stdout.strip())
res=json.load(open(W+'x3_w100_published_result.json',encoding='utf-8'))['Funded']['RewardItemsPer700ExternalDice']
V=json.load(open('D:/X3Work_mm_num/current_vector.json',encoding='utf-8'))['island_vector']
VAL={'1002':1,'55100':50,'55101':125,'11004':800,'11003':400,'11002':67,'19003':500,'165905':170,'1202':1,'1058':500,'52003':1000}
dev={}
for i in V:
  got=res.get(i if i!='1058' else '9100002',0); dev[i]=round((got/V[i]-1)*100,2)
tv=sum(V[i]*VAL[i] for i in V); gv=sum(res.get(i if i!='1058' else '9100002',0)*VAL[i] for i in V)
out={'exit':p.returncode,'dev_pct':dev,'value_target':tv,'value_sim':gv,'value_dev_pct':round((gv/tv-1)*100,3)}
json.dump(out,open(W+'published_check.json','w',encoding='utf-8'),ensure_ascii=False,indent=1); print(out)
