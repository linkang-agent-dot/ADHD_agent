"""Read-only field-size audit for the gallery's20MB page-body budget."""
import argparse,json,re
from pathlib import Path
from gallery_test_support import load_gallery_payload
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,required=True);a=ap.parse_args();p=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117\demo\index.html');data=json.loads(re.search(r'id="resource-data">(.*?)</script>',p.read_text(encoding='utf-8'),re.S).group(1))
    fields=['original_world_proof','additional_preview_media','dynamic_review','dynamic_evidence','cover_replacement_proof']
    sizes={k:sum(len(json.dumps(r.get(k),ensure_ascii=False).encode('utf-8')) for r in data['records']) for k in fields}
    full=load_gallery_payload(p)
    source_sizes={k:sum(len(json.dumps(r.get(k),ensure_ascii=False).encode('utf-8')) for r in full['records']) for k in fields}
    result={'page_bytes':p.stat().st_size,'limit_bytes':20_000_000,'remaining_body_budget_bytes':20_000_000-p.stat().st_size,'approx_inline_record_field_bytes':sizes,'approx_full_detail_field_bytes':source_sizes,'metadata_mode':data.get('metadata_delivery',{}).get('mode'),'records':len(full['records']),'scope':'JSON field sizes include serialization whitespace, so approximate; no page/data mutation.'};a.output.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(result,ensure_ascii=False))
if __name__=='__main__':main()
