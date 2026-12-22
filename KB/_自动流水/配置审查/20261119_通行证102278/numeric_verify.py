from primary_verify import *
bp=table('ActvBattlePassScore__BattlePassScore.tsv',{'2263'})
rw=table('ActvBattlePassScore__BattlePassScoreReward.tsv',{str(x) for x in range(920301,920321)})
rewards=list(csv.reader(io.StringIO(show('gdconfig/tsv/Reward__Reward.tsv')),delimiter='\t'))
h=next(r for r in rewards if r and r[0].casefold()=='id')
rs=[dict(zip(h,r)) for r in rewards if r and r[0].isdigit()]
totals=[]
for start in [63500,63520,63540]:
    mine=[r for r in rs if r.get('RewardID','').isdigit() and start<=int(r['RewardID'])<start+20]
    totals.append({item:sum(int(r['MinNum']) for r in mine if r['ItemID']==item) for item in ['8501001','1002']})
fact={'bp':[{k:r.get(k,'') for k in ['ID','TaskID','Pack','RewardGroup']} for r in bp],'levels':len(rw),'raw_counts':sorted({r['Count'] for r in rw}),
      'reward_item_ids':sorted({r['ItemID'] for r in rs if r.get('RewardID','').isdigit() and 63500<=int(r['RewardID'])<63560}),
      'tracks':totals,'all_paid_shovels':2*totals[0]['8501001']+totals[1]['8501001']+totals[2]['8501001'],
      'all_paid_gems':2*totals[0]['1002']+totals[1]['1002']+totals[2]['1002']}
(ROOT/'numeric_facts.json').write_text(json.dumps(fact,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(fact,ensure_ascii=False,indent=2))
