"""Reuse the inspected gallery layout for the explicitly approved media delta."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent;ART=ROOT/'美术资产'
CACHE=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117')
folder=ART/'网页验收_已批增量4_20261119'
prior=json.loads((ART/'网页验收_混合资源批3_20261119/inspection.json').read_text(encoding='utf-8'))
targets=[ROOT/'scripts/appearance_gallery.html.template',ROOT/'scripts/build_resource_hub.py',ROOT/'scripts/build_eight_skin_catalog.py',ROOT/'scripts/core_appearance_scope.py',CACHE/'八款游戏_皮肤资源.html',CACHE/'demo/index.html',CACHE/'native_appearance_overlays.json',ART/'八款游戏皮肤索引.json',ART/'核心三类_has_dynamic_缓存扫描_20261119.json',ART/'封面审查_需还原条目_20261119.json',ART/'交付暂存/A主城_20261119/manifest_LA封面6秒版.json',ART/'交付暂存/A主城_20261119/LastWar雪地主城_原静图/manifest.json',ART/'交付暂存/LastZ_20261119/网页接库映射_1843.json']
assert all(p.is_file() for p in targets)
prior['targets']=list(map(str,targets))
prior['references']=list(dict.fromkeys(prior.get('references',[])+[str(ART/'交付暂存/A主城_20261119/LA封面6秒_交付说明.md'),str(ART/'交付暂存/LastZ_20261119/README.md')]))
prior['nodes'].append({'path':'dialog/detail-body/additional-preview-media','parent_chain':['html','body','dialog#detail','div#detail-body'],'layout_owner':'Existing responsive contained images and native details; new GIFs decode only when their details are opened.','layout':{'parent':'#detail-body','image_width':'100%','object_fit':'contain','max_height':'64vh','details':'collapsed by default','mobile_width':390},'binding_review':'LA12 approved six-second original-speed excerpts; four existing resource GIF covers protected. Eight approved excerpts can be shown as labeled reference cards but never count as full-cycle resource completion. LastZ11 compact trail GIFs are detail-only approximation references with original covers unchanged. LW snow2 require exact world root and negative dynamic proof. Source evidence, excerpts and original client MP4 remain separate.'})
inspection=folder/'inspection.json';inspection.write_text(json.dumps(prior,ensure_ascii=False,indent=2),encoding='utf-8')
manifest=folder/'gui-evidence.json';ledger=json.loads(manifest.read_text(encoding='utf-8'));ledger['inspection']=str(inspection)
ledger['views']=['delta_cover','delta_detail','delta_mobile','abc_desktop','abc_mobile','mobile','login']
ledger['build']={'status':'not_applicable','reason':'Static self-contained gallery; browser suites exercise the built production HTML.'}
manifest.write_text(json.dumps(ledger,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'inspection':str(inspection),'targets':len(targets),'views':ledger['views']},ensure_ascii=False))
