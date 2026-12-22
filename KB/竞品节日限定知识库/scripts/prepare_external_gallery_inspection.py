"""Record observed gallery bindings before the authorized media-only migration."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
ART=ROOT/'美术资产'
CACHE=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117')
folder=ART/'网页验收_媒体外置_20261119'
prior=json.loads((ART/'网页验收_已批增量4_20261119/inspection.json').read_text(encoding='utf-8'))
prior['targets']=[str(ROOT/'scripts'/n) for n in ['build_resource_hub.py','appearance_gallery.html.template','gallery_external_media.py','prepare_skin_demo.py']]+[str(CACHE/'八款游戏_皮肤资源.html'),str(CACHE/'demo/index.html'),str(CACHE/'demo/media-manifest.json')]
prior['nodes'].extend([
 {'path':'#gallery/.card/.media/img','parent_chain':['html','body','main','#gallery','.card','.media'],'layout_owner':'Existing responsive grid and contained media; no geometry change.','layout':{'img_current':'src eagerly assigned to base64; loading forced eager after render','grid':'existing CSS grid; 40 cards/page','planned':'IntersectionObserver assigns src on viewport intersection, no offscreen src'},'binding_review':'Current image.ref is original byte SHA; image_pool has embedded_id tags. Replace byte tags with key/SHA relative files; preserve all IDs, labels, grouping and provenance.'},
 {'path':'dialog#detail/#detail-body','parent_chain':['html','body','dialog#detail','#detail-body'],'layout_owner':'Existing max64vh contained media and collapsed additional details.','layout':{'image':'resolved on opening record','additional':'loaded only after details toggle','video_current':'base64 MP4, preload metadata despite hidden','planned':'relative MP4 assigned only after show-client click'},'binding_review':'Resource covers stay primary for protected LA four keys; LA12 excerpt labels and LZ11 detail-only approximation unchanged. Original MP4/download links refer to exact bytes. Auth gate retained; original media bytes never transcoded.'}
])
inspection=folder/'inspection.json';inspection.write_text(json.dumps(prior,ensure_ascii=False,indent=2),encoding='utf-8')
manifest=folder/'gui-evidence.json';ledger=json.loads(manifest.read_text(encoding='utf-8'));ledger['inspection']=str(inspection)
manifest.write_text(json.dumps(ledger,ensure_ascii=False,indent=2),encoding='utf-8')
print(str(inspection))
