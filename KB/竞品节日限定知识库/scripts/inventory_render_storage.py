"""Read-only sizes of this task's D-drive render/capture directories; never delete."""
import heapq,json,os
from collections import defaultdict
from datetime import datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
TARGETS=[Path(r'D:\CompetitorRender\LA_20261117'),Path(r'D:\CompetitorRender\DW_20261117'),
         Path(r'D:\gamelab_cache\la_device_presentation_20261117'),Path(r'D:\gamelab_cache\skin_catalog_8games_20261117'),Path(r'D:\gamelab_cache\dw_native_20261117')]
def main():
    rows=[];largest=[];errors=[]
    for root in TARGETS:
        if not root.is_dir():continue
        sizes=defaultdict(int);count=0;total=0
        for folder,dirs,files in os.walk(root,followlinks=False):
            dirs[:]=[d for d in dirs if not (Path(folder)/d).is_symlink()]
            for name in files:
                p=Path(folder)/name
                try:size=p.stat().st_size
                except OSError as e:errors.append({'path':str(p),'error':str(e)});continue
                parts=p.relative_to(root).parts;group='/'.join(parts[:2])
                sizes[group]+=size;total+=size;count+=1
                heapq.heappush(largest,(size,str(p)))
                if len(largest)>20:heapq.heappop(largest)
        rows.append({'root':str(root),'bytes':total,'files':count,'largest_groups':sorted(sizes.items(),key=lambda v:v[1],reverse=True)[:15]})
    result={'at':datetime.now().astimezone().isoformat(),'read_only':True,'directories':rows,'largest_files':[{'bytes':s,'path':p} for s,p in sorted(largest,reverse=True)],'errors':errors}
    dest=ROOT/'美术资产/磁盘阻塞目录占用.json';dest.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'report':str(dest),'directories':[{'root':r['root'],'GiB':round(r['bytes']/2**30,3),'files':r['files'],'top_groups':r['largest_groups'][:5]} for r in rows]},ensure_ascii=False))
if __name__=='__main__':main()
