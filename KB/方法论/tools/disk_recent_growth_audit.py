"""Read-only recent-write size audit, with no junction traversal or contents read."""
import argparse, collections, datetime, json, os, shutil, stat, time
from pathlib import Path

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('roots',nargs='+'); ap.add_argument('--minutes',type=int,default=90)
    args=ap.parse_args(); cutoff=time.time()-args.minutes*60; rows=[]; totals=[]
    for name in args.roots:
        root=Path(name)
        if not root.exists() or root.lstat().st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT: continue
        start=time.monotonic(); stack=[root]; size=0; recent=0; count=0; groups=collections.Counter(); all_groups=collections.Counter(); errors=0
        while stack and time.monotonic()-start<55:
            folder=stack.pop()
            try:
                with os.scandir(folder) as entries:
                    for e in entries:
                        try:
                            s=e.stat(follow_symlinks=False)
                            if s.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT: continue
                            if e.is_dir(follow_symlinks=False): stack.append(Path(e.path)); continue
                            size+=s.st_size; count+=1
                            all_groups[Path(e.path).relative_to(root).parts[0]]+=s.st_size
                            if s.st_mtime>=cutoff:
                                recent+=s.st_size; rel=Path(e.path).relative_to(root)
                                groups[str(Path(*rel.parts[:2]))]+=s.st_size
                                if s.st_size>=20*2**20: rows.append({'path':e.path,'GiB':round(s.st_size/2**30,4),'mtime':datetime.datetime.fromtimestamp(s.st_mtime).astimezone().isoformat()})
                        except OSError: errors+=1
            except OSError: errors+=1
        totals.append({'root':str(root),'logical_GiB':round(size/2**30,4),'recent_file_logical_GiB':round(recent/2**30,4),'files':count,'partial':bool(stack),'errors':errors,'top_children':[(k,round(v/2**30,4)) for k,v in all_groups.most_common(15)],'top_recent_groups':[(k,round(v/2**30,4)) for k,v in groups.most_common(12)]})
    result={'at':datetime.datetime.now().astimezone().isoformat(),'read_only':True,'recent_size_is_not_growth_delta':True,'roots':totals,'largest_recent_files':sorted(rows,key=lambda r:-r['GiB'])[:35],'free_GiB':{d:round(shutil.disk_usage(d+':\\').free/2**30,4) for d in 'CDE'}}
    out=Path(r'C:\ADHD_agent\KB\_自动流水\磁盘清理\统一入口')/('recent_growth_'+datetime.datetime.now().strftime('%Y%m%d_%H%M%S_%f')+'.json')
    out.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8'); print(json.dumps({'evidence':str(out),**result},ensure_ascii=False),flush=True)

if __name__=='__main__': main()
