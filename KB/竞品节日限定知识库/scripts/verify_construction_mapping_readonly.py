"""Reconcile a late construction-status dispatch without rebuilding the gallery."""
import argparse,copy,json,re
from pathlib import Path
from gallery_external_media import sha
from verified_gallery_filter import T,read,write
from construction_status_reviews import attach_payload,load_sources
from verify_approved_manifest_readonly import fetch,SITE

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--mapping',type=Path,required=True);ap.add_argument('--accepted-receipt',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
    source=read(a.mapping);digest=sha(a.mapping);receipt=read(a.accepted_receipt)
    assert receipt['result']=='PASS' and receipt['gui']['finish']['passed'] and receipt['gui']['complete']['passed'] and sha(T)==receipt['page_sha256']
    assert any(ref['sha256']==digest for ref,_ in load_sources())
    data=json.loads(re.search(r'id="resource-data">(.*?)</script>',fetch(SITE).decode('utf-8'),re.S).group(1))
    local=json.loads(re.search(r'id="resource-data">(.*?)</script>',T.read_text(encoding='utf-8'),re.S).group(1));assert data==local
    reconstructed=copy.deepcopy(data);attach_payload(reconstructed);assert reconstructed['construction_records']==data['construction_records']
    rows={r['key']:r for r in data['construction_records']};stubs={r['id']:r for r in data['records']};approved={key for group in data['core_progress'] for key in group['verified_ids']};checked=[]
    for raw in source['records']:
        key=raw.get('key') or 'State_of_Survival-skin-'+raw['id'];row=rows[key]
        assert row['display_status']==raw['label'] and row['reason']==raw['reason'] and row['raw_source_record']==raw
        assert row['show_construction'] and key not in approved and not stubs[key]['image']
        assert row['status_source']['sha256']==digest
        checked.append({'key':key,'label':row['display_status'],'reason':row['reason'],'qualified':False,'media':False})
    write(a.output,{'result':'PASS','scope':'Read-only HTTP/source reconciliation; existing GUI receipt retained','mapping':str(a.mapping),'mapping_sha256':digest,'current_accepted_receipt':str(a.accepted_receipt),'current_accepted_receipt_sha256':sha(a.accepted_receipt),'page_sha256':sha(T),'construction_records':checked,'construction_total':len(rows),'new_qualified':0,'new_media':0,'new_publications':0,'new_AWM_jobs':0})
    print(json.dumps({'result':'PASS','checked':len(checked),'output':str(a.output),'new_publications':0},ensure_ascii=False))

if __name__=='__main__':main()
