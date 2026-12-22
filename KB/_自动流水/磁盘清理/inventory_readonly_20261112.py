"""Read-only metadata inventory; never follows Windows reparse points."""
import os, json, time, shutil, heapq, concurrent.futures
from pathlib import Path
from datetime import datetime

OUT = Path(__file__).parent
def scan(root):
    start=time.time(); folders={}; errors=[]; links=[]; largest=[]
    st=Path(root).lstat()
    if getattr(st,'st_file_attributes',0)&0x400:
        return {'root':str(root),'bytes':0,'files':0,'newest':0,'seconds':0,
                'folders':{},'largest_files':[],'reparse_skipped':[str(root)],'errors':[],'excluded_root':True}
    def walk(path):
        total=count=0; newest=0
        try:
            entries=list(os.scandir(path))
        except OSError as e:
            errors.append([str(path),str(e)]);return 0,0,0
        for ent in entries:
            try:
                st=ent.stat(follow_symlinks=False)
                if getattr(st,'st_file_attributes',0)&0x400:
                    links.append(ent.path);continue
                if ent.is_dir(follow_symlinks=False):
                    size,n,mt=walk(ent.path);total+=size;count+=n;newest=max(newest,mt)
                else:
                    total+=st.st_size;count+=1;newest=max(newest,st.st_mtime)
                    item=(st.st_size,ent.path,st.st_mtime)
                    if len(largest)<40:heapq.heappush(largest,item)
                    elif item>largest[0]:heapq.heapreplace(largest,item)
            except OSError as e:errors.append([ent.path,str(e)])
        if total>=50*2**20 or str(path)==str(root):
            folders[str(path)]={'bytes':total,'files':count,'newest':newest}
        return total,count,newest
    size,n,mt=walk(str(root))
    result={'root':str(root),'bytes':size,'files':n,'newest':mt,'seconds':round(time.time()-start,2),
            'folders':folders,'largest_files':sorted(largest,reverse=True),'reparse_skipped':links,'errors':errors}
    return result

if __name__=='__main__':
    roots=[Path('C:/x3-project/.git'),Path(os.environ['TEMP'])]
    results=[]
    for p in roots:
        r=scan(p);results.append(r)
        print('FIRST',str(p),round(r['bytes']/2**30,3),'GiB',len(r['errors']),'errors',flush=True)
        (OUT/'inventory_sizes_20261112.json').write_text(json.dumps(results,ensure_ascii=False),encoding='utf-8')
    roots=[]
    for p in Path('C:/').iterdir():
        try:
            st=p.lstat()
            if p.is_dir() and not (getattr(st,'st_file_attributes',0)&0x400):roots.append(p)
        except OSError:pass
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
        for r in ex.map(scan,roots):
            results.append(r)
            print('ROOT',r['root'],round(r['bytes']/2**30,3),'GiB',len(r['errors']),'errors',flush=True)
            (OUT/'inventory_sizes_20261112.json').write_text(json.dumps(results,ensure_ascii=False),encoding='utf-8')
    usage={d:shutil.disk_usage(d)._asdict() for d in ['C:/','D:/']}
    (OUT/'inventory_disk_20261112.json').write_text(json.dumps({'time':datetime.now().astimezone().isoformat(),'usage':usage},ensure_ascii=False),encoding='utf-8')
    print('DONE',flush=True)
