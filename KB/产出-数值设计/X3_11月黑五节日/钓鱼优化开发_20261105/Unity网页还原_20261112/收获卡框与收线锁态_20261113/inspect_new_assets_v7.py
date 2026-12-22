from pathlib import Path
import json
case=Path(__file__).parent;p=case/'inspection.json';d=json.loads(p.read_text(encoding='utf-8'));wt=Path('E:/x3p-wt-fishing-review-fixes-20261113')
for color in ['Green','Blue','Purple','Orange']:
 for ext in ['.png','.png.meta']:
  t=str(wt/('client/Assets/Res/UI/Spirits/FishingHarvest20261112/FishingGame_AtlasQuality'+color+'20261113'+ext))
  if t not in d['targets']:d['targets'].append(t)
d['references'] += [str(case/'atlas-card-prefab-tree-v7.json'),'C:/x3-project/client/Assets/Scripts/UI/Actv/UiActivityCommonRules.cs','C:/x3-project/client/Assets/Res/UI/Prefab/Activity/UiActivityCommonRules.prefab']
d['nodes'].append({'path':'UiFishingAtlas/Book/PageRight/Card/FishCard/Quality1..4/Layout/AtlasQualityArt','parent_chain':['UiFishingAtlas','Book','PageRight','Card','FishCard','QualityN','Layout'],'layout_owner':'Existing rect220x54 at0,-40; existing Layout/Txt180x48','layout':{'old_sprite':'Assets/Res/UI/Spirits/CommonNew/img_bm_anniu_jianding_2.png','new_sprites':'4 GRFal verified transparent768x160 frames; preserve220x54 slot, setSimple and preserveAspect','palette':'1green 2blue 3purple 4orange'},'binding_review':'DetailCardWidget.Bind chooses color-mapped DK for AtlasQualityArt; original localized quality word remains separate. All4 new images+meta+Display_FishingGame/Path_FishingGame/tableResInfo/DisplayKeyConfig included.'})
d['nodes'].append({'path':'Right wood board rules -> native UiActivityCommonRules','parent_chain':['UIRoot','UiActivityCommonRules','loop list ItemTitle/ItemText'],'layout_owner':'Existing native rule window looplist with dynamic-height content, 2 tab contents','layout':{'previous_failure':'UIConfirmPopup fixed description rect clips long real rule body in runtime-v6/board_level_target_rules.png','adopted_case':'UiActivityCommonRules native data API has Title,Contents, tab names and ItemText; no change to shared template'},'binding_review':'Separate native level and extra-target tabs, real target reward formula; no purchases or new game state mutation.'})
p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
print('v7 assets and rules case registered')
