import json,sys
sys.stdout.reconfigure(encoding='utf-8')
SRC='D:/CodexEvidence/MonsterMonopoly_20261125/board16_comparison/'
W='D:/X3Work_mm_num/sim/'
cur=json.load(open('D:/X3Work_mm_num/current_vector.json',encoding='utf-8'))
plans=json.load(open(W+'plans.json',encoding='utf-8'))
r28=json.load(open(SRC+'result28.json',encoding='utf-8'))['Funded']
out={'current':cur,'r28':{'attacks':r28['TotalAttackDice']/300,'kills':r28['KillsPer700ExternalDice']['Mean'],'recov':r28['RecoveryDice']/300,'refund':r28['RefundedDice']/300}}
fx={'w50':'fixture16_attack50.json','w75':'fixture16_attack75.json','w100':'fixture16.json'}
for t,p in plans.items():
  d=json.load(open(SRC+fx[t],encoding='utf-8'))
  res=json.load(open(SRC+{'w50':'result16_attack50.json','w75':'result16_attack75.json','w100':'result16.json'}[t],encoding='utf-8'))['Funded']
  dmg700=res['DamagePerAttackDieIncludingOverkill']*res['TotalAttackDice']/300
  frac=[50/888,150/888,350/888,700/888,1500/888]
  p['dmg700']=dmg700; p['dmg_tiers_raw']=[dmg700*f for f in frac]
  k700=p['kills']; laps_uses=[l*24/3.5 for l in (3,5,10,20,30,50)]
  p['ach_kills_raw']=[k700*u/888 for u in laps_uses]
  bosses=[]
  for mid,m in d['Config']['Monsters'].items():
    bosses.append([mid,m['Level'],m['Weight'],m['Health'],[round(d['Rewards'][m['StageRewards'][str(k)]].get('11112769',0)*p['stage_factor']) for k in (1,2,3,4)]])
  p['bosses']=bosses
  p['infl_if_28calib']={'roll':p['attacks']/out['r28']['attacks']-1,'kill':p['kills']/out['r28']['kills']-1}
json.dump({'out':out,'plans':plans},open(W+'summary.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
for t,p in plans.items(): print(t,[round(x) for x in p['dmg_tiers_raw']],[round(x,1) for x in p['ach_kills_raw']],{k:round(v*100,1) for k,v in p['infl_if_28calib'].items()})
print(out['r28'])
print(plans['w100']['bosses'])
