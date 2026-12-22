from pathlib import Path
import subprocess,re,json
R=Path(__file__).parent;P=R.parents[1];SHA='f6c7136e730eebc837eb6152f41d4e798a064cd2'
def frozen(path):return subprocess.check_output(['git','-C','C:/x3-project','show',SHA+':'+path])
client='client/Assets/'
prefabs=['FishingGame/FishingWeightRank','FishingGame/UiFishingAtlas','FishingGame/UIFishBasket','FishingGame/UiFishSelect','FishingGame/UiFishWeightRank','FishingGame/UIFishOrderRule','FishingGame/UiFishGet','FishingGame/UiFishingResult','FishingGame/FishingUnlockList','Recharge/UICombinationPack','Activity/UIMonopolyAchievementPkg','Package/UIPackCommonPop','Public/UIRankTemplate','Public/UIRankAwardTemplate','Public/UIRuleDesc','Activity/UiActivityCommonRules','Common/DoubleConfirm','Map/UIConfirmPopup']
sources={}
for n in prefabs:
 path=client+'Res/UI/Prefab/'+n+'.prefab';p=R/'frozen'/Path(n+'.prefab.txt');p.parent.mkdir(parents=True,exist_ok=True);raw=frozen(path);p.write_bytes(raw);sources[n]={'path':path,'snapshot':str(p),'bytes':len(raw)}
cs=['UI/Actv/FishingGame/FishingGameNavigation','UI/Actv/FishingGame/UIActivityFishGame','UI/Actv/FishingGame/UIActivityFishGame.ActivityLayout','UI/Actv/FishingGame/FishingWeightRank','UI/Actv/FishingGame/UIFishBasket','UI/Actv/FishingGame/UiFishSelect','UI/Actv/FishingGame/UiFishWeightRank','UI/Actv/FishingGame/UiFishingAtlas','UI/Actv/FishingGame/UIFishOrderRule','UI/Actv/FishingGame/FishingGamePopupLayout','UI/Actv/FishingGame/FishingGameFishGrid','UI/Actv/FishingGame/FishingGameCardWidget','UI/Actv/FishingGame/FishingGameRewardWidget','UI/Actv/FishingGame/FishingGameAvatar','UI/Actv/FishingGame/FishingGameQualityArt','UI/Actv/FishingGame/FishingGameText']
for n in cs:
 path=client+'Scripts/'+n+'.cs';raw=frozen(path);p=R/'frozen/code'/Path(n).name;p=p.with_suffix('.cs.txt');p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw);sources[n]={'path':path,'snapshot':str(p),'bytes':len(raw)}
js=(P/'revision-v2/native.js').read_text(encoding='utf-8');calls=re.findall(r"(?:showOverlay|modalBox)\('([^']+)'",js)
(R/'source-index.json').write_text(json.dumps({'basis':SHA,'web_overlays':sorted(set(calls)),'sources':sources},ensure_ascii=False,indent=2),encoding='utf-8');print('Web overlay names:',sorted(set(calls)));print('Frozen sources',len(sources));print('Descriptor-matched screens prepared')
