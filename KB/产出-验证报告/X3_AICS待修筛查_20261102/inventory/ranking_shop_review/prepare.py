import sys
sys.dont_write_bytecode=True
import pathlib,subprocess,json,hashlib,csv
R=pathlib.Path(__file__).parent;S=R/'source';S.mkdir(exist_ok=True);REF='4cdbb11f1114365b904bd557a05d15209e4e597b'
paths=['client/Assets/Scripts/UI/Activity/UIActvMarble.cs','client/Assets/Scripts/UI/Actv/ActvRank.cs','client/Assets/Scripts/UI/Tools/UIHelper.Rank.cs','client/Assets/Scripts/Entity/Player/Activity/ActivityMeta.cs','client/Assets/Scripts/CSSharedHotfix/Game/Activity/ActivityTriggerConditions/ActivityMarbleCondition.cs','client/Assets/Scripts/CSSharedHotfix/Game/Activity/ActivityTriggerConditions/PlayerActivityTriggerConditionBase.cs','client/Assets/Scripts/CSSharedHotfix/Game/Activity/ActivityTriggerConditions/ActivityLuckyWheelCondition.cs','gdconfig/tsv/ActvOnline__ActvOnline.tsv','gdconfig/tsv/ActvMarble__ActvMarble.tsv','gdconfig/tsv/Rank__RankCfg.tsv']
manifest=[]
for p in paths:
 b=subprocess.run(['git','show',REF+':'+p],cwd=r'C:\x3-project',capture_output=True,check=True).stdout;out=S/pathlib.Path(p).name;out.write_bytes(b);manifest.append({'ref':REF,'path':p,'snapshot':str(out.relative_to(R)),'sha256':hashlib.sha256(b).hexdigest()})
(R/'source_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
def table(n):
 with (S/n).open(encoding='utf-8-sig',newline='') as f:rows=list(csv.reader(f,delimiter='\t'))
 i=next(i for i,r in enumerate(rows) if r and r[0]=='ID');return [dict(zip(rows[i],r)) for r in rows[i+1:] if r and r[0].isdigit()]
ao=next(r for r in table('ActvOnline__ActvOnline.tsv') if r['ID']=='101042');marble=next(r for r in table('ActvMarble__ActvMarble.tsv') if r['ID']=='8511');ranks=[r for r in table('Rank__RankCfg.tsv') if r['ID'] in ['2032','2033']]
(R/'config_chain.json').write_text(json.dumps({'ActvOnline':ao,'ActvMarble':marble,'Ranks':ranks,'not_asserted_production_snapshot':True},ensure_ascii=False,indent=2),encoding='utf-8')
old=pathlib.Path(r'C:\ADHD_agent\KB\产出-数据分析\X3_公会远航赛_灰度监控_20261029\20261102_BUG复查_095056\purchase_cases\diamond_followup\repro\ActualMethodProbe.csproj')
(R/'ActualRankProbe.csproj').write_text(old.read_text(encoding='utf-8'),encoding='utf-8')
print('fixed_source_snapshots',len(paths),'AO101042_content',marble['ID'],'serverRank',marble['ServerRank'])
