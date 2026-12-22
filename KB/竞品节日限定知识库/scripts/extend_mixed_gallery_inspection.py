"""Add exact mixed-batch bindings to the previously inspected inherited UI."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent;ART=ROOT/'美术资产'
folder=ART/'网页验收_混合资源批3_20261119'
p=folder/'inspection.json';d=json.loads(p.read_text(encoding='utf-8'))
targets=[ROOT/'scripts/verify_mixed_resource_batch_20261119.py',
    ART/'八款游戏皮肤索引.json',ART/'核心三类_has_dynamic_缓存扫描_20261119.json',
    ART/'封面审查_需还原条目_20261119.json',
    ART/'行军动作还原/混合附件器_apply_26根_20261119.json']
assert all(x.is_file() for x in targets)
d['targets']=list(dict.fromkeys(d['targets']+list(map(str,targets))))
d['nodes']=[n for n in d['nodes'] if n['path'] not in ['dialog/detail-body/mixed-source-proof','dialog/detail-body/static-source-evidence']]
d['nodes'] += [{'path':'dialog/detail-body/mixed-source-proof',
    'parent_chain':['html','body','dialog#detail','div#detail-body'],
    'layout_owner':'Inherited contained media/details with scoped overflow-wrap; no camera or source-media editing.',
    'layout':{'parent':'#detail-body','media_object_fit':'contain','media_max_width':'100%','source_paragraph_overflow_wrap':'anywhere','runtime_bounds':'mixed_detail/mixed_mobile screenshots and browser bounds checks'},
    'binding_review':'26 physical original run GIFs, 27 table aliases. Typed GPU source vs AnimationClip. Preserve raw is_default and separately mark LastZ15 default acquisition plus DW shared default root. S4three nondefault. Known missing PS/trails/FX stay partial. Original prefab/source proof can exist without a gamelab model product; no URL invented.'},
    {'path':'dialog/detail-body/static-source-evidence',
    'parent_chain':['html','body','dialog#detail','div#detail-body'],
    'layout_owner':'Inherited original image preview and dynamic evidence details.',
    'layout':{'parent':'#detail-body','details_display':'block','evidence_paragraph_overflow_wrap':'anywhere','source_preview_object_fit':'contain','runtime_bounds':'static_city/static_evidence and 390px screenshots'},
    'binding_review':'61 approved original P&S world sprites remain byte-identical static PNGs. Exact original icon/resource keys, source branch mulFrame=0 and gradeId=0 with code/material negative chain. 1059 rejected main cover, original retained in reference detail. Positive and negative evidence separated; unknown never becomes static.'}]
p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'inspection':str(p),'targets':len(d['targets']),'nodes':len(d['nodes'])},ensure_ascii=False))
