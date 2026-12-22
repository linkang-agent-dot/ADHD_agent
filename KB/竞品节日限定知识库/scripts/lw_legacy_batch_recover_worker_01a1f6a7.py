"""Archive only uniquely bound original old PNGs into a fresh workspace; never render or modify old sources."""
import json,hashlib,zipfile
from pathlib import Path
from datetime import datetime
cfg=json.loads(Path('tasks.json').read_text(encoding='utf-8'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();out=Path('out');assert not out.exists();out.mkdir();records=[]
for m in cfg['tasks']:
    root=Path(m['workspace']);assert root.parent==Path.cwd().resolve().parent and root!=Path.cwd().resolve()
    receipt=root/'out/receipt.json';assert sha(receipt)==m['receipt_sha256']
    cycle=root/'out'/m['id']/'cycle'
    for name,digest in m['metadata_SHA256'].items():assert sha(cycle/name)==digest
    frames=[json.loads(s) for s in (cycle/'frames.jsonl').read_text(encoding='utf-8-sig').splitlines() if s.strip()];assert len(frames)==m['expected_frames']
    archive=out/(m['id']+'_原job恢复PNG.zip');items=[];source=[receipt]+[cycle/n for n in m['metadata_SHA256']]+[cycle/'frames'/r['file'] for r in frames]
    before={str(p):(p.stat().st_size,p.stat().st_mtime_ns,sha(p)) for p in source}
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_STORED) as z:
        for name in m['metadata_SHA256']:z.write(cycle/name,name)
        z.write(receipt,'source_receipt.json')
        for r in frames:
            assert Path(r['file']).name==r['file'];p=cycle/'frames'/r['file'];digest=sha(p)
            if r['index']==0:assert digest==m['first_frame']['sha256']
            z.write(p,'frames/'+r['file']);items.append({'index':r['index'],'file':r['file'],'bytes':p.stat().st_size,'sha256':digest})
    assert before=={str(p):(p.stat().st_size,p.stat().st_mtime_ns,sha(p)) for p in source}
    records.append({'id':m['id'],'source_job':m['source_job'],'source_workspace':str(root),'original_receipt_SHA256':m['receipt_sha256'],'metadata_SHA256':m['metadata_SHA256'],
                    'frames':items,'frame_count':len(items),'archive':archive.name,'archive_bytes':archive.stat().st_size,'archive_SHA256':sha(archive),'legacy_deleted_archive':m['legacy_deleted_archive'],
                    'new_container_not_original_deleted_ZIP':True,'rendered_new_frames':False,'decoded_from_video':False,'source_unchanged':True})
(out/'recovery_provenance.json').write_text(json.dumps({'at':datetime.now().astimezone().isoformat(),'records':records,'source_workspaces_written':False},ensure_ascii=False,indent=2),encoding='utf-8')
print('RECOVERY_READY '+json.dumps({'archives':len(records),'archive_bytes':sum(r['archive_bytes'] for r in records),'ids':[r['id'] for r in records]}))
