"""Promote only unresolved rows backed by attached exact original run sources."""
import hashlib,json
from datetime import datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
ART=ROOT/'美术资产'
index_path=ART/'八款游戏皮肤索引.json'
audit_path=ART/'核心三类_has_dynamic_缓存扫描_20261119.json'
raw=audit_path.read_bytes();audit=json.loads(raw)
index=json.loads(index_path.read_text(encoding='utf-8'))
rows={r['key']:r for r in audit['records']};promoted=[]
for record in index['records']:
    proof=record.get('original_world_proof')
    if not proof or record['key'] not in rows:continue
    row=rows[record['key']]
    if row['has_dynamic']!='未确定':continue
    assert proof['schema']=='original_world_motion_proof_v1'
    assert proof['source_key']==record['key'] and proof['original_resource_keys']==record['resource_keys']
    assert row['version']==record['version'] and row['resource_keys']==record['resource_keys']
    kind=proof['motion_source_type'];assert kind in ['AnimationClip','GPUSkinningAnimation']
    assert proof['state_name']=='run'
    if kind=='GPUSkinningAnimation':assert proof['source_animation_clip_id'] is None
    source=proof['source_motion_bundle']
    assert hashlib.sha256(Path(source['path']).read_bytes()).hexdigest()==source['sha256']
    row['dynamic_evidence']=[{'component':kind+' / 原run','path':proof['source_model']+'/run',
        'root_path_id':proof['root_id'],'source_asset_id':proof['source_asset_id'],
        'source_animation_clip_id':proof['source_animation_clip_id'],'source':source,
        'scope':'原world精确绑定的原run数据；不表示附属特效已还原。'}]
    row['dynamic_audit']={**row.get('dynamic_audit',{}),'status':'exact_original_run_source',
        'source':source,'scope':'精确原Prefab与原run数据，GPU内嵌状态不冒充AnimationClip。',
        'attachment_source_manifest':proof['source_manifest']}
    row['has_dynamic']='是';row['gap']=None;promoted.append(row['key'])
for stat in audit['stats']:
    subset=[r for r in rows.values() if r['game']==stat['game'] and r['category']==stat['category']]
    stat.update(has_dynamic_yes=sum(r['has_dynamic']=='是' for r in subset),
                has_dynamic_no=sum(r['has_dynamic']=='否' for r in subset),
                unresolved=sum(r['has_dynamic']=='未确定' for r in subset))
audit.setdefault('original_source_index_sha256',audit.get('source_index_sha256'))
audit.update(updated_at=datetime.now().astimezone().isoformat(),
    source_index_sha256=hashlib.sha256(index_path.read_bytes()).hexdigest(),
    limits='全核心行已建索引；正证据、原代码静态负证据与未确定分列。原run已出不代表附属特效齐全。未知不推断静态。',
    attached_original_run_promotions=promoted,website_fields_pending=True)
assert audit_path.read_bytes()==raw,'Concurrent audit writer'
audit_path.write_text(json.dumps(audit,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'promoted':promoted,'yes':sum(r['has_dynamic']=='是' for r in rows.values()),
    'no':sum(r['has_dynamic']=='否' for r in rows.values()),'unknown':sum(r['has_dynamic']=='未确定' for r in rows.values())},ensure_ascii=False))
