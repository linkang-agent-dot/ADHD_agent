"""Freeze 348 original DLC audits and two source-static texture deliverables."""
import json,hashlib,shutil
from pathlib import Path
from collections import Counter
from datetime import datetime
ROOT=Path(__file__).resolve().parent.parent;ART=ROOT/'美术资产';BASE=ART/'主城皮肤_批次_20261119';STAGE=ART/'交付暂存/A主城_20261119'
source=BASE/'LastWar/DLC原根判定/batch_0_348.json';batch=json.loads(source.read_text(encoding='utf-8'));assert batch['audited']==348
materials=BASE/'LastWar/四款静态候选_原材质.json';mp=json.loads(materials.read_text(encoding='utf-8'));material_byid={r['id']:r for r in mp['records']}
media=STAGE/'LastWar雪地主城_原静图';media_manifest=json.loads((media/'manifest.json').read_text(encoding='utf-8'))
for r in media_manifest['records']:
    p=Path(r['image']);assert p.is_file() and hashlib.sha256(p.read_bytes()).hexdigest()==r['image_sha256']
    r.update(qualified=True,executor_visual_pass=True,leader_approved=False,review_status='执行窗口深浅底目视通过；待leader验收',
        review_evidence='LastWar雪地_2款_深浅底.png：主体完整、原等距玩家视角、背景纯净、原影子完整；无隐藏RGB误判',gap='待leader接触表复审；没有原客户端运行或原Shader光照等价声明。')
    (media/(r['id']+'.json')).write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8')
(media/'manifest.json').write_text(json.dumps(media_manifest,ensure_ascii=False,indent=2),encoding='utf-8')
snapshot=json.loads((STAGE/'主城判定总账_第3轮.json').read_text(encoding='utf-8'));bykey={r['key']:r for r in snapshot['records']};per=STAGE/'判定JSON_第4轮LW补充';per.mkdir(exist_ok=True)
for proof in batch['records']:
    r=bykey[proof['key']];assert r['has_dynamic']=='未确定'
    final=dict(proof)
    if proof['id'] in ['17001','17002']:
        mat=material_byid[proof['id']];assert all(x['programs'] and not x['time_lines'] for x in mat['materials'])
        final.update(has_dynamic='否',static_material_shader_proof=mat,media_delivery=str(media/(proof['id']+'.json')),gap='静图执行窗口已验、待leader审。')
    elif proof['id'] in ['17003','17004']:
        final.update(static_material_shader_proof=material_byid[proof['id']],gap='原根无动态组件，但原World_edge_switchColor_fog有_Time驱动的雨/雾采样；是否显示取决全局天气/材质状态，未闭合，不猜动静。')
    r.update(has_dynamic=final['has_dynamic'],gap=final['gap'],dynamic_evidence=final['dynamic_evidence'],source_audit_round4=final,
        dynamic_audit={'status':'原DLC精确world根组件＋四款原材质Shader复核','prefab_scanned':True,'manifest':str(source)})
    (per/(proof['key']+'.json')).write_text(json.dumps(final,ensure_ascii=False,indent=2),encoding='utf-8')
counts=Counter(r['has_dynamic'] for r in snapshot['records']);assert counts=={'是':434,'否':64,'未确定':429},counts
for s in snapshot['stats']:
    cs=Counter(r['has_dynamic'] for r in snapshot['records'] if r['game']==s['game']);s.update(dynamic=cs['是'],static=cs['否'],unresolved=cs['未确定'])
snapshot.update(round=4,at=datetime.now().astimezone().isoformat(),counts=dict(counts),status='动态434、静态64、未定429；LastWar348根已扫描，新增344动态/2静态/2保留未定',
    round4_sources=[{'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in [source,materials]],
    source_lookup_scope='927条目分账；LW新增348个精确原根到手扫描，不代表927全已确定，也不代表动态GIF已产。')
snapshot['delivery'].update(new_completed_verdicts=486,new_positive_dynamic_verdicts=422,round4_new_static_media=2,round4_new_gif_media=0)
target=STAGE/'主城判定总账_第4轮.json';target.write_text(json.dumps(snapshot,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');(BASE/target.name).write_bytes(target.read_bytes())
evidence={'at':snapshot['at'],'records':927,'counts':dict(counts),'round4_per_item_json':len(list(per.glob('*.json'))),'new_dynamic_verdicts':344,'new_static_verdicts':2,
    'source_prefabs_audited':348,'distinct_source_roots':341,'new_static_images':2,'new_gifs':0,'leader_review_pending':2,
    'output':str(target),'output_sha256':hashlib.sha256(target.read_bytes()).hexdigest(),'shared_gallery_modified':False}
(STAGE/'validation_第4轮.json').write_text(json.dumps(evidence,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(evidence,ensure_ascii=False));print(json.dumps(snapshot['stats'],ensure_ascii=False))
