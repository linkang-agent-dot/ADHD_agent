"""Read-only reconciliation of an approved appearance manifest with the live gallery.

Does not apply, build, publish, or change acceptance counts. Existing GUI receipts
remain separate from this HTTP/hash reconciliation.
"""
import argparse,hashlib,json,re,urllib.request
from pathlib import Path
from urllib.parse import urljoin
from gallery_external_media import sha
from verified_gallery_filter import T,read,write

SITE='https://demo.tap4fun.com/gamelab-skin-library_c201/'

def fetch(url):
    with urllib.request.urlopen(url,timeout=45) as response:
        assert response.status==200
        return response.read()

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--manifest',type=Path,required=True);ap.add_argument('--expected-sha',required=True);ap.add_argument('--accepted-receipt',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
    assert sha(a.manifest)==a.expected_sha
    manifest=read(a.manifest);receipt=read(a.accepted_receipt)
    assert manifest['ready_for_gallery'] and receipt['result']=='PASS' and receipt['gui']['finish']['passed'] and receipt['gui']['complete']['passed']
    assert sha(T)==receipt['page_sha256']
    origin=manifest.get('leader_approval',{})
    submitted=Path(manifest.get('source_frozen_manifest') or manifest.get('source_review_manifest') or origin['source_review_manifest']);assert sha(submitted)==(manifest.get('source_frozen_manifest_sha256') or manifest.get('source_review_manifest_sha256') or origin['source_review_manifest_sha256'])
    raw=fetch(SITE);data=json.loads(re.search(r'id="resource-data">(.*?)</script>',raw.decode('utf-8'),re.S).group(1))
    local=json.loads(re.search(r'id="resource-data">(.*?)</script>',T.read_text(encoding='utf-8'),re.S).group(1));assert data==local
    rows={r['id']:r for r in data['records']};approved={key for group in data['core_progress'] for key in group['verified_ids']};checked=[]
    for item in manifest['records']:
        key=item.get('key') or 'State_of_Survival-skin-'+item['id'];stub=rows[key];assert key in approved and stub['image']['ref']==item['cover']['sha256']
        detail_url=urljoin(SITE,data['media_delivery']['routes'].get(stub['detail_data_sha256'],stub['detail_data_url']));detail=fetch(detail_url)
        assert hashlib.sha256(detail).hexdigest()==stub['detail_data_sha256']
        full=json.loads(detail);record=full['record'];encoded=json.dumps(record,ensure_ascii=False)
        fields=['cover','original_native_full_png','mp4','original_frames'] if item.get('default_observation_static') else ['cover','detail','mp4','original_frames']
        for field in fields:assert item[field]['sha256'] in encoded
        if item.get('default_observation_static'):
            assert record['static_preview_review']['approved'] and record['static_preview_review']['schema']=='approved_native_day_default_v1'
            assert stub['has_dynamic']==record['has_dynamic']=='是' and record['image']['frames']==1
            assert '日间默认形态·夜间灯效未还原' in record['image']['display_note']
        if item.get('same_ID_media_replacement_only'):
            assert key==item['key'] and record['name']==item['name']
            replacement=record['original_world_proof']['lighting_media_replacement']
            assert replacement['same_ID_and_configuration'] and replacement['old_media_deleted'] is False
            assert replacement['old_reference_kind']==item['old_reference_kind'] and replacement['old_new_component_clock_equivalence_asserted'] is False
            assert item['old_cover']['sha256'] in encoded and item['old_reference_MP4']['sha256'] in encoded
        if item.get('preserve_existing_labels_and_configuration'):
            assert key==item['key'] and record['name']==item['name']
            history={v.get('sha256') or v.get('ref') for v in record['additional_preview_media']}
            assert item['old_cover']['sha256'] in history
        image=full['image_pool'][record['image']['ref']];cover_url=urljoin(SITE,data['media_delivery']['routes'].get(item['cover']['sha256'],image['url']))
        assert hashlib.sha256(fetch(cover_url)).hexdigest()==item['cover']['sha256']
        if item['id']=='29201110':assert '主体偏小' in encoded
        checked.append({'key':key,'cover_sha256':item['cover']['sha256'],'four_media_bindings_match':True,'qualified':True})
    suspended={r['key']:r for r in data['construction_records']}
    for sid in ['29200848','29200849']:
        key='State_of_Survival-skin-'+sid;assert key not in approved and not rows[key]['image'] and rows[key]['has_dynamic']=='是'
        assert '原根已取得' in suspended[key]['reason'] and 'Mesh动画链未恢复' in suspended[key]['display_status']
    write(a.output,{'result':'PASS','scope':'HTTP and frozen approval reconciliation; no new GUI acceptance claim','manifest_sha256':sha(a.manifest),'original_submission_sha256':sha(submitted),'current_accepted_receipt':str(a.accepted_receipt),'current_accepted_receipt_sha256':sha(a.accepted_receipt),'page_sha256':sha(T),'approved':checked,'construction_ids':['29200848','29200849'],'new_qualified':0,'new_media':0,'new_publications':0,'new_AWM_jobs':0})
    print(json.dumps({'result':'PASS','output':str(a.output),'approved':len(checked),'new_publications':0},ensure_ascii=False))

if __name__=='__main__':main()
