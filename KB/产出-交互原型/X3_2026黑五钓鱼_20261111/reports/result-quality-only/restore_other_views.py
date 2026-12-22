from pathlib import Path
import ast,hashlib,json,os
R=Path(__file__).resolve().parent;P=R.parents[1]
patch=P/'reports/quality-colors/patch_quality_views.py'
edits=[]
for node in ast.parse(patch.read_text(encoding='utf-8')).body:
    if isinstance(node,ast.Expr) and isinstance(node.value,ast.Call) and isinstance(node.value.func,ast.Name) and node.value.func.id=='change':
        args=[ast.literal_eval(v)for v in node.value.args];edits.append((args[0],args[1],args[2]if len(args)>2 else 1))
path=P/'revision-v2/x3_views.js';data=path.read_text(encoding='utf-8')
for original,modified,count in reversed(edits):
    assert data.count(modified)==count,(modified[:80],data.count(modified),count)
    data=data.replace(modified,original)
baseline=json.loads((P/'reports/x3-subviews/gui-evidence.json').read_text(encoding='utf-8'))['targets'][str(path)]
assert hashlib.sha256(data.replace('\n',os.linesep).encode('utf-8')).hexdigest()==baseline,'Other edits detected: refuse to overwrite'
path.write_text(data,encoding='utf-8')
assert hashlib.sha256(path.read_bytes()).hexdigest()==baseline
print('Restored exact pre-color x3_views.js SHA',baseline)
