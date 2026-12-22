"""09:24 ended-render duplicate tools: preserve all paths and bytes; default dry-run."""
import argparse, datetime as dt, json, os, time
from pathlib import Path
from disk_render_closed_d_cleanup import roots
from disk_render_emergency_cleanup import census, free
from disk_ffmpeg_hardlink_dedupe import locked, digest, no_links, newest
from disk_specialist_approved_cleanup import processes
from disk_render_build_cache_cleanup import report

OUT = Path(r'D:\CodexEvidence\DiskCleanup_01a1f7eb')

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--execute',action='store_true');args=ap.parse_args()
    stamp=dt.datetime.now().strftime('%Y%m%d_%H%M%S_%f')+'_'+str(os.getpid())
    out=OUT/('D收口渲染重复工具_'+stamp+'.json')
    snapshots={};groups={};procs=processes()
    for root in roots:
        no_links(root);assert not any(str(root).lower() in cmd for _,_,cmd in procs),'root occupied '+str(root)
        snapshots.update({str(p):[s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns] for p,s in census(root)[0]})
    for path,meta in snapshots.items():
        p=Path(path)
        if p.name!='ffmpeg.exe' or p.parent.name!='tools':continue
        no_links(p)
        if time.time()-newest(p.parent.parent)<1800:continue
        with locked(p,True) as f:sha=digest(f)
        s=p.lstat();groups.setdefault((s.st_dev,s.st_size,sha),[]).append({'path':path,'identity':meta,'nlink':s.st_nlink})
    result={'at':dt.datetime.now().astimezone().isoformat(),'execute':args.execute,'authority':'Leader09:24 user-approved ended-render intermediates; no active producer roots','before':free(),'items':[],'released_bytes':0}
    def save():out.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    save();targets=set()
    for (_,size,sha),rows in groups.items():
        canonical=max(rows,key=lambda r:r['nlink']);keeper=Path(canonical['path'])
        with locked(keeper,False) as f:
            assert digest(f)==sha
            for r in rows:
                p=Path(r['path'])
                if os.path.samefile(p,keeper):continue
                row={'path':str(p),'keeper':str(keeper),'sha256':sha,'status':'would_link'};result['items'].append(row)
                if args.execute:
                    no_links(p);assert time.time()-newest(p.parent.parent)>=1800
                    assert not any(str(p.parent.parent).lower() in cmd for _,_,cmd in processes())
                    with locked(p,True) as target:
                        assert digest(target)==sha;s=p.lstat()
                        assert [s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns]==r['identity']
                    tmp=p.with_name('ffmpeg.exe.dedupe_'+stamp)
                    try:
                        os.link(keeper,tmp);os.replace(tmp,p);assert os.path.samefile(p,keeper)
                    finally:
                        if tmp.exists():tmp.unlink()
                    targets.add(str(p));row.update(status='linked',released_bytes=size if s.st_nlink==1 else 0)
                    result['released_bytes']+=row['released_bytes'];save()
            f.seek(0);assert digest(f)==sha
    observed={str(p):[s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns] for root in roots for p,s in census(root)[0]}
    assert all(observed.get(p)==meta for p,meta in snapshots.items() if p not in targets),'outside selected tool paths changed'
    result.update(outside_tools='PASS',verified=True,after=free());save()
    if args.execute:report('已提交',f"09:24已结束渲染工具去重{len(targets)}路径，原路径/字节保留，非工具元数据PASS，释放估计{result['released_bytes']/2**30:.4f}GiB；C/D/E={result['after']}；证据={out}")
    print(json.dumps({'receipt':str(out),'target_paths':len(result['items']),'released_GiB':result['released_bytes']/2**30,'free':result['after']},ensure_ascii=False))

if __name__=='__main__':main()
