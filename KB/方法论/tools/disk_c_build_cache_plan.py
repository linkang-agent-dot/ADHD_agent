"""Read-only plan for additional C uv build-cache approval; never deletes."""
import collections, datetime as dt, json, os, shutil, stat, time
from pathlib import Path
import psutil
ROOT=Path(r'C:\Users\linkang\AppData\Local\uv\cache\builds-v0')
OUT=Path(r'C:\ADHD_agent\KB\_自动流水\磁盘清理\统一入口')
rows=[]; identities={}; counts=collections.Counter(); selected=[]
commands=[]
for p in psutil.process_iter(['pid','cmdline','exe']):
    try: commands.append((p.pid,' '.join(p.info['cmdline'] or [])+' '+(p.info['exe'] or '')))
    except (psutil.NoSuchProcess,psutil.AccessDenied): pass
for child in ROOT.iterdir():
    row={'path':str(child),'files':0,'bytes':0,'newest':0,'reparse':0,'errors':0}; files=[]; stack=[child]
    while stack:
        p=stack.pop()
        try:
            s=p.lstat()
            if s.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT: row['reparse']+=1; continue
            if stat.S_ISDIR(s.st_mode): stack.extend(p.iterdir()); continue
            row['files']+=1; row['bytes']+=s.st_size; row['newest']=max(row['newest'],s.st_mtime)
            files.append((str(p),s.st_dev,s.st_ino,s.st_nlink,s.st_size,s.st_mtime_ns))
        except OSError: row['errors']+=1
    row['process_refs']=[pid for pid,cmd in commands if str(child).lower() in cmd.lower()]
    row['eligible_for_approval']=not(row['reparse'] or row['errors'] or row['process_refs']) and row['files']>0 and time.time()-row['newest']>=1800
    row['newest_iso']=dt.datetime.fromtimestamp(row['newest']).astimezone().isoformat()
    if row['eligible_for_approval']:
        selected.extend(files)
        for _,dev,ino,nlink,size,_ in files: counts[(dev,ino)]+=1; identities[(dev,ino)]=(nlink,size)
    rows.append(row)
data={'at':dt.datetime.now().astimezone().isoformat(),'readonly':True,'approved':False,'root':str(ROOT),'items':rows,'selected_files':selected,'selected_paths':[r['path'] for r in rows if r['eligible_for_approval']], 'logical_GiB':sum(r['bytes'] for r in rows if r['eligible_for_approval'])/2**30,'reclaimable_data_GiB_estimate':sum(size for k,(links,size) in identities.items() if counts[k]==links)/2**30,'free_GiB':{d:shutil.disk_usage(d+':\\').free/2**30 for d in 'CDE'}}
p=OUT/'C盘uv构建缓存_待批计划_20261120.json';p.write_text(json.dumps(data,ensure_ascii=False,indent=1),encoding='utf-8')
print(json.dumps({k:v for k,v in data.items() if k not in ('selected_files','items')},ensure_ascii=False))
