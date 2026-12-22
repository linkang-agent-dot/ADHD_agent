import sys
sys.dont_write_bytecode=True
import pathlib,json,subprocess,csv,hashlib,datetime as dt,re
R=pathlib.Path(__file__).parent;S=R/'payment_source';S.mkdir(exist_ok=True);REF='4cdbb11f1114365b904bd557a05d15209e4e597b'
paths=['gdconfig/tsv/ActvBattlePassScore__BattlePassScore.tsv','gdconfig/tsv/TimeCycle__TimeCycle.tsv','gdconfig/tsv/Pack__Pack.tsv','server/GameServer.Hotfix/PlayerMeta/Activity/ActivityMeta.BattlePassScore.cs','client/Assets/Scripts/CSSharedHotfix/Game/Activity/ActivityTriggerConditions/ActivityBattlePassScoreCondition.cs','server/GameServer.Hotfix/PlayerMeta/TimeCycleMeta.cs','client/Assets/Scripts/CSShared/Common/Const/TimeCycleConst.cs','server/GameServer.Hotfix/PlayerMeta/Activity/ActivityMeta.cs']
manifest=[]
for p in paths:
 b=subprocess.run(['git','show',REF+':'+p],cwd=r'C:\x3-project',capture_output=True,check=True).stdout;out=S/pathlib.Path(p).name;out.write_bytes(b);manifest.append({'ref':REF,'path':p,'snapshot':str(out.relative_to(R)),'sha256':hashlib.sha256(b).hexdigest()})
def table(p):
 with p.open(encoding='utf-8-sig',newline='') as f:rows=list(csv.reader(f,delimiter='\t'))
 i=next(i for i,r in enumerate(rows) if r and r[0]=='ID');return [dict(zip(rows[i],r)) for r in rows[i+1:] if r and r[0].isdigit()]
bp=next(r for r in table(S/'ActvBattlePassScore__BattlePassScore.tsv') if r['ID']=='2290');tc=next(r for r in table(S/'TimeCycle__TimeCycle.tsv') if r['ID']=='1104');ao=next(r for r in table(R/'source'/'ActvOnline__ActvOnline.tsv') if r['ID']=='102290')
cfg={'fixed_ref':REF,'AO102290':{k:v for k,v in ao.items() if v and not k.startswith('列')},'BP2290':{k:v for k,v in bp.items() if v and not k.startswith('列')},'TimeCycle1104':{k:v for k,v in tc.items() if v and not k.startswith('列')},'paid_packs':[{k:v for k,v in r.items() if v and not k.startswith('列')} for r in table(S/'Pack__Pack.tsv') if r['ID'] in ['130190','130191']],'source_manifest':manifest}
(R/'payment_rules_config.json').write_text(json.dumps(cfg,ensure_ascii=False,indent=2),encoding='utf-8')
for f in ['ActivityBattlePassScoreCondition.cs','ActivityMeta.BattlePassScore.cs']:
 lines=(S/f).read_text(encoding='utf-8-sig').splitlines()
 needles=['OnAddActivity','OnDayUpdate','purchased =','purchased |=','purchased &=','OnPurchase','OnBuy','RecycleScoreBattlePassReward','OnRefund']
 hits=[{'line':i,'text':l.strip()} for i,l in enumerate(lines,1) if any(x in l for x in needles)]
 print(f,json.dumps(hits,ensure_ascii=False),flush=True)
print(json.dumps({'BP2290':cfg['BP2290'],'TimeCycle1104':cfg['TimeCycle1104']},ensure_ascii=False))
