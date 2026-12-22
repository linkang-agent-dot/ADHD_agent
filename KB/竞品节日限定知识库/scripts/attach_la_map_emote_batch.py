"""Attach the visually reviewed eleven named LA world emotes, preserving original record kinds."""
import hashlib,json
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parent.parent
CACHE=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117')
batch_path=ROOT/'美术资产/LA_行军表情_还原批次_20261119.json'
batch=json.loads(batch_path.read_text(encoding='utf-8'))
source=json.loads((ROOT/'美术资产/LA_行军表情_原链与候选_20261119.json').read_text(encoding='utf-8'))
by_key={r['key']:r for r in source['rows']}
index=json.loads((ROOT/'美术资产/八款游戏皮肤索引.json').read_text(encoding='utf-8'))
records={r['key']:r for r in index['records']}
overlay_path=CACHE/'native_appearance_overlays.json'
raw=overlay_path.read_text(encoding='utf-8');overlays=json.loads(raw)
assert len(batch['rows'])==11 and len(by_key)==11
for row in batch['rows']:
    key=row['key'];s=by_key[key];e=json.loads(Path(row['result']).read_text(encoding='utf-8'))
    assert key not in overlays or overlays[key].get('native_spine_proof')==row['result'],'Different existing overlay needs review: '+key
    assert records[key]['name']==s['name']==row['name'] and e['animation']==s['animation']
    assert 'Full-cycle GPU alpha union' in e['render_metadata']['viewportFit']
    gif=Path(e['gif']);assert hashlib.sha256(gif.read_bytes()).hexdigest()==e['gif_sha256']
    with Image.open(gif) as im:
        assert im.n_frames==e['frames'] and im.size==(512,512)
        durations=[]
        for i in range(im.n_frames):im.seek(i);durations.append(im.info['duration'])
    assert durations==e['frame_durations_ms'] and abs(sum(durations)/1000-e['duration_seconds'])<.006
    bundle=Path(e['source_bundle']);receipt=json.loads(bundle.with_suffix(bundle.suffix+'.receipt.json').read_text(encoding='utf-8'))
    assert receipt['http']==200 and receipt['exit']==0 and receipt['bytes']==bundle.stat().st_size
    assert hashlib.sha256(bundle.read_bytes()).hexdigest()==e['source_bundle_sha256']
    file={'bundle':s['original_bundle']['bundle'],'bytes':bundle.stat().st_size,'sha256':e['source_bundle_sha256'],'source_url':'https://gamelab.tap4fun.com'+receipt['endpoint']}
    resource_key=Path(s['spine_prefab']).stem
    note=f"原Spine动作还原：{s['name']}，原动作 {e['animation']} 完整周期 {e['duration_seconds']:.3f} 秒 / {e['frames']} 帧。原始骨骼、图集与纹理；2D原资源还原，非原客户端实拍；未加载世界宿主和Unity专用模板/描边Shader。源数据1.0.108，不断言与当前热更837一致。"
    binding=f"MapSkinInfo.id={s['skin_id']},type=8 → MapEmoji.id={s['mapemoji_id']},MapSkinInfoId={s['skin_id']},spine_prefab={s['spine_prefab']},animation={s['animation']} → {s['original_bundle']['asset']} → 原SkeletonBinary/atlas/Texture2D。"
    overlays[key]={'preview_image':{'path':str(gif),'label':'原Spine动作还原 · 完整周期 GIF','source_url':file['source_url'],'width':512,'height':512,'frames':e['frames'],'description':note,'binding':binding},'source_level':'原Spine动作还原 GIF','asset_status':note,'native_resource_key':resource_key,'native_bundle_files':[file],'native_resource_links':[{'label':'原始世界表情Prefab、骨骼、图集与纹理','url':file['source_url']}],'prior_resource_preview':records[key].get('preview_image'),'native_spine_proof':row['result']}
    overlays[key]['native_animation']=e['animation']
    e.update(status='reviewed_attached_pending_web_verification',reviewed_all_frames=True,review_basis='Final full-cycle contact sheet visually checked: identifiable complete character/props and original action, fixed camera; raw source topology remains intact.',expected_resource_key=resource_key)
    Path(row['result']).write_text(json.dumps(e,ensure_ascii=False,indent=2),encoding='utf-8')
    row.update(status=e['status'],reviewed_all_frames=True,expected_resource_key=resource_key,gif_sha256=e['gif_sha256'])
assert overlay_path.read_text(encoding='utf-8')==raw,'Concurrent overlay change'
overlay_path.write_text(json.dumps(overlays,ensure_ascii=False,indent=2),encoding='utf-8')
batch.update(reviewed=True,published=False,total_frames=sum(r['frames'] for r in batch['rows']),scope=source['scope'],source_version=source['source_version'])
batch_path.write_text(json.dumps(batch,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'attached':len(batch['rows']),'frames':batch['total_frames'],'core_category':'march_emote','native_mp4_added':0},ensure_ascii=False))
