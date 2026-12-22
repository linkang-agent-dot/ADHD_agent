"""Merge completed browser proofs by view; never invent results or replay unchanged UI."""
import argparse
import hashlib
import json
from pathlib import Path

ap=argparse.ArgumentParser()
ap.add_argument('--manifest',type=Path,required=True)
ap.add_argument('--proof',type=Path,action='append',required=True)
ap.add_argument('--acceptance-tool',type=Path,action='append',default=[])
a=ap.parse_args()
raw=a.manifest.read_text(encoding='utf-8')
ledger=json.loads(raw)
tools={str(p) for p in a.acceptance_tool}
assert all(p.name.startswith('verify_') and p.suffix=='.py' for p in a.acceptance_tool)
# GUI fingerprints protect production inputs; runner revisions are provenance,
# not files consumed by other independent browser suites.
targets={p:sha for p,sha in ledger['targets'].items() if p not in tools}
for name,sha in targets.items():
    assert hashlib.sha256(Path(name).read_bytes()).hexdigest()==sha,name
def scoped(view):
    assert {p:view['tested_targets'].get(p) for p in targets}==targets,view['view']
    extra={p:sha for p,sha in view['tested_targets'].items() if p not in targets}
    if extra:view={**view,'additional_tested_targets':extra,'tested_targets':targets}
    return view
views={v['view']:scoped(v) for v in ledger.get('runtime',[])}
for path in a.proof:
    proof=json.loads(path.read_text(encoding='utf-8'))
    assert proof['result']=='PASS',path
    for view in proof['views']:
        view=scoped(view)
        assert Path(view['screenshot']).is_file(),view['screenshot']
        assert all(view['checks'].get(k) is True for k in ['bounds','text','resources','interaction_states'])
        views[view['view']]=view
assert all(name in views for name in ledger['views'])
ledger['runtime']=list(views.values())
ledger['targets']=targets
if tools:ledger['acceptance_tool_revisions']={p:hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in tools}
ledger['merged_browser_proofs']=[str(p.resolve()) for p in a.proof]
assert a.manifest.read_text(encoding='utf-8')==raw
a.manifest.write_text(json.dumps(ledger,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'views':len(views),'required':ledger['views'],'proofs':len(a.proof)},ensure_ascii=False))
