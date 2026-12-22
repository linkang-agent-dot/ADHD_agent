"""Read-only owned-E inventory. Reports and proposed cleanup list go to D; never deletes/moves/follows junctions."""
import os,json,shutil,collections
from pathlib import Path
from datetime import datetime
ROOTS=[Path('E:/CompetitorRender/LWLight_01a1f6a7_20261120'),Path('E:/CompetitorRender/SS_01a1f6a7_20261120')]
OUT=Path('D:/CompetitorRender/LWLight_01a1f6a7_20261120/磁盘只读盘点_1425')
if os.environ.get('COMPETITOR_OWNED_INVENTORY_OUT'):OUT=Path(os.environ['COMPETITOR_OWNED_INVENTORY_OUT'])
if os.environ.get('COMPETITOR_OWNED_INVENTORY_ALL')=='1':ROOTS=sorted(p for p in Path('E:/CompetitorRender').iterdir() if p.is_dir() and '01a1f6a7' in p.name)
OUT.mkdir(parents=True,exist_ok=True)
groups={};roots=[];candidates={};errors=[]
for root in ROOTS:
    assert root.is_dir(),root
    identities={};total=0;count=0
    for parent,dirs,files in os.walk(root,followlinks=False):
        dirs[:]=[x for x in dirs if not (Path(parent)/x).is_junction() and not (Path(parent)/x).is_symlink()]
        for name in files:
            p=Path(parent)/name
            try:st=p.stat()
            except OSError as ex:errors.append({'path':str(p),'error':str(ex)});continue
            if p.is_symlink():continue
            rel=p.relative_to(root); parts=rel.parts; key=str(root/(parts[0] if len(parts)>1 else '.'))
            g=groups.setdefault(key,{'path':key,'files':0,'logical_bytes':0,'hardlinked_paths':0,'latest_mtime':0})
            g['files']+=1;g['logical_bytes']+=st.st_size;g['hardlinked_paths']+=int(st.st_nlink>1);g['latest_mtime']=max(g['latest_mtime'],st.st_mtime)
            total+=st.st_size;count+=1;ident=(st.st_dev,st.st_ino);identities.setdefault(ident,st.st_size)
            # Derived build caches only. Keep every source/APK/output/media/receipt/input frozen.
            cache=next((i for i,x in enumerate(parts[:-1]) if i==1 and parts[0].startswith('UnityProject') and x in ['Library','Temp','obj']),None)
            temporary=next((i for i,x in enumerate(parts[:-1]) if x=='awm_temp'),None)
            if cache is not None or temporary is not None:
                i=cache if cache is not None else temporary; target=root.joinpath(*parts[:i+1]);targetkey=str(target)
                c=candidates.setdefault(targetkey,{'path':targetkey,'kind':'rebuildable_Unity_cache' if cache is not None else 'finished_job_temp_to_review','files':0,'logical_bytes':0,'identities':{},'action':'待leader批准后才可删/挪；本脚本只读','approval':'NOT_RECEIVED'})
                c['files']+=1;c['logical_bytes']+=st.st_size
                v=c['identities'].setdefault(ident,{'bytes':st.st_size,'links':st.st_nlink,'in_candidate':0});v['in_candidate']+=1
    roots.append({'path':str(root),'files':count,'logical_bytes':total,'unique_file_bytes':sum(identities.values()),'unique_bytes_are_not_allocated_disk_usage':True})
for c in candidates.values():
    values=c.pop('identities').values();c['unique_file_bytes']=sum(x['bytes'] for x in values)
    # A conservative content-size estimate only; ignores compression/NTFS cluster allocation.
    c['exclusive_link_content_bytes_estimate']=sum(x['bytes'] for x in values if x['links']==x['in_candidate'])
    c['actual_reclaim_not_measured']=True
for g in groups.values():g['logical_GiB']=round(g['logical_bytes']/2**30,4);g['latest_mtime']=datetime.fromtimestamp(g['latest_mtime']).astimezone().isoformat()
for c in candidates.values():c['logical_GiB']=round(c['logical_bytes']/2**30,4)
result={'at':datetime.now().astimezone().isoformat(),'roots':roots,'directories':sorted(groups.values(),key=lambda x:-x['logical_bytes']),
        'cleanup_candidates_for_approval_only':sorted(candidates.values(),key=lambda x:-x['logical_bytes']),
        'retain':['all frozen media and original PNG ZIPs','all APK outputs/source/build receipts','immutable source bundles and source input records','all manifests and device return receipts','SS rescue packs until exact contents/remaining copies separately verified'],
        'errors':errors,'files_written_to_E':False,'files_deleted':False,'files_moved':False,
        'disk_free_GiB':{x:round(shutil.disk_usage(x+':/').free/2**30,3) for x in ['C','D','E']},
        'size_note':'Logical and deduplicated content bytes; hardlinks can inflate path sums. Not guaranteed reclaimable/allocated bytes. No active-project conclusion inferred from directory mtime.'}
(OUT/'inventory.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
lines=['# 本窗E盘只读盘点与待批清单','',result['at'],'','无删除/移动；E没有新落盘。当前空闲GiB：'+str(result['disk_free_GiB']),'','## 目录逻辑大小（不能直接当可释放量）','','|目录|GiB|文件数|','|---|---:|---:|']
for g in result['directories']:lines.append('|'+g['path']+'|'+str(g['logical_GiB'])+'|'+str(g['files'])+'|')
lines+=['','## 仅提请审批的可重建缓存/临时目录','','保留源文件、冻结APK、成品、全部原帧与验收回执。以下均未获本次删除/移动批准：','','|路径|逻辑GiB|去重内容GiB|说明|','|---|---:|---:|---|']
for c in result['cleanup_candidates_for_approval_only']:lines.append('|'+c['path']+'|'+str(c['logical_GiB'])+'|'+str(round(c['unique_file_bytes']/2**30,4))+'|'+c['kind']+'；待批|')
lines+=['',result['size_note']]
(OUT/'README.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
print(json.dumps({'report':str(OUT/'README.md'),'roots':roots,'candidates':result['cleanup_candidates_for_approval_only'],'errors':len(errors),'disk_free_GiB':result['disk_free_GiB']},ensure_ascii=False))
