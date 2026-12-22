import argparse,json
from pathlib import Path
A=Path(__file__).resolve().parent.parent/'美术资产';ap=argparse.ArgumentParser();ap.add_argument('--evidence-dir',type=Path,required=True);args=ap.parse_args();E=args.evidence_dir
d=json.loads((A/'网页验收_LW后半明确8_20261120/inspection.json').read_text(encoding='utf-8'))
d['references'] += [str(A/'LW后半48_批准范围冻结_20261120/approved_scope.json')]
d['nodes'].append({'path':'#gallery/.card[data-resource] -> approved_scope48 partition','parent_chain':['body','#gallery','.card','image_pool','immutable48 checkpoint'],'layout_owner':'Existing responsive card/detail layout, no new interface changes.','layout':{'partition_size':20,'media':'C backing through stable D aliases','warnings':'retain previously accepted16184/16189 warnings','cover':'original approved cover bytes and exact start_seconds'},'binding_review':'Scope resolved from producer00:51 report43+J5 and leader48 approval. Only the explicit partition key list may be attached, never later rolling manifest records; all root/cover/fullGIF/renderMP4 SHA preserve the immutable source snapshot.'})
(E/'inspection.json').write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8');p=E/'gui-evidence.json';g=json.loads(p.read_text(encoding='utf-8'));g['inspection']=str(E/'inspection.json');p.write_text(json.dumps(g,ensure_ascii=False,indent=2),encoding='utf-8')
