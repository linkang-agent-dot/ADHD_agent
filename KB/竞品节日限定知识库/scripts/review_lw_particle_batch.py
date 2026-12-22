"""Persist the actual six-appearance visual review; a clipped effect is not accepted."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
DEST=ROOT/'美术资产/交付暂存/A主城_20261119/LastWar原DLC_首批10配置6外观'
path=DEST/'manifest.json';manifest=json.loads(path.read_text(encoding='utf-8'))
passed={'10007','15005','15007','15012','15014'}
for appearance in manifest['appearances']:
    ok=appearance['id'] in passed;appearance['qualified']=ok;appearance['self_visual_review']='通过' if ok else '不过'
    appearance['review_note']='已看原机位正向诊断图、首中末表；主体及原影完整、纯底、无粉材质；原PS运动/时长由420原帧核验支持' if ok else '顶部上升气泡部分帧出界（max_foreground_edge_pixels=130）；不计合格，扩大原机位取景重录'
for record in manifest['records']:
    ok=record['appearance_id'] in passed;record['qualified']=ok;record['self_visual_review']='通过' if ok else '不过'
    record['gap']='原URP全场景/后处理未重建；此件为原Shader/原生PS的中性预览宿主，待leader批次审查' if ok else '上升气泡部分帧出界，G4完整表现待扩大原机位取景重录；不计合格'
    (DEST/'逐款JSON'/(record['id']+'.json')).write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf-8')
manifest.update(self_review='已逐款审：5外观/9配置通过，南瓜坩埚1配置不过待重录',self_qualified_appearances=5,self_qualified_configurations=9,blocked_appearances=1,ready_for_gallery=False)
path.write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:manifest[k] for k in ['self_review','self_qualified_appearances','self_qualified_configurations','blocked_appearances','ready_for_gallery']},ensure_ascii=False))
