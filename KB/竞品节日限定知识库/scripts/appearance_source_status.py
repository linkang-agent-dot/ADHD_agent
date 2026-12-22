"""Source availability notes do not grant approval or change original source flags."""
import copy,json
from functools import lru_cache
from pathlib import Path
from gallery_external_media import CACHE,sha

REGISTRY=CACHE/'appearance_source_status_reviews.json'

@lru_cache(maxsize=1)
def reviews():
    if not REGISTRY.is_file():return {}
    data=json.loads(REGISTRY.read_text(encoding='utf-8-sig'))
    assert data['schema']=='source_status_notes_v1'
    assert sha(data['report']['path'])==data['report']['sha256']
    for r in data['disabled_sources'].values():
        assert sha(r['source'])==r['source_sha256']
        assert r['raw_fields']['IfShow']=='False' and r['raw_fields']['Model']==r['raw_fields']['ModelWorld']==''
    return data

def disabled_source(record):
    return reviews().get('disabled_sources',{}).get(record.get('key') or record.get('id'))

def public_reference(record):
    return (record.get('key') or record.get('id') or '').startswith('WOS-REFERENCE-')

def attach_notes(records):
    from core_appearance_scope import compliant
    source=reviews()
    for r in records:
        key=r.get('key') or r.get('id')
        disabled=disabled_source(r)
        if disabled:
            r['source_status_review']=copy.deepcopy(disabled)
            r['status']='未启用来源·不计制作缺口'
            r['note']=disabled['reason']
        note=source.get('records',{}).get(key)
        # A historical failure report never downgrades an accepted appearance.
        if not note or compliant(r):continue
        assert not r.get('image')
        for pathfield,hashfield in [('original_root','original_root_sha256'),('source_profile','source_profile_sha256'),('producer_record','producer_record_sha256')]:
            assert sha(note[pathfield])==note[hashfield]
        r['source_status_review']=copy.deepcopy(note)
        r['status']=note.get('display_status','施工中·原运行链或材质待通过')
        r['note']=('原根已取得；' if note.get('known_mesh_dynamic') else '原world根已取得；')+note['blocker']+'；'+note['reason']
        dynamic=copy.deepcopy(r.get('dynamic_review') or {})
        dynamic['asset_path']=note['original_root']
        dynamic['source_status_review']=copy.deepcopy(note)
        if note.get('known_mesh_dynamic'):
            assert note['source_id'] in ['29200848','29200849'] and key=='State_of_Survival-skin-'+note['source_id'] and note['approval_granted'] is False
            assert sha(note['authority']['path'])==note['authority']['sha256'] and note['original_auto_scan_unmodified']
            profile=json.loads(Path(note['source_profile']).read_text(encoding='utf-8-sig'))
            original=next(v for v in profile['records'] if v['id']==note['source_id'])
            assert original['has_dynamic'] is True and original['qualified'] is False and original['source_scripts_retained']
            assert Path(original['source_root']).resolve()==Path(note['original_root']).resolve() and original['source_sha256']==note['original_root_sha256']
            binder=original['original_binder_fields'];clips=binder['AnimClipData']
            assert binder['m_Enabled']==1 and binder['IsPlayAutomatic']==0 and clips and all(c['FrameCount']>0 and c['Length']>0 for c in clips)
            r['has_dynamic']='是';dynamic['has_dynamic']='是'
            dynamic['dynamic_evidence']=[{'component':'SkinEvtAnimBinder / MeshAnimControllerForAnimation','path':note['original_root'],'source':{'path':note['source_profile'],'sha256':note['source_profile_sha256']},'clips':copy.deepcopy(clips),'original_IsPlayAutomatic':0}]
            dynamic['negative_evidence']=[]
            r['dynamic_evidence']=copy.deepcopy(dynamic['dynamic_evidence']);r['negative_evidence']=[]
            dynamic['scope']='原Mesh动画组件及片段有正证据；原活跃播放/事件/Shader属性链未恢复，无合格原生展示。网页补来源证据，不改原自动扫描记录。'
        r['dynamic_review']=dynamic
