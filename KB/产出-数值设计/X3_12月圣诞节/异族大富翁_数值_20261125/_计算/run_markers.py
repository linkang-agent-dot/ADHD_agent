import json,subprocess,sys,copy
sys.stdout.reconfigure(encoding='utf-8')
SRC='D:/CodexEvidence/MonsterMonopoly_20261125/board16_comparison/'
EXE=SRC+'bin16/MonsterMonopoly.Comparison.exe'
for tag,fx in [('w100','fixture16.json'),('w75','fixture16_attack75.json'),('w50','fixture16_attack50.json')]:
  d=json.load(open(SRC+fx,encoding='utf-8'))
  R={}
  for k in d['Rewards']:
    p=k.split('/')
    if p[0]=='R': R[k]={'9000001':1.0,'11112769':1.0}
    elif p[0]=='S': R[k]={'90001'+p[2]:1.0}
    elif p[0]=='K': R[k]={'9000003':1.0,'9000'+str(100+int(d['Config']['Monsters'][p[1]]['Level'])):1.0}
    elif p[0]=='D': R[k]={'9000004':1.0}
  d['Rewards']=R
  fo=f'D:/X3Work_mm_num/sim/marker_{tag}.json'; json.dump(d,open(fo,'w',encoding='utf-8'))
  out=f'D:/X3Work_mm_num/sim/marker_{tag}_result.json'
  p=subprocess.run([EXE,fo,out],capture_output=True,text=True); print(tag,p.returncode,p.stdout.strip(),p.stderr[-300:])
  r=json.load(open(out,encoding='utf-8'))['Funded']
  print(' attacks',r['TotalAttackDice']/300,'recov',r['RecoveryDice']/300,'refund',r['RefundedDice']/300,'kills',r['KillsPer700ExternalDice']['Mean'], r['RewardItemsPer700ExternalDice'])
