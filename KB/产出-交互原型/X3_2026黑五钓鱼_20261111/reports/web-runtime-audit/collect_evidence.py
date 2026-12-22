"""Archive read-only commit excerpts and physical TSV line references for handoff."""
from pathlib import Path
import subprocess,json,csv,io,hashlib
R=Path(__file__).parent;P=R.parents[1]
SHA='f6c7136e730eebc837eb6152f41d4e798a064cd2'
UI='client/Assets/Scripts/UI/Actv/FishingGame/'
SERVER='server/GameServer.Hotfix/PlayerMeta/Activity/FishingGame/'
def blob(path):return subprocess.check_output(['git','-C','C:/x3-project','show',SHA+':'+path]).decode('utf-8-sig')
spec={
 UI+'UIActivityFishGame.cs':[(25,64),(203,215),(319,358),(365,383)],
 UI+'FishingGameNavigation.cs':[(79,115),(124,168)],
 UI+'FishingWeightRank.cs':[(35,84),(99,138),(145,170)],
 UI+'UIFishBasket.cs':[(14,74)],
 UI+'UiFishWeightRank.cs':[(28,58),(116,145)],
 UI+'UiFishingAtlas.cs':[(150,162)],
 UI+'UiFishingResult.cs':[(26,47),(106,116)],
 UI+'UiFishGet.cs':[(35,48)],
 UI+'UIFishPiggyBank.cs':[(12,17),(75,108)],
 'client/Assets/Scripts/Entity/Player/Activity/ActivityMeta.FishingGame.Gift.cs':[(12,54)],
 'client/Assets/Scripts/UI/Actv/UIMonopolyAchievementPkg.FishingGame.cs':[(38,60)],
 'client/Assets/Scripts/UI/Recharge/UICombinationPack.cs':[(118,198),(238,268)],
 'client/Assets/Scripts/UI/Recharge/UICombinationPack.PackWidget.cs':[(14,51),(67,120)],
 'client/Assets/Scripts/UI/Actv/UIActvBattlePassScore.cs':[(149,185),(340,345)],
 'client/Assets/Scripts/UI/Actv/UIActvExchange.ExchangeItem.cs':[(84,124)],
 'client/Assets/Scripts/UI/Actv/UIActvPuzzle.SquareItem.cs':[(35,65)],
 'client/Assets/Scripts/CSShared/Common/Const/ActivityConst.cs':[(29,35),(63,69)],
 SERVER+'Catch.cs':[(198,225),(258,270)],
 SERVER+'FishingGameRules.cs':[(126,148),(170,209)],
}
sources={}
for path,ranges in spec.items():
 s=blob(path);sources[path]={'sha256':hashlib.sha256(s.encode()).hexdigest(),'excerpts':[{'line':i,'text':t}for i,t in enumerate(s.splitlines(),1)if any(a<=i<=b for a,b in ranges)]}
tables={
 'ActvOnline__ActvOnline':('GroupId',{'178'}),
 'Pack__ChainPack':('ID',{'960'}),
 'ActvFishingGameCfg__ActvFishingGameCfg':('ID',{'21219100'}),
 'ActvFishingGameLevel__ActvFishingGameLevel':('FarmID',{'21760002'}),
 'ActvFishingGameRank__ActvFishingGameRank':('Scope',{'OVERALL_POINT','DAILY_POINT'}),
 'ActvFishingGameOrderRule__ActvFishingGameOrderRule':('RuleKind',{'ORDER_QUALITY_WEIGHT','FISH_QUALITY_WEIGHT','TARGET_REFRESH','TARGET_SCORE','TARGET_HIT_REWARD','TARGET_COMPLETE_REWARD','PIGGY_TIER'}),
 'ActvExchange__ActvExchange':('ContentID',{'8502'}),
 'ActvTask__ActvTask':('ContentID',{'34304'}),
 'ActvBattlePassScore__BattlePassScore':('ID',{'9203'}),
 'ActvBattlePassScore__BattlePassScoreReward':('Group',{'9230'}),
 'ActvPuzzle__ActvPuzzle':('ID',{'1846'}),
 'ActvPuzzle__ActvPuzzleTask':('Group',{'117'}),
}
for name,(field,values) in tables.items():
 path='gdconfig/tsv/'+name+'.tsv';s=blob(path);reader=csv.reader(io.StringIO(s),delimiter='\t');header=None;matched=[];last=0
 for row in reader:
  start=last+1;last=reader.line_num
  if row and row[0].strip().casefold()=='id':header=row;continue
  if not header:continue
  idx=header.index(field)
  if len(row)>idx and row[idx] in values:matched.append({'line':start,'values':{k:v for k,v in zip(header,row) if k and not k.startswith('列') and v}})
 sources[path]={'sha256':hashlib.sha256(s.encode()).hexdigest(),'count':len(matched),'rows':matched}
assert sources['gdconfig/tsv/ActvExchange__ActvExchange.tsv']['count']==16
assert sources['gdconfig/tsv/ActvTask__ActvTask.tsv']['count']==10
assert sources['gdconfig/tsv/ActvBattlePassScore__BattlePassScoreReward.tsv']['count']==20
assert sources['gdconfig/tsv/ActvPuzzle__ActvPuzzleTask.tsv']['count']==25
web=P/'revision-v2'/'native.js';lines=web.read_text(encoding='utf-8').splitlines();needles=['targetFish=','S.targetReward){','targetBonus=3','function ranking','function basket','function achievement',"if(tab==='exchange')","if(tab==='pass')","if(tab==='supply')","if(tab==='puzzle')","if(a==='record')","if(a==='buyrod')","if(a==='buyall')",'function piggy']
web_refs=[{'line':i,'text':t}for i,t in enumerate(lines,1)if any(n in t for n in needles)]
prefabs={}
for path,pattern in [
 ('client/Assets/Res/UI/Prefab/FishingGame/FishingWeightRank.prefab',r'/(Tab1|Tab2|Rank1|Rank2|MyRank1|MyRank2|B2Empty)$'),
 ('client/Assets/Res/UI/Prefab/Recharge/UICombinationPack.prefab',r'/BtnBuyAll$'),
 ('client/Assets/Res/UI/Prefab/FishingGame/UIFishBasket.prefab',r'/(Empty|Full|scrollview|BtnGreenS1)$'),
 ('client/Assets/Res/UI/Prefab/FishingGame/UiFishingResult.prefab',r'/(Board2|PortraitPanel|ApprovedLevel|ApprovedConfirm)$')]:
  out=subprocess.check_output(['python','-X','utf8',str(R/'inspect_prefab.py'),path,pattern]);prefabs[path]=json.loads(out)
with (P/'index.html').open('rb') as f:html_sha=hashlib.file_digest(f,'sha256').hexdigest()
assert html_sha=='efde818bafaf60a99d66f8eb32a19f0b69c5eba1ddbeed487fff822f21ef4a12'
result={'basis_commit':SHA,'working_branch_observed':'local/bf-df11-merge-20261027','scope':'Read-only code/prefab/config audit. No shared source changes, Unity operation or image/video decoding. Deployed runtime pixels and currently loaded client version unverified. TSV lines are physical start lines including multiline quoted headers.','sources':sources,'prefab_nodes':prefabs,'web_source':str(web),'web_refs':web_refs,'html_sha256_unchanged':html_sha}
(R/'audit-evidence.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print('EVIDENCE',len(sources),'committed source/config files,',len(prefabs),'prefabs; counts16/10/20/25 verified; webpage unchanged')
