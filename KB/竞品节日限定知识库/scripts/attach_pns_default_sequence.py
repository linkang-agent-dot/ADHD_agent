"""Attach the reviewed original eight-frame P&S infantry sample; preserve its prior icon."""
import hashlib,json
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parent.parent;CACHE=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117')
folder=CACHE/'puzzles_and_survival/march_motion/default_infantry_candidate'
p=folder/'candidate.json';e=json.loads(p.read_text(encoding='utf-8'));key=e['record']
assert e['frames']==8 and e['durations_ms']==[100]*8 and e['cycle_seconds']==.8
gif=Path(e['gif']);assert hashlib.sha256(gif.read_bytes()).hexdigest()==e['sha256']
with Image.open(gif) as im:assert im.n_frames==8;size=im.size
index=json.loads((ROOT/'美术资产/八款游戏皮肤索引.json').read_text(encoding='utf-8'))
record=next(r for r in index['records'] if r['key']==key)
assert record['resource_keys']['model']=='army' and record['name']=='初始'
overlay_path=CACHE/'native_appearance_overlays.json';raw=overlay_path.read_text(encoding='utf-8');overlays=json.loads(raw)
assert key not in overlays,'Existing overlay must be reviewed before replacing'
files=[]
for source in [Path(e['source_bundle']),Path(e['shadow']['source']),Path(json.loads(Path(e['prefab_evidence']).read_text(encoding='utf-8'))['source'])]:
    meta=json.loads(source.with_suffix(source.suffix+'.receipt.json').read_text(encoding='utf-8'))
    assert meta['http']==200 and meta['exit']==0 and meta['bytes']==source.stat().st_size
    files.append({'bundle':source.name,'bytes':source.stat().st_size,'sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'source_url':'https://gamelab.tap4fun.com'+meta['endpoint']})
note='原序列帧还原：初始行军的一种默认双步兵编队；原world Sprite方向2，8帧×0.1秒，完整走路周期0.8秒。保留原阴影、轴心和配置间距/缩放；镜头跟随单位，归一化整体位移。不是原客户端实拍；不代表其它兵种组合、行军皮肤或拖尾。'
overlays[key]={'preview_image':{'path':str(gif),'label':'原序列帧还原 · 默认步兵编队 GIF','source_url':files[0]['source_url'],'width':size[0],'height':size[1],'frames':8,'description':note,'binding':'MarchModel.id1/worldformation=army → CommonLineItem默认fighterModels[1]=1 → MapConfig步兵双人位置/0.9缩放 → bubing_walk_2_0..7；WorldMapBaseSprite原frameTime≈0.1秒；原shadow Sprite。'},'source_level':'原序列帧还原 GIF','asset_status':note,'native_resource_key':'army','native_bundle_files':files,'native_resource_links':[{'label':'原始步兵序列帧图集','url':files[0]['source_url']},{'label':'原始阴影图集','url':files[1]['source_url']},{'label':'原始行军Prefab与播放间隔','url':files[2]['source_url']}],'prior_resource_preview':record.get('preview_image'),'native_sequence_proof':str(p)}
assert overlay_path.read_text(encoding='utf-8')==raw,'Overlay changed concurrently'
overlay_path.write_text(json.dumps(overlays,ensure_ascii=False,indent=2),encoding='utf-8')
e.update(status='reviewed_attached_pending_web_verification',reviewed_all_frames=True,review_basis='Eight-frame contact sheet: complete identifiable two-infantry formation, direction and original shadow; no placeholder or client screenshot',expected_resource_key='army')
p.write_text(json.dumps(e,ensure_ascii=False,indent=2),encoding='utf-8')
(ROOT/'美术资产/P&S_初始行军原序列还原_20261119.json').write_text(json.dumps(e,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'key':key,'gif':str(gif),'frames':8,'cycle_seconds':.8,'original_bundles':len(files),'prior_preview_reference_preserved':True,'prior_preview_existed':bool(record.get('preview_image'))},ensure_ascii=False))
