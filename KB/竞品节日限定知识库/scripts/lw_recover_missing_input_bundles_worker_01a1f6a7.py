import json,hashlib,shutil
from pathlib import Path
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();out=Path('out');assert not out.exists();out.mkdir();records=[]
for task in read(Path('tasks.json')):
 root=Path(task['source_workspace']);assert root.parent==Path.cwd().resolve().parent and sha(root/'out/receipt.json')==task['original_receipt_SHA256']
 for b in task['bundles']:
  options=[root/'original-bundles'/b['file'],root/'bundles'/b['file'],root/b['file'],root/'_immutable_objects'/b['sha256']];source=next((p for p in options if p.is_file() and sha(p)==b['sha256']),None);assert source is not None,('Missing exact original input',b['name'])
  before=(source.stat().st_size,source.stat().st_mtime_ns,sha(source));shutil.copyfile(source,out/b['sha256']);assert before==(source.stat().st_size,source.stat().st_mtime_ns,sha(source))
  records.append({'id':task['id'],'name':b['name'],'output':b['sha256'],'sha256':b['sha256'],'bytes':source.stat().st_size,'source':str(source),'source_job':task['source_job'],'receipt_sha256':task['original_receipt_SHA256'],'original_source_unchanged':True})
(out/'provenance.json').write_text(json.dumps({'records':records,'source_written':False},indent=2),encoding='utf-8');print('BUNDLES_READY '+json.dumps({'count':len(records),'bytes':sum(x['bytes'] for x in records)}))
