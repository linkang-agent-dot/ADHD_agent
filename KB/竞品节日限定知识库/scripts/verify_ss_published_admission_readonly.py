"""Reconcile a late SS dispatch against a prior accepted source admission and live media."""
import argparse,hashlib,json,re
from pathlib import Path
from urllib.parse import urljoin
from gallery_external_media import sha
from verified_gallery_filter import A,T,read,write
from verify_approved_manifest_readonly import fetch,SITE

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--evidence-dir',type=Path,required=True);ap.add_argument('--current-receipt',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args();e=a.evidence_dir;cfg=read(e/'batch.json');scope=read(e/'approved_scope.json');packet=read(e/'attachment.json');old_path=A/(cfg['title']+'_线上交付_20261120.json');old=read(old_path);current=read(a.current_receipt)
    for r in [old,current]:assert r['result']=='PASS' and r['gui']['finish']['passed'] and r['gui']['complete']['passed']
    assert old['approved_scope_sha256']==sha(e/'approved_scope.json') and set(old['keys'])==set(packet['keys'])==set(scope['approved_keys'])
    master=Path(scope['source_manifest_snapshot']);assert sha(master)==scope['source_manifest_snapshot_SHA'];sources={r['key']:r for r in read(master)['records']}
    assert sha(T)==current['page_sha256'];raw=fetch(SITE);data=json.loads(re.search(r'id="resource-data">(.*?)</script>',raw.decode('utf-8'),re.S).group(1));local=json.loads(re.search(r'id="resource-data">(.*?)</script>',T.read_text(encoding='utf-8'),re.S).group(1));assert data==local
    rows={r['id']:r for r in data['records']};approved={key for group in data['core_progress'] for key in group['verified_ids']};checked=[]
    for action in packet['actions']:
        key=action['key'];stub=rows[key];source=sources[key];assert key in approved and stub['image']['ref']==action['cover']['sha256']==source['cover']['sha256']
        detail_url=urljoin(SITE,data['media_delivery']['routes'].get(stub['detail_data_sha256'],stub['detail_data_url']));raw=fetch(detail_url);assert hashlib.sha256(raw).hexdigest()==stub['detail_data_sha256'];full=json.loads(raw);record=full['record'];proof=record['original_world_proof'];media={m.get('sha256') or m.get('ref') for m in record['additional_preview_media']}
        assert record['resource_key']==proof['configured_root']==action['root'] and proof['source_key']==key and proof['leader_approved']
        assert source['detail']['sha256']==action['detail']['sha256'] and action['detail']['sha256'] in media
        assert source['mp4']['sha256']==action['video']['sha256'] and action['video']['sha256'] in media
        assert proof['original_frames']['sha256']==source['original_frames']['sha256']
        assert record['image'].get('quality_warning','')==action.get('quality_warning','') and record['image'].get('display_note','')==action.get('display_note','')
        cover_url=urljoin(SITE,data['media_delivery']['routes'].get(stub['image']['ref'],full['image_pool'][stub['image']['ref']]['url']));assert hashlib.sha256(fetch(cover_url)).hexdigest()==action['cover']['sha256']
        checked.append({'key':key,'cover_sha256':action['cover']['sha256'],'detail_sha256':action['detail']['sha256'],'video_sha256':action['video']['sha256'],'original_frames_binding_sha256':source['original_frames']['sha256'],'original_frames_bytes_reverified':False,'display_note':record['image'].get('display_note',''),'quality_warning':record['image'].get('quality_warning','')})
    write(a.output,{'result':'PASS','operation':'already_published_readonly_reconciliation','prior_accepted_receipt':str(old_path),'prior_accepted_receipt_sha256':sha(old_path),'current_accepted_receipt':str(a.current_receipt),'current_accepted_receipt_sha256':sha(a.current_receipt),'page_sha256':sha(T),'checked':checked,'new_admissions':0,'new_publications':0,'new_GUI_acceptance_claim':False,'new_AWM_jobs':0})
    print(json.dumps({'result':'PASS','checked':len(checked),'output':str(a.output),'new_publications':0},ensure_ascii=False))

if __name__=='__main__':main()
