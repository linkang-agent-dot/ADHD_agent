"""Current user scope. Source kinds remain intact; progress never treats an icon as verified motion."""
import json
from datetime import datetime
from pathlib import Path
CORE_CATEGORIES=[{'id':'city','label':'主城皮肤'},{'id':'march_skin','label':'行军皮肤'},{'id':'march_fx','label':'行军特效'},{'id':'city_fx','label':'主城特效'}]
SOURCE_KINDS={'主城外观':'city','行军外观':'march_skin','行军皮肤':'march_skin','行军特效':'march_fx','行军拖尾':'march_fx','主城特效':'city_fx'}
GAMES=['WOS','Last War','Last Z','Dark War','Last Asylum','P&S','Top Force','State of Survival']
SCOPE_NOTE='A主城皮肤：有动态出原资源GIF，无动态须有证据才验静图；B行军皮肤：行进GIF；C行军特效：随默认单位移动的GIF；D主城特效：挂在城上的独立动态外显，单独统计。实拍参考另计，未转为已批动态成品时不计合格；地图表情保留在其他外显。'
def category(record):return SOURCE_KINDS.get(record.get('kind'),'')
def is_default_reference(record):
    # Preserve the raw source flag; explicit source acquisition/shared-root reviews
    # can exclude a record without silently rewriting the original table value.
    return bool(record.get('is_default') or record.get('default_reference_only') or record.get('default_acquisition'))
def approved_image_alias(record):
    review=record.get('appearance_alias_review') or {}
    image=record.get('image') or record.get('preview_image') or {}
    key=record.get('key') or record.get('id')
    if (review.get('schema')=='explicit_same_image_alias_v1' and review.get('approved') is True and
        review.get('canonical_key') and review.get('canonical_key')!=key and
        review.get('canonical_approved') is True and review.get('source_prefab_equivalence_asserted') is False and
        review.get('canonical_resource_identity') and image.get('frames',0)>1 and
        (image.get('sha256') or image.get('ref'))==review.get('approved_preview_sha256')):
        return review
    return None

def verified_motion(record):
    image=record.get('image') or record.get('preview_image') or {}
    if approved_image_alias(record):return True
    source=record.get('source_level') or ''
    if source in ['原主城粒子还原 GIF','原主城动画与粒子还原 GIF','原主城Timeline还原 GIF']:
        proof=record.get('original_world_proof') or {}
        return proof.get('leader_approved') is True and (proof.get('full_native_emitter_interval') is True or proof.get('accepted_native_display_interval') is True) and image.get('frames',0)>1
    return (source in ['原资源动态还原 GIF','原序列帧还原 GIF','原Spine动作还原 GIF'] or source.startswith('原行军动作还原 GIF')) and image.get('frames',0)>1
def compliant(record):
    kind=category(record)
    if kind=='city_fx':return not (is_default_reference(record) or record.get('name')=='无特效') and verified_motion(record)
    if kind=='march_skin' and is_default_reference(record):return False
    if kind=='march_fx':
        review=record.get('march_motion_review') or {}
        return verified_motion(record) and review.get('reviewed') is True and review.get('moving') is True and bool(review.get('default_unit'))
    if kind=='march_skin' and (record.get('source_level') or '').startswith('原行军动作还原 GIF'):
        review=record.get('march_motion_review') or {}
        return verified_motion(record) and review.get('reviewed') is True and review.get('complete_visible_appearance') is True
    if verified_motion(record):return True
    dynamic=record.get('dynamic_review') or {}
    still=record.get('static_preview_review') or {}
    # Explicit approval of an observed default state does not negate dynamic source evidence.
    # The source adapter binds this review to the frozen exact-ID/media approval.
    day_default=(still.get('schema')=='approved_native_day_default_v1' and
                 still.get('approved') is True and still.get('default_observation_static') is True and
                 still.get('has_dynamic_preserved') is True and still.get('night_world_branch_restored') is False and
                 bool(still.get('approval_manifest_sha256')) and bool(still.get('scope_label')) and
                 (record.get('preview_image') or record.get('image') or {}).get('frames')==1)
    if kind=='city' and dynamic.get('has_dynamic') in [True,'是'] and day_default:return True
    # An explicit default-frame approval admits the PNG only, not its unfinished motion.
    default_frame=(still.get('schema')=='approved_native_default_frame_v1' and
                   still.get('approved') is True and still.get('has_dynamic_preserved') is True and
                   still.get('partial_dynamic_unrestored') is True and still.get('native_frame_index')==0 and
                   still.get('native_time_seconds')==0 and bool(still.get('approval_manifest_sha256')) and
                   still.get('scope_label')=='默认形态·部分动态未还原·原资源低分辨' and
                   (record.get('preview_image') or record.get('image') or {}).get('frames')==1 and
                   ((record.get('preview_image') or record.get('image') or {}).get('sha256') or
                    (record.get('preview_image') or record.get('image') or {}).get('ref'))==still.get('approved_preview_sha256') and
                   (record.get('original_world_proof') or {}).get('leader_approved') is True)
    if kind=='city' and dynamic.get('has_dynamic') in [True,'是'] and default_frame and not record.get('reference_only'):return True
    # Exact approved source stills may remain dynamically unresolved after observation.
    # Do not manufacture has_dynamic=False merely to admit a leader-approved PNG.
    picture=record.get('preview_image') or record.get('image') or {}
    observed_still=(still.get('schema')=='approved_native_observed_static_v1' and
                    still.get('approved') is True and still.get('dynamic_scan_value_preserved') is True and
                    still.get('permanent_static_asserted') is False and bool(still.get('approval_manifest_sha256')) and
                    still.get('scope_label')=='静态外观（原资源未见动态）' and picture.get('frames')==1 and
                    (picture.get('sha256') or picture.get('ref'))==still.get('approved_preview_sha256'))
    if kind=='city' and observed_still and not record.get('reference_only'):return True
    return kind=='city' and dynamic.get('has_dynamic') in [False,'否'] and still.get('approved') is True and bool(record.get('image') or record.get('preview_image')) and not record.get('reference_only')
def identity(record):
    alias=approved_image_alias(record)
    if alias:return alias['canonical_resource_identity']
    keys=record.get('resource_keys') or {}
    static_root=(record.get('original_world_static_binding') or {}).get('configured_root')
    key=record.get('native_resource_key') or static_root or record.get('resource_key') or keys.get('model_world') or keys.get('model') or record.get('id') or record['key']
    return key+'::'+record['native_animation'] if record.get('native_animation') else key

def default_example(record):
    if category(record)!='march_skin' or not is_default_reference(record) or not verified_motion(record):return False
    if (record.get('source_level') or '').startswith('原行军动作还原 GIF'):
        review=record.get('march_motion_review') or {}
        return review.get('reviewed') is True and review.get('complete_visible_appearance') is True
    return True
def progress(records):
    from appearance_source_status import disabled_source,public_reference
    result=[]
    for game in GAMES:
        for c in CORE_CATEGORIES:
            rows=[r for r in records if r['game']==game and category(r)==c['id']]
            defaults=[r for r in rows if (c['id']=='march_skin' and is_default_reference(r)) or (c['id']=='city_fx' and (is_default_reference(r) or r.get('name')=='无特效'))]
            disabled=[r for r in rows if disabled_source(r)]
            eligible=[r for r in rows if r not in defaults and r not in disabled]
            examples=[r for r in rows if default_example(r)]
            done=[r for r in rows if compliant(r)]
            gifs=[r for r in done if verified_motion(r)];stills=[r for r in done if not verified_motion(r)]
            produced=[r for r in eligible if verified_motion(r)]
            result.append({
                'game':game,'category':c['id'],'label':c['label'],
                'source_configurations':len(rows),'pictured_configurations':sum(bool(r.get('image') or r.get('preview_image')) for r in rows),
                'eligible_source_configurations':len(eligible),'default_source_configurations':len(defaults),
                'disabled_source_configurations':len(disabled),
                'raw_table_source_records':sum(not public_reference(r) for r in rows),
                'unbound_public_reference_records':sum(public_reference(r) for r in rows),
                'default_example_configurations':len(examples),'default_example_appearances':len({identity(r) for r in examples}),
                'verified_configurations':len(done),'verified_appearances':len({identity(r) for r in done}),
                'resource_gif_configurations':len(gifs),'resource_gif_appearances':len({identity(r) for r in gifs}),
                'produced_gif_configurations':len(produced),'produced_gif_appearances':len({identity(r) for r in produced}),
                'verified_static_configurations':len(stills),'verified_static_appearances':len({identity(r) for r in stills}),
                'client_reference_configurations':sum(bool(r.get('original_client_preview') or r.get('original_client_presentation')) for r in rows),
                'verified_ids':[r.get('id',r.get('key')) for r in done],
                'status':'已验' if eligible and len(done)==len(eligible) else '展示待补' if rows else '未取到',
                'limits':'D主城特效：仅计已批动态成品；实拍另计，默认/无特效项不作补图目标，公开参考和原表未绑定时不强行去重。零行仅表示未取到。' if c['id']=='city_fx' else '合并口径ABC：MP4和图标不计合格资源展示；主城静图须has_dynamic=否及静图审过，行军特效须默认单位移动证据。零行只表示本次未取到。'})
    return result
if __name__=='__main__':
    root=Path(__file__).resolve().parent.parent
    records=json.loads((root/'美术资产/八款游戏皮肤索引.json').read_text(encoding='utf-8'))['records']
    matrix=progress(records);out=root/'美术资产/核心三类_进度矩阵_20261119.json'
    data={'at':datetime.now().astimezone().isoformat(),'scope':[r['label'] for r in CORE_CATEGORIES],'acceptance':'20261119_01a1ef08_合并口径_请手动贴.md + 外显预览_审查合格标准.md','source_kind_mapping':SOURCE_KINDS,'scope_note':SCOPE_NOTE,'games':GAMES,'matrix':matrix,'completed_games':sum(all(r['status']=='已验' for r in matrix if r['game']==g) for g in GAMES)}
    out.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
    (root/'美术资产/核心四类_进度矩阵_20261120.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'matrix':'8款×4类','completed_games':data['completed_games'],'LA':[r for r in matrix if r['game']=='Last Asylum'],'output':str(out)},ensure_ascii=False))
