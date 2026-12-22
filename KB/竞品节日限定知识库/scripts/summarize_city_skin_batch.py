"""Build a non-destructive city-only overlay for the single gallery owner to import."""
import hashlib,json,zipfile
from collections import Counter,defaultdict
from datetime import datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
ART=ROOT/'美术资产';OUT=ART/'主城皮肤_批次_20261119'
baseline=ART/'核心三类_has_dynamic_缓存扫描_20261119.json'
rows=[r.copy() for r in json.loads(baseline.read_text(encoding='utf-8'))['records'] if r['category']=='city']
bykey={r['key']:r for r in rows};sources=[]
for path in [OUT/'P&S/batch_reviewed.json',OUT/'LastZ/batch.json',OUT/'DarkWar/batch.json']:
    d=json.loads(path.read_text(encoding='utf-8'));sources.append({'path':str(path),'sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
    for r in d['records']:
        target=bykey[r['key']];target.update(has_dynamic=r['has_dynamic'],batch_evidence=r,evidence_manifest=str(path))
        if 'dynamic_evidence' in r:target['dynamic_evidence']=r['dynamic_evidence']
        elif 'dynamic_review' in r:target['dynamic_evidence']=r['dynamic_review']
        target['gap']=r.get('gap')
        if r.get('image'):
            target['static_preview']=r['image'];target['static_preview_review']=r['static_preview_review']
        target['dynamic_audit']={'status':'本批原来源已审' if r['has_dynamic']!='未确定' else '仍有明确缺口','manifest':str(path)}
la_path=OUT/'LA/batch.json';la=json.loads(la_path.read_text(encoding='utf-8'))
for r in la['records']:
    r['review_status']='本批首/中帧已目视，完整GIF解码与首中尾变化核过；原输入录像已有逐2秒10样本目视通过'
    bykey[r['key']]['original_client_reference_gif']=r
la['reviewed_at']=datetime.now().astimezone().isoformat()
la_path.write_text(json.dumps(la,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
la_zip=OUT/'LA/LA_主城真机参考GIF_12条11外观.zip'
with zipfile.ZipFile(la_zip,'w',compression=zipfile.ZIP_STORED) as z:
    for r in la['records']:z.write(r['gif'],'原客户端参考GIF/'+Path(r['gif']).name)
    z.write(la_path,'batch.json')
    for p in la['contact_sheets']:z.write(p,'接触表/'+Path(p).name)
with zipfile.ZipFile(la_zip) as z:
    assert z.testzip() is None
    assert sum(n.endswith('.gif') for n in z.namelist())==12
stats=[]
for game in dict.fromkeys(r['game'] for r in rows):
    group=[r for r in rows if r['game']==game];counts=Counter(r['has_dynamic'] for r in group)
    stats.append({'game':game,'total':len(group),'dynamic':counts['是'],'static':counts['否'],'unresolved':counts['未确定']})
assert len(rows)==927
counts=dict(Counter(r['has_dynamic'] for r in rows))
assert counts=={'未确定':782,'是':83,'否':62} or Counter(counts)==Counter({'未确定':782,'是':83,'否':62})
payload={'at':datetime.now().astimezone().isoformat(),'goal':'先完成主城动态判定，静态优先出静图，动态出GIF，每小时至少10款。',
         'scope':'主城Codex②；独立批次覆盖层，不写共享图库/网页/旧矩阵。',
         'source_baseline':str(baseline),'source_baseline_sha256':hashlib.sha256(baseline.read_bytes()).hexdigest(),
         'sources':sources,'total':len(rows),'stats':stats,'counts':counts,
         'delivery':{'new_completed_verdicts':133,'new_static_verdicts':62,'new_positive_dynamic_verdicts':71,
                     'accepted_static_images':61,'rejected_static_images':1,'client_reference_gifs':12,'client_reference_unique_appearances':11,
                     'new_isolated_complete_cycle_gifs':0,'new_device_captures':0,'published':False},
         'records':rows}
(OUT/'主城判定总账.json').write_text(json.dumps(payload,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
md=['# 主城皮肤：本批交付与接管','',
    '用户关心：尽快拿到能看、能审的主城静图和GIF，并分清已证静态/动态/待判。','',
    '## 可直接使用的文件','',
    '- [P&S 合格静图61款 ZIP](P&S/P&S_主城静图_已验61款.zip)：原始透明PNG，不裁切、不重绘，名称/ID/世界Sprite/源图SHA绑定。',
    '- [LA 原客户端真机参考 GIF（12条、11种外观）](LA/LA_主城真机参考GIF_12条11外观.zip)：约20秒、480px宽、8fps、保留整屏UI和地形。是已有原录像转码，本轮未新增拍摄；不当作干净背景完整周期的原资源GIF。',
    '- [逐条总账927配置](主城判定总账.json)；[P&S审看台账](P&S/batch_reviewed.json)、[Last Z原world组件](LastZ/batch.json)、[Dark War原split world组件](DarkWar/batch.json)、[LA来源与GIF](LA/batch.json)。','',
    '## 判定进度','',
    '本轮新判133配置：62静态、71动态；加既有LA12条动态后，全927配置为静态62、动态83、未确定782。未判完，不把未取得原源当作静态。',
    '', '|游戏|配置数|动态|静态|待判|','|---|---:|---:|---:|---:|']
md += [f"|{s['game']}|{s['total']}|{s['dynamic']}|{s['static']}|{s['unresolved']}|" for s in stats]
md += ['', '## 按模块接管（决策与复用）','',
    '- **P&S**：CastleSurfaceConfig → WMCastleTile:ChangeBuildSprite → WorldMapManager:SetMulSprites → 共享WorldMapBaseSprite/Sprites-Default。mulFrame=0且gradeId=0的62款是普通主城单图；29款mulFrame>0是世界序列帧，必须补原序列包。默认1001依城堡等级查CastleBase，不能用空icon推静态。独立castleAtmosphere与夜间灯层分开，不纳入皮肤本体。',
    '- **P&S交付边界**：62原图已导出，原尺寸RGBA铺底逐张审看61过；1059龙腾阁右侧紫碎片G6不过，保留在静图目录及台账，但排除已验ZIP。透明PNG直接看会暴露隐藏RGB，不是缺块；所有判图先RGBA铺底。未对任何原图做编辑。',
    '- **Last Z**：配置model_world → 缓存APK中精确bundle（模型名后必须直接接32位hash，排除snow变体）→ AssetBundle.m_Container精确prefab根 → 子树组件。不能只按GameObject同名取根，同包有同名嵌套节点。11非默认款全有动态。默认10001仍查等级建筑。',
    '- **Dark War**：配置model_world对应实际导出world-split/world-split-2d根，不是原样文件名。32小原包约数MB，用原索引PathID查子树；31款组件正证据。10017总统官邸根无常见动态组件，但还有6 MonoBehaviour和外部材质/Shader未核完，暂不判静态；10001仍查等级建筑。',
    '- **LA**：沿用已审原客户端录像及既有原world动态证据；1018/1019限时与永久共用同外观，12文件只算11外观。本次只转码，不新增取屏、不抢占OnePlus。原四款干净背景完整周期GIF维持原验收口径，新增整屏GIF只供真机参考。','',
    '## 后续顺序与准确边界','',
    '1. 图库唯一写者可按本批key接入P&S61图与has_dynamic字段；1059排除，现役网页数据/模板/缓存未被本窗口覆盖。动态字段需保留source和scope。',
    '2. 补三个游戏默认等级资源、DW10017脚本/材质、LA1001Shader/PropertyBlock；这5项不能按空模型或isAnimated=false快速判静态。',
    '3. P&S29原世界序列包，Last Z11、DW31原world完整动画/材质/附属效果待GIF。当前没有新增完整周期原资源GIF，不能把71条动态判定当71条GIF完成。',
    '4. WOS102、Last War354、Top Force7、SS314，共777条仍未闭合原显示链。先复用各自现有缓存索引，继续按精确配置→实际世界根/序列/Spine→完整依赖判定；不下载全包来替代定向查源。',
    '5. 用户最新分工明确允许“能进的游戏直接真机截图/录动态”，仅此分工覆盖旧停真机安排；借机仍查fresh devices及lease、不抢busy、不清数据、不购买。本轮OnePlus被其他job占用，未碰。','',
    '## 可复跑工具','',
    '- `scripts/audit_pns_city_presentation.py`：重建原始候选和接触表；`finalize_pns_city_stills.py`按本轮明确审看名单封61款包。原始batch与reviewed分开，重跑不会把原始“待审”假充批准。',
    '- `scripts/audit_lastz_city_dynamic.py`、`audit_dw_city_dynamic.py`：原world根正证据扫描，无Unity。',
    '- `scripts/export_la_client_reference_gifs.py`：核输入录像SHA后顺序转码，已存在GIF复核解码，保留来源；`summarize_city_skin_batch.py`汇总覆盖层并封LA包。','',
    '## 验证与产物状态','',
    'P&S62张与源图字节一致，61款ZIP CRC通过，1059未入已验包。LA12条GIF均完整解码、157/159帧、首中尾变化非零，原录像SHA全部匹配；三张首/中帧接触表目视目标与名称一致。原始候选/诊断文件均保留。',
    '本批为执行窗口已验交付，不是用户FINAL；未发布图库、未改代码仓、未占Unity。主城整体未完成，剩余782判定和原资源动态队列按上列入口续做。','']
(OUT/'README.md').write_text('\n'.join(md),encoding='utf-8')
print(json.dumps({'output':str(OUT/'README.md'),'counts':counts,'delivery':payload['delivery'],'la_zip':str(la_zip),'la_zip_bytes':la_zip.stat().st_size,'la_zip_sha256':hashlib.sha256(la_zip.read_bytes()).hexdigest()},ensure_ascii=False))
