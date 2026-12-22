"""Read accepted legacy request files and their original Nova wrapper; never mutate source workspaces."""
import json,hashlib,shutil
from pathlib import Path
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
tasks=read(Path('tasks.json'));out=Path('out');assert not out.exists();out.mkdir();records=[]
for task in tasks:
 root=Path(task['source_workspace']);assert root.parent==Path.cwd().resolve().parent
 receipt=root/'out/receipt.json';assert sha(receipt)==task['original_receipt_SHA256']
 candidates=list((root/'requests').glob('*.json'))+list(root.glob('*request*.json'))
 found=[]
 for p in candidates:
  cfg=read(p)
  if cfg.get('skinId')==task['id'] and cfg.get('capture') is True:found.append((p,cfg))
 assert found,{'id':task['id'],'root_files':[p.name for p in root.iterdir()]}
 assert len({sha(p) for p,_ in found})==1,('Ambiguous original capture request',task['id'])
 p,cfg=found[0];dest=out/task['id'];dest.mkdir();before=(p.stat().st_size,p.stat().st_mtime_ns,sha(p));shutil.copyfile(p,dest/'capture_request.json')
 bundles=[]
 for b in cfg['bundles']:
  if b['name']!='lw_original_nova_apply_host_container':continue
  options=[root/'original-bundles'/b['file'],root/'bundles'/b['file'],root/b['file'],root/'_immutable_objects'/b['sha256']]
  source=next((x for x in options if x.is_file() and sha(x)==b['sha256']),None);assert source is not None,b
  shutil.copyfile(source,dest/b['file']);bundles.append(dict(b,bytes=source.stat().st_size,source=str(source)))
 assert before==(p.stat().st_size,p.stat().st_mtime_ns,sha(p)) and sha(receipt)==task['original_receipt_SHA256']
 records.append({'id':task['id'],'source_job':task['source_job'],'source_workspace':str(root),'original_receipt_SHA256':task['original_receipt_SHA256'],'request_source':str(p),'request_sha256':sha(p),'request_output':str(dest/'capture_request.json'),'bundles':bundles,'original_source_unchanged':True})
(out/'provenance.json').write_text(json.dumps({'records':records,'source_written':False},indent=2),encoding='utf-8');print(json.dumps(records))
