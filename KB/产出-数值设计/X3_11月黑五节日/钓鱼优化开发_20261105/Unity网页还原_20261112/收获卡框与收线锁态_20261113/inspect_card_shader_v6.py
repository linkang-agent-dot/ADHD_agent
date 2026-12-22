import json
from pathlib import Path
case=Path(__file__).parent;p=case/'inspection.json';d=json.loads(p.read_text(encoding='utf-8'))
target='E:/x3p-wt-fishing-review-fixes-20261113/client/Assets/Res/Shader/UI/FishingHarvestQuality20261112.shader'
if target not in d['targets']:d['targets'].append(target)
d['nodes'].append({'path':'UiFishingResult/ApprovedHarvest/Design850/FishCard/Frame + ParchmentMask/Parchment','parent_chain':['UIRoot','UiFishingResult','ApprovedHarvest','Design850','FishCard'],'layout_owner':'InitHarvest; same 320x409 rect and 5deg rotation','layout':{'frame_sprite':'DK_FishingGame_HarvestEmptyFrame20261112','source_pixels':[618,790],'overlay_rect':[224,322],'overlay_offset':[0,-11.5],'root_cause':'Both images use the entire gold-decorated source. Rectangular neutral overlay includes original gold corner ornaments even after replacing RectMask2D with stencil. Thus non-gold qualities still show second gold corners.'},'binding_review':'Remove duplicate Parchment image. Preserve paper in the existing dedicated quality shader using local card coordinates; frame and ornaments share one image/one tint, while separately rendered fish/name remain unchanged. Gold quality3 keeps native material.'})
p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
