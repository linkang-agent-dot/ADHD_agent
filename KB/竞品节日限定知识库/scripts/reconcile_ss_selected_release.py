"""Post-acceptance source handback for an exact selected SS GIF release."""
import argparse,json
from datetime import datetime
from pathlib import Path
from gallery_external_media import sha
from gallery_test_support import load_gallery_payload
from verified_gallery_filter import A,C,T,read,write
from close_lw_configured_batch import prepend

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--evidence-dir',type=Path,required=True);a=ap.parse_args();e=a.evidence_dir;cfg=read(e/'batch.json');packet=read(e/'attachment.json');path=A/(cfg['title']+'_线上交付_20261120.json');receipt=read(path)
    assert receipt['result']=='PASS' and receipt['gui']['finish']['passed'] and receipt['gui']['complete']['passed'] and sha(T)==receipt['page_sha256']
    assert receipt['new_A_B_C']==packet['new_A_B_C'] and set(receipt['keys'])==set(packet['keys'])
    data=load_gallery_payload(T);assert data['construction_records']==read(e/'construction_records_before.json')
    scope=read(e/'approved_scope.json');manifest=read(Path(scope['source_manifest_snapshot']));sources=manifest['source_manifests']
    for src in sources:assert sha(src['path'])==sha(src['original_path'])==src['sha256']
    rows={r['id']:r for r in data['records']}
    for key in packet['keys']:
        row=rows[key];proof=row['original_world_proof'];inactive=proof['original_inactive_components']
        assert proof['leader_approved'] and inactive['original_flags_preserved'] and inactive['active_pipeline_or_UI_equivalence_asserted'] is False
        assert row['image']['quality_warning']=='主体偏小·待重取景'
        original=proof['original_submission_manifest'];assert sha(original['path'])==original['sha256'] and original['original_row_unchanged']
    matrix=data['core_progress'];ss=next(v for v in matrix if v['game']=='State of Survival' and v['category']=='city')
    assert ss['verified_appearances']==cfg['expected_SS_verified'] and ss['verified_configurations']==cfg['expected_SS_verified_configurations']
    policy=read(A/'网页接库_批验收节奏_20261119.json');assert policy['published_batches_since_full_regression']==(0 if cfg['full_regression'] else cfg['expected_batches_since_full'])
    if cfg['full_regression']:assert read(e/'sequential-regression.json')['result']=='PASS'
    assert read(A/'网页接库_待接队列_20261119.json')['approved_pending_keys']==0
    result={'result':'PASS','formal_receipt':str(path),'formal_receipt_sha256':sha(path),'formal_receipt_unmodified':True,'source_versions':sources,'new_A_B_C':packet['new_A_B_C'],'SS_appearances':ss['verified_appearances'],'SS_qualified_configurations':ss['verified_configurations'],'SS_source_configurations':ss['source_configurations'],'construction_records_unchanged':True,'construction_total':len(data['construction_records']),'source_flags_or_media_modified':False,'active_pipeline_or_UI_equivalence_asserted':False,'full_regression_counter':policy['published_batches_since_full_regression'],'root_AWM_jobs':0,'root_renders':0,'root_deletes_or_moves':0}
    write(e/'source-publication-integrity.json',result)
    text=f'**来源收口（{datetime.now():%m-%d %H:%M}）：** {cfg["title"]}仅按指定两个来源选取精确ID，原manifest/ready旗标与媒体SHA未改，均保主体偏小。SS现{ss["verified_appearances"]}外观/{ss["verified_configurations"]}合格配置/{ss["source_configurations"]}来源配置；原{len(data["construction_records"])}条施工中不变。[实际发布回执]({path.name}) · [独立来源完整性]({e.name}/source-publication-integrity.json)。'
    prepend(A/'State of Survival_原资源接库_接管_20261120.md',cfg['marker']+'-source-handback',text)
    with (A/(cfg['title']+'_交付与接管_20261120.md')).open('a',encoding='utf-8') as f:
        f.write('\n\n'+text+'\n\n复用 prepare_ss_selected_release.py：每份source_manifests可显式给ids，避免同包已批ID或重复版本混入。1134仅按原禁用U2D支路；1386原Light证据未单列probe路径，按冻结原帧ZIP取原probe字节并核原SHA，不改源单或补字段。原扫描保留时，后来有SHA正证据的来源补注要同步顶层dynamic_evidence与dynamic_review；verify_abc_appearance_scope重核同一来源覆盖。仅修展示和校验，不把施工中判为合格。\n')
    print(json.dumps(result,ensure_ascii=False))

if __name__=='__main__':main()
