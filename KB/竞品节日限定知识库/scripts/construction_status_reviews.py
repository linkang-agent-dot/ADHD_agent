"""Explicit suspended-source status; never grants or removes an asset approval."""
import copy,json
from pathlib import Path
from gallery_external_media import CACHE,sha
REGISTRY=CACHE/'appearance_construction_status.json'

def load_sources():
    registry=json.loads(REGISTRY.read_text(encoding='utf-8'))
    refs=registry.get('mappings') or [registry['mapping']]
    return [(ref,json.loads(Path(ref['path']).read_text(encoding='utf-8-sig'))) for ref in refs if _checked(ref)]

def _checked(ref):
    assert sha(ref['path'])==ref['sha256'];return True

def excluded_ids():
    approved=[];pending=[]
    for ref,source in load_sources():
        approved+=source.get('approved_ids',[]);pending+=source.get('excluded_self_reviewed_pending_ids',[])
    return list(dict.fromkeys(approved)),list(dict.fromkeys(pending))

def attach_payload(payload):
    if not REGISTRY.is_file():return
    rows={r['id']:r for r in payload['records']};approved={k for r in payload['core_progress'] for k in r['verified_ids']};items=[]
    approved_excluded,pending_excluded=excluded_ids();excluded={'State_of_Survival-skin-'+i for i in approved_excluded+pending_excluded}
    for ref,source in load_sources():
        format=ref.get('format','technical15_v1')
        if format=='technical15_v1':assert source['workline_closed'] and source['construction_count']==len(source['records'])
        elif format=='label_evidence_list_v1':assert source['old_technical15_reopened'] is False and set(source['ids'])=={v['id'] for v in source['records']}
        elif format=='mesh_lifecycle_v1':
            assert ref['sha256']=='3502cbedb8ee1ff72015c58543a1e2e345beb5078410fd8d75a8645542372504'
            assert {r['id'] for r in source['records']}=={'29200848','29200849'} and source['qualified_count']==source['new_AWM_jobs']==0
            assert ref['display_status']=='施工中·原Mesh动画链未恢复' and sha(ref['status_authority']['path'])==ref['status_authority']['sha256']
        else:
            assert format=='closed_workline_reason_v1' and source['workline_closed'] and source['construction_display_authorized'] and source['qualified_count']==source['independent_new_appearance_count']==source['new_AWM_jobs']==source['new_media']==0 and source['new_A_B_C']==[0,0,0]
            assert set(source['ids'])=={v['id'] for v in source['records']} and sha(source['authority'])==source['authority_sha256']
        for raw in source['records']:
            key=raw.get('key') or 'State_of_Survival-skin-'+raw['id'];base=rows[key];assert key not in approved|excluded and base['game']=='State of Survival' and base['core_category']=='city'
            if format=='technical15_v1':
                assert raw['qualified'] is False and raw['ready_for_gallery'] is False and raw['retry_allowed'] is False and raw['show_construction'] is True
                assert sha(raw['evidence_path'])==raw['evidence_sha256'];item=copy.deepcopy(raw)
            elif format=='label_evidence_list_v1':
                assert raw['label'].startswith('施工中·') and raw['new_native_jobs']==0 and raw['evidence']
                for ev in raw['evidence']:assert sha(ev['path'])==ev['sha256']
                if raw['id']=='29200964':assert raw['prior_known_failure_count']==2 and raw['retry_allowed'] is False
                item={**copy.deepcopy(raw),'key':key,'display_status':raw['label'],'show_construction':True,'raw_source_record':copy.deepcopy(raw)}
            elif format=='mesh_lifecycle_v1':
                assert raw['status']=='施工中' and raw['qualified'] is False and raw['ready_for_gallery'] is False and raw['has_dynamic'] is True
                assert raw['source_missing'] is False and raw['default_still_qualified'] is False
                assert sha(raw['source_root'])==raw['source_sha256'] and sha(raw['source_proof'])==raw['source_proof_sha256']
                item={**copy.deepcopy(raw),'key':key,'display_status':ref['display_status'],'show_construction':True,'retry_allowed':False,'show_media':False,'count_in_qualified':False,'raw_source_record':copy.deepcopy(raw)}
            else:
                assert raw['qualified'] is False and raw['ready_for_gallery'] is False and raw['show_media'] is False and raw['count_in_qualified'] is False and raw['count_as_new_independent_appearance'] is False and raw['automatic_retry_allowed'] is False and raw['workline_closed'] and raw['construction_display_authorized'] and raw['keep_existing_has_dynamic_source_value']
                assert raw['display_status']=='施工中' and raw['evidence']
                for ev in raw['evidence']:assert sha(ev['path'])==ev['sha256']
                reason=ref.get('display_reason_overrides',{}).get(raw['id'],raw['display_reason']);assert raw['display_reason'].startswith(reason)
                item={**copy.deepcopy(raw),'key':key,'display_status':'施工中','reason':reason,'show_construction':True,'raw_source_record':copy.deepcopy(raw)}
            items.append({**item,'name':base['name'],'game':base['game'],'category':base['core_category'],'status_source':ref})
    assert len({v['key'] for v in items})==len(items) and not excluded&{v['key'] for v in items}
    payload['construction_records']=items
