"""Record viewed original frames and rebuild the current gallery source handoff."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE = Path(r'D:\gamelab_cache\art_inventory_20261117')
meta = json.loads((CACHE/'wos_gallery_source.info.json').read_text(encoding='utf-8'))
assert meta['id']=='O-GIC2xXmnU' and meta['upload_date']=='20260401'
frames = [
    (228,'wos_gallery_main_0348.png','奖励/任务两页签与多轨奖励'),
    (247,'wos_gallery_epic_0407.png','第一档总奖励预览；双倍每日任务权益；按钮5,99 $'),
    (257,'wos_gallery_legend_0417.png','第二档总奖励预览；14天城装；按钮23,99 $'),
    (277,'wos_gallery_tasks_0437.png','任务目标、进度与领奖物资'),
    (295,'wos_gallery_shop_0455.png','三列商店，城装45000活动代币，销售限时角标'),
    (307.5,'wos_gallery_world_0507_5.png','详情标题无期限，世界主城预览'),
    (310,'wos_gallery_skin_0510.png','同详情城内炉子预览')]
payload = {'video_id':meta['id'],'url':'https://www.youtube.com/watch?v='+meta['id'],
           'uploader':meta['uploader'],'upload_date':meta['upload_date'],'duration':meta['duration'],
           'evidence_type':'原视频人工看图记录；非执行购买，非OCR推断',
           'display_prices':['5,99 $','23,99 $'],'iso_currency':None,
           'scope':'External sample; no package version/product/server mapping established.',
           'frames':[]}
for second,name,observation in frames:
    path = CACHE/name
    assert path.is_file() and path.stat().st_size>1000
    payload['frames'].append({'second':second,'path':str(path),'observation':observation})
(CACHE/'wos_gallery_video_evidence.json').write_text(json.dumps(payload,ensure_ascii=False,indent=2),encoding='utf-8')
status_path = ROOT/'research_status.json'
status = json.loads(status_path.read_text(encoding='utf-8'))
status['wos']['summary']='旧1.33.9独立；raw_1.34.19补3城体验/一行军累充、9外观资源链；焕彩画廊付费附每日任务双倍，原帧两档5,99 $/23,99 $、14天总览及45000代币永久商店，ISO币种/特殊产品与同版绑定待补'
status_path.write_text(json.dumps(status,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'video':meta['id'],'frames':len(frames),'status':'recorded; product/ISO currency unresolved'},ensure_ascii=False))
