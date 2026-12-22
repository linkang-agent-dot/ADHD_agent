"""Read original historical workspace only; archive existing native PNG bytes into this fresh job's out."""
import hashlib,json,zipfile
from pathlib import Path
from datetime import datetime
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
m=json.loads(Path('recovery_input.json').read_text(encoding='utf-8'))
source=Path(m['source_workspace']).resolve();assert source==Path(m['source_workspace'])
assert Path.cwd().resolve()!=source and source.parent==Path('/Users/tap4fun/awm/worker/workspaces')
receipt=source/'out/receipt.json';assert sha(receipt)==m['source_receipt_SHA256']
cycle=source/'out'/m['id']/'cycle';frames=[json.loads(x) for x in (cycle/'frames.jsonl').read_text(encoding='utf-8-sig').splitlines() if x.strip()]
assert len(frames)==m['frame_count']
for name,digest in m['cycle_metadata_SHA256'].items():assert sha(cycle/name)==digest
out=Path('out');assert not out.exists();out.mkdir();archive=out/(m['id']+'_原job恢复PNG.zip');rows=[]
source_files=[receipt]+[cycle/n for n in m['cycle_metadata_SHA256']]+[cycle/'frames'/r['file'] for r in frames]
before={str(p):(p.stat().st_size,p.stat().st_mtime_ns,sha(p)) for p in source_files}
with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_STORED) as z:
    for name in m['cycle_metadata_SHA256']:z.write(cycle/name,name)
    z.write(receipt,'source_receipt.json')
    for r in frames:
        assert Path(r['file']).name==r['file']
        p=cycle/'frames'/r['file'];digest=sha(p)
        if r['index']==0:assert digest==m['first_frame_SHA256']
        z.write(p,'frames/'+r['file']);rows.append({'index':r['index'],'file':r['file'],'bytes':p.stat().st_size,'sha256':digest})
after={str(p):(p.stat().st_size,p.stat().st_mtime_ns,sha(p)) for p in source_files};assert before==after
proof={'at':datetime.now().astimezone().isoformat(),'id':m['id'],'source_job':m['source_job'],'source_workspace':str(source),
       'original_receipt_SHA256':sha(receipt),'cycle_metadata_SHA256':m['cycle_metadata_SHA256'],'frames':rows,'frame_count':len(rows),
       'archive':archive.name,'archive_bytes':archive.stat().st_size,'archive_SHA256':sha(archive),
       'deleted_legacy_archive_SHA256':m['deleted_legacy_archive_SHA256'],'not_identical_to_legacy_archive_claimed':True,
       'source_files_unchanged':True,'source_workspace_written':False,'rendered_new_frames':False,'decoded_from_MP4':False}
(out/'recovery_provenance.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'archive':archive.name,'frame_count':len(rows),'sha256':proof['archive_SHA256'],'source_unchanged':True}))
