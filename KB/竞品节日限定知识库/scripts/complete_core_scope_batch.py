"""Archive a frozen three-category gallery batch only after fresh local/online proofs."""
import hashlib,json
from datetime import datetime
from pathlib import Path
from core_appearance_scope import CORE_CATEGORIES
assert [r['id'] for r in CORE_CATEGORIES]==['city','march_fx','march_emote'],'Historical emote-scope finalizer retired; use ABC proofs and write_abc_gallery_handoff.py'
ROOT=Path(__file__).resolve().parent.parent;CACHE=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117')
target=CACHE/'demo/index.html';sha=hashlib.sha256(target.read_bytes()).hexdigest()
folders=['core_native_regression_final_20261119','core_scope_verification_20261119','la_spine_emote_verification_20261119']
proofs={}
for folder in folders:
    for prefix in ['', 'online-']:
        p=CACHE/folder/(prefix+'verification.json');d=json.loads(p.read_text(encoding='utf-8'))
        assert d['result']=='PASS' and d['online']==bool(prefix)
        assert d['views'] and all(v['tested_targets'][str(target)]==sha for v in d['views'])
        proofs[(folder,bool(prefix))]=(p,d)
native=proofs[(folders[0],True)][1];core=proofs[(folders[1],True)][1];emote_path,emote=proofs[(folders[2],True)]
assert native['copy_binding_checked'] and len(native['original_client_previews'])==36
assert len(core['cases'])==24 and core['archive_gif_and_video_retained']
assert emote['appearances']==11 and emote['frames']==396 and emote['html_sha256']==sha
now=datetime.now().astimezone();batch_path=ROOT/'美术资产/LA_行军表情_还原批次_20261119.json'
batch=json.loads(batch_path.read_text(encoding='utf-8'));cases={r['key']:r for r in emote['cases']}
for row in batch['rows']:
    case=cases[row['key']];assert case['download_sha256']==row['gif_sha256'] and case['resource_key']==row['expected_resource_key']
    row.update(status='published_online_verified',web_verification=str(emote_path))
    p=Path(row['result']);d=json.loads(p.read_text(encoding='utf-8'));d.update(status='published_online_verified',web_verification=str(emote_path));p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
batch.update(published=True,published_at=now.isoformat(),web_verification=str(emote_path),page_source_sha256=sha,gui_evidence=str(ROOT/'美术资产/网页验收_核心三类/gui-evidence.json'))
batch_path.write_text(json.dumps(batch,ensure_ascii=False,indent=2),encoding='utf-8')
p=ROOT/'美术资产/核心三类_进度矩阵_20261119.json';matrix=json.loads(p.read_text(encoding='utf-8'));matrix.update(online_verified_at=now.isoformat(),web_verification=str(proofs[(folders[1],True)][0]),page_source_sha256=sha);p.write_text(json.dumps(matrix,ensure_ascii=False,indent=2),encoding='utf-8')
p=ROOT/'美术资产/动态外显_分工进度.json';raw=p.read_text(encoding='utf-8');d=json.loads(raw)
d.update(updated_at=now.isoformat(),user_acceptance_scope={'core':['主城皮肤','行军特效','行军表情'],'motion_evidence':'原客户端MP4或原资源动态还原GIF + 线上PASS','archive_only':['主城特效','铭牌','聊天气泡','头像框','行军皮肤'],'source_kind_mapping':matrix['source_kind_mapping'],'no_icon_as_motion':True},core_scope_matrix=str(ROOT/'美术资产/核心三类_进度矩阵_20261119.json'),core_scope_online_verification=str(proofs[(folders[1],True)][0]),la_spine_emote_batch=str(batch_path),la_spine_emote_count=11,la_spine_emote_frames=396,source_gif_total=16,source_gif_frames=1020,la_original_client_verified_count=36)
for stream in d.get('streams',[]):
    if stream.get('owner')=='root':stream.update(status='three_core_categories_la_emotes_published_online_passed',confirmed='LA主城13配置/12外观已有展示；新增具名行军表情11款原Spine完整周期396帧；行军特效独立源未取到。16源GIF/1020帧与36实拍分栏，8款×3类整款全齐0/8。')
assert p.read_text(encoding='utf-8')==raw;p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
p=ROOT/'美术资产/原资源动态还原_接管.md';lines=p.read_text(encoding='utf-8').splitlines();indices=[i for i,line in enumerate(lines) if line.startswith('> **验收口径') or line.startswith('> **当前范围')];assert len(indices)==1
lines[indices[0]]='> **当前范围（11-19 本窗口最新用户授权派送，先读）**：核心只有 **主城皮肤 / 行军特效 / 行军表情**。原客户端MP4或原资源动态还原GIF均可，需线上PASS；原表“地图表情”归入行军表情并保留原称。主城特效、铭牌、聊天、头像框及旧行军皮肤停止扩展，已有内容留在“已有其他外显”。按游戏补三类，独立缺口不补数；[8款×3类矩阵](核心三类_进度矩阵_20261119.json)。历史[审查标准](外显预览_审查合格标准.md)及[分类案例](外显预览_审查标准_分类表现案例_20261119.html)仍作构图/来源参考，其中旧“行军皮肤”范围不覆盖本条最新要求。'
p.write_text('\n'.join(lines)+'\n',encoding='utf-8')
history_path=Path.home()/'.demo-tap4fun-history.json';history=json.loads(history_path.read_text(encoding='utf-8'))
history.append({'name':'gamelab-skin-library_c201','url':'https://demo.tap4fun.com/gamelab-skin-library_c201/','source':str(CACHE/'demo'),'login':True,'time':now.strftime('%Y-%m-%d %H:%M'),'change':'核心改为主城皮肤/行军特效/行军表情；LA11具名表情396帧原Spine GIF新增；累计16源GIF/1020帧，36原客户端MP4保留；本地/线上全回归、24路三类及11款专项PASS','source_sha256':sha})
history_path.write_text(json.dumps(history,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'published':True,'source_gifs':16,'source_frames':1020,'native_mp4':36,'new_emotes':11,'core_matrix':'8×3','completed_games':matrix['completed_games'],'next':'WOS source gaps bounded; continue exact original-source trace in gallery order'},ensure_ascii=False))
