"""Read one exact original native Nova host container from its accepted old workspace; do not rebuild shaders."""
import json,hashlib,shutil
from pathlib import Path
m=json.loads(Path('input.json').read_text(encoding='utf-8'));root=Path(m['workspace']);assert root.parent==Path.cwd().resolve().parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();assert sha(root/'out/receipt.json')==m['receipt_sha256']
out=Path('out');assert not out.exists();out.mkdir();records=[]
for b in m['bundles']:
 paths=[root/'original-bundles'/b['file'],root/'bundles'/b['file'],root/b['file'],root/'_immutable_objects'/b['sha256']]
 p=next((p for p in paths if p.is_file() and sha(p)==b['sha256']),None);assert p is not None,('Original bundle not found at declared old input locations',b['file'])
 before=(p.stat().st_size,p.stat().st_mtime_ns,sha(p));shutil.copyfile(p,out/b['file']);assert sha(out/b['file'])==b['sha256'] and before==(p.stat().st_size,p.stat().st_mtime_ns,sha(p))
 records.append({'name':b['name'],'file':b['file'],'sha256':b['sha256'],'bytes':p.stat().st_size,'source':str(p),'original_source_unchanged':True})
(out/'bundle_provenance.json').write_text(json.dumps({'source_job':m['source_job'],'receipt_sha256':m['receipt_sha256'],'records':records,'shader_rebuilt':False,'source_written':False},indent=2),encoding='utf-8');print(json.dumps(records))
