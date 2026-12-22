"""Materialize exactly the eight authorized PNGs from verified local LFS cache.

They are new/untracked in this WT, so git-lfs checkout (index-based) cannot pick
them. Never fetch, touch shared WT files, alter index/refs, or modify metadata.
"""
from pathlib import Path
import datetime, hashlib, io, json, os, shutil, subprocess
from PIL import Image
from fix_path_activity import linkage,parse

E=Path(__file__).resolve().parent
W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105')
ENV=dict(os.environ,GIT_OPTIONAL_LOCKS='0')


def sha(b):return hashlib.sha256(b).hexdigest()
def git(*args):return subprocess.check_output(['git','-C',str(W),*args],env=ENV)
def save(name,x):(E/name).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')


def main():
    plan=json.loads((E/'lfs_materialization_plan.json').read_text(encoding='utf-8'))
    assert len(plan['files'])==8 and not plan['missingOrInvalid']
    assert git('branch','--show-current').decode().strip()=='work/bf-slot-df-b776-20261105'
    ix=Path(git('rev-parse','--git-path','index').decode().strip())
    if not ix.is_absolute():ix=W/ix
    old_ix=sha(ix.read_bytes());old_head=git('rev-parse','HEAD').decode().strip()
    ref_before=git('show-ref')
    audit=json.loads((E/'audit.json').read_text(encoding='utf-8'))
    assert all(sha((W/p).read_bytes())==h for p,h in audit['protectedSHA256'].items())
    assert sha((W/audit['target']).read_bytes())==audit['sourceAfterSHA256']
    assert shutil.disk_usage('D:/').free>plan['totalImageBytes']+1024**3
    prepared=[]
    for row in plan['files']:
        p=W/row['path'];pointer=p.read_bytes();assert sha(pointer)==row['pointerSHA256']
        assert not git('ls-files','--',row['path']).strip(),'Reassess tracked paths: index changed'
        data=Path(row['cachePath']).read_bytes()
        assert len(data)==row['bytes'] and sha(data)==row['oid']
        assert data.startswith(b'\x89PNG\r\n\x1a\n')
        with Image.open(io.BytesIO(data)) as image:
            image.load();assert image.format=='PNG';size=list(image.size);mode=image.mode
        prepared.append((row,pointer,data,size,mode))
    original=E/'png_pointer_preimages';original.mkdir(exist_ok=True)
    for row,pointer,data,size,mode in prepared:
        out=original/(Path(row['path']).name+'.pointer');assert not out.exists(),'Never overwrite preimages'
        out.write_bytes(pointer)
    # All eight payloads and all concurrent-input guards pass before mutation.
    for row,pointer,data,size,mode in prepared:
        assert (W/row['path']).read_bytes()==pointer
    for row,pointer,data,size,mode in prepared:
        (W/row['path']).write_bytes(data)
    result=[]
    for row,pointer,data,size,mode in prepared:
        current=(W/row['path']).read_bytes()
        assert sha(current)==row['oid'] and len(current)==row['bytes']
        result.append({**row,'afterSHA256':sha(current),'decodedPNG':True,'dimensions':size,'mode':mode,'source':'verified existing shared git LFS cache','networkFetchUsed':False})
    paths=(W/audit['target']).read_bytes();links,current_protected=linkage(paths)
    _,_,keys,values=parse(paths)
    checks={'all8DecodePNG':all(x['decodedPNG'] for x in result),'all8OIDsAndSizesMatchDonor':all(x['afterSHA256']==x['oid'] for x in result),
            'pathSHAUnchanged':sha(paths)==audit['sourceAfterSHA256'],'pathKeysValues2111Aligned':len(keys)==len(values)==2111 and keys==values,
            'all8GuidMetaObjPathConstValid':all(x['hasSerializedKey'] and x['localPNGMaterialized'] for x in links),
            'metadataDisplayConstantsUnchanged':all(sha((W/p).read_bytes())==h for p,h in audit['protectedSHA256'].items() if not p.endswith('.png')),
            'indexUnchanged':sha(ix.read_bytes())==old_ix,'headUnchanged':git('rev-parse','HEAD').decode().strip()==old_head,
            'allRefsUnchanged':git('show-ref')==ref_before}
    assert all(checks.values()),checks
    receipt={'capturedAt':datetime.datetime.now().astimezone().isoformat(),'donorRef':plan['donorRef'],'donorCommit':plan['donorCommit'],
        'dFreeBytesBefore':plan['dFreeBytes'],'dFreeBytesAfter':shutil.disk_usage('D:/').free,'totalImageBytes':plan['totalImageBytes'],
        'method':'Exact authorized untracked WT paths written from pre-existing verified shared LFS objects. No cache mutation or network fetch.',
        'files':result,'checks':checks,'passed':True,'indexSHA256':old_ix,'gitHead':old_head,'unityUsed':False,'runtimeVisualVerified':False}
    save('lfs_materialization.json',receipt)
    audit['registrationProtectedSHA256BeforePNGMaterialization']=audit['protectedSHA256']
    audit['protectedSHA256']=current_protected
    audit['registrationLinksBeforePNGMaterialization']=audit['links']
    audit['links']=links
    for link in audit['links']:
        hit=next(r for r in result if r['path']=='client/'+link['objPath'])
        link.update(dimensions=hit['dimensions'],mode=hit['mode'],expectedLFSObjectSHA256=hit['oid'],expectedLFSObjectBytes=hit['bytes'])
    audit['originalRegistryOnlyWTWrite']=audit.pop('onlyWTWrite')
    audit['onlyWTWrites']=[audit['target']]+[r['path'] for r in result]
    audit['PNGMaterializationAuthorizedByParent']=True
    audit['PNGMaterializationChecks']=checks
    audit['PNGMaterializationReceipt']='lfs_materialization.json'
    audit['updatedAt']=receipt['capturedAt']
    save('audit.json',audit)
    print(json.dumps({'passed':True,'materialized':len(result),'totalBytes':plan['totalImageBytes'],'dimensions':{Path(r['path']).name:r['dimensions'] for r in result},'checks':checks},ensure_ascii=False))


if __name__=='__main__':main()
