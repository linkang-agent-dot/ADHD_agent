"""Read-only competitor deep-clean inventory and approval plan.

No deletion, tool centralization or source writes. This is a planning component
of disk_cleanup.py; execution must be a separately approved frozen manifest.
"""
from pathlib import Path
import argparse
import collections
import concurrent.futures
import ctypes
import datetime as dt
import hashlib
import json
import os
import re
import shutil
import sqlite3
import stat
import tarfile
import time
import urllib.request
import urllib.parse
import zipfile

ROOTS=tuple(map(Path,[r'E:\CompetitorRender',r'E:\CompetitorRender_fromD',r'D:\CompetitorRender']))
SITE='https://demo.tap4fun.com/gamelab-skin-library_c201/'
EXPECTED='1e41a971441aa8870ec6f80f8eeae73a5167477474bb9c8c074d787fecdbfc58'
OLD=Path(r'D:\CodexEvidence\CompetitorSlim_20261123_01a20765')
HOLD=re.compile(r'(?i)(?<![0-9a-z])(?:29201387|29201336|1387|1336)(?![0-9a-z])|天谕神坛|紫蚀魔堡')
TEXT={'.md','.txt','.json','.jsonl','.yaml','.yml','.log','.csv','.tsv','.html','.py','.ps1','.sh','.cs','.xml','.meta','.asmdef','.asmref','.ini','.cfg','.config','.bat','.cmd','.shader','.cginc','.hlsl','.c','.h','.cpp','.props','.targets','.sln','.csproj'}
MEDIA={'.png','.jpg','.jpeg','.webp','.gif','.mp4','.mov','.mkv','.avi','.bmp','.tga','.tiff','.wav','.ogg','.mp3','.webm'}
PACK={'.apk','.whl','.zip','.gz','.tar','.7z','.xapk','.aab','.rar'}
BOUNDARY={'原生输入','导出输入','原AWM输入','原AWM作业','原生作业','导出作业','原生暂存','导出结果','native_inputs','encode_inputs','native_results','encode_results','下载作业','outputs','deliveries','交付','交付证据'}


def dump(path,obj):
    Path(path).write_text(json.dumps(obj,ensure_ascii=False,indent=1),encoding='utf-8')


def digest(path):
    with open(path,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()


def allocated(path):
    kernel=ctypes.WinDLL('kernel32',use_last_error=True);fn=kernel.GetCompressedFileSizeW
    fn.argtypes=[ctypes.c_wchar_p,ctypes.POINTER(ctypes.c_ulong)];fn.restype=ctypes.c_ulong
    hi=ctypes.c_ulong();ctypes.set_last_error(0);lo=fn(str(path),ctypes.byref(hi))
    if lo==0xffffffff and ctypes.get_last_error():raise ctypes.WinError(ctypes.get_last_error())
    return (hi.value<<32)|lo


def inventory(output):
    out=Path(output);out.mkdir(parents=True,exist_ok=True);dbpath=out/'inventory.sqlite'
    if dbpath.exists():raise RuntimeError('不覆盖已有深度盘点 '+str(dbpath))
    db=sqlite3.connect(dbpath)
    db.execute('PRAGMA journal_mode=OFF');db.execute('PRAGMA synchronous=OFF')
    db.execute('CREATE TABLE files(path TEXT PRIMARY KEY,root TEXT,batch TEXT,parent TEXT,name TEXT,ext TEXT,size INTEGER,allocated INTEGER,dev TEXT,ino TEXT,nlink INTEGER,mtime_ns INTEGER,attrs INTEGER,sha256 TEXT)')
    links=[];errors=[];known={};batch=[];count=0;started=time.time()
    for root in ROOTS:
        if not root.is_dir() or root.lstat().st_file_attributes&stat.FILE_ATTRIBUTE_REPARSE_POINT:raise RuntimeError('根缺失或为链接 '+str(root))
        stack=[root]
        while stack:
            folder=stack.pop()
            try:
                with os.scandir(folder) as entries:
                    for e in entries:
                        try:
                            p=Path(e.path);s=p.lstat()
                            if e.is_symlink() or stat.S_ISDIR(s.st_mode) and s.st_file_attributes&stat.FILE_ATTRIBUTE_REPARSE_POINT:
                                links.append({'path':str(p),'target':str(p.resolve())});continue
                            if stat.S_ISDIR(s.st_mode):stack.append(p);continue
                            if not stat.S_ISREG(s.st_mode):continue
                            key=(s.st_dev,s.st_ino)
                            if key not in known:known[key]=allocated(p)
                            rel=p.relative_to(root);top=str(root/rel.parts[0]) if len(rel.parts)>1 else str(root)
                            batch.append((str(p),str(root),top,str(p.parent),p.name,p.suffix.lower(),s.st_size,known[key],str(s.st_dev),str(s.st_ino),s.st_nlink,s.st_mtime_ns,s.st_file_attributes,None));count+=1
                            if len(batch)>=3000:
                                db.executemany('INSERT INTO files VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)',batch);db.commit();batch=[]
                            if count%20000==0:print('INVENTORY',count,'files',round(time.time()-started,1),'seconds',flush=True)
                        except OSError as ex:errors.append({'path':e.path,'error':str(ex)})
            except OSError as ex:errors.append({'path':str(folder),'error':str(ex)})
        print('ROOT_DONE',str(root),count,flush=True)
    if batch:db.executemany('INSERT INTO files VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)',batch)
    for name,columns in [('byobject','dev,ino'),('bybatch','batch'),('byext','ext')]:db.execute('CREATE INDEX '+name+' ON files('+columns+')')
    db.commit()
    rows=[dict(zip(['path','files','logical_bytes','newest_ns'],r)) for r in db.execute('SELECT batch,count(*),sum(size),max(mtime_ns) FROM files GROUP BY batch ORDER BY sum(size) DESC')]
    info={'at':dt.datetime.now().astimezone().isoformat(),'readonly':True,'roots':[str(r) for r in ROOTS],'files':count,'seconds':time.time()-started,'batches':rows,'links':links,'errors':errors,'free_GiB':{d:shutil.disk_usage(d+':/').free/2**30 for d in 'CDE'}}
    dump(out/'inventory_summary.json',info);db.close();print(json.dumps({'files':count,'seconds':info['seconds'],'errors':len(errors),'links':len(links)},ensure_ascii=False),flush=True)


def batch_scope(path):
    p=Path(path);root=next(r for r in ROOTS if p.is_relative_to(r));parts=p.relative_to(root).parts
    for i,part in enumerate(parts[:-1]):
        if part.lower() in {x.lower() for x in BOUNDARY} and i+1<len(parts)-1:
            return str(root.joinpath(*parts[:i+2]))
    # Never turn a global producer README into a whole-root hold.
    return str(p.parent) if len(parts)>=3 else None


def walk_dict(obj):
    if isinstance(obj,dict):
        yield obj
        for v in obj.values():yield from walk_dict(v)
    elif isinstance(obj,list):
        for v in obj:yield from walk_dict(v)


def fresh_hash(row):
    p=Path(row['path']);before=p.lstat()
    if (str(before.st_dev),str(before.st_ino),before.st_size,before.st_mtime_ns)!=(row['dev'],row['ino'],row['size'],row['mtime_ns']):raise RuntimeError('inventory changed '+str(p))
    h=digest(p);after=p.lstat()
    if (after.st_size,after.st_mtime_ns,after.st_ino)!=(before.st_size,before.st_mtime_ns,before.st_ino):raise RuntimeError('hash changed '+str(p))
    return h


def prepare(output):
    out=Path(output);db=sqlite3.connect(out/'inventory.sqlite');db.row_factory=sqlite3.Row
    rows=[dict(r) for r in db.execute('SELECT * FROM files')]
    snapshot=json.loads((out/'online_snapshot_receipt.json').read_text(encoding='utf-8'))
    if not snapshot['payload_equals_prior'] or snapshot['requests'][1]['sha256']!=EXPECTED:raise RuntimeError('现网已变，须重新绑定，不能复用历史索引')
    cur=json.loads((OLD/'current_published_index.json').read_text(encoding='utf-8'))
    binding=json.loads((OLD/'published_bindings.json').read_text(encoding='utf-8'))
    priorplan=json.loads((OLD/'classification_plan.json').read_text(encoding='utf-8'))
    protected={};scopes={};urls={};physical={};derived=[];json_errors=[];held_hashes=set()
    def keep(p,why):protected.setdefault(str(p),[]).append(why)
    for r in priorplan['raw_bound_files']+priorplan['current_final_paths']:
        keep(r['path'],'现网上线成品/绑定原帧（历史SHA绑定仍与现网一致）')
    for b in binding['bindings']:
        if b.get('zip'):keep(b['zip'],'现网绑定原帧ZIP')
        for m in b.get('retained_media',[]):keep(m['path'],'现网绑定保留媒体')
    for r in rows:
        p=Path(r['path']);ext=r['ext']
        if ext in TEXT or p.name.lower() in ['readme','license','notice'] or p.name.startswith('.'):keep(p,'代码/配置/日志/审批等证据链保留')
        elif ext in MEDIA:keep(p,'媒体及潜在原帧保留；不从后缀推定废弃')
        if '.git' in p.parts:keep(p,'Git元数据保留')
        if '_tools' in p.parts:keep(p,'既有集中工具保留')
        if time.time()-r['mtime_ns']/1e9<2*86400:keep(p,'近两天新写入保留')
        if HOLD.search(str(p)):
            scope=batch_scope(p)
            if scope:scopes.setdefault(scope,[]).append({'evidence':str(p),'reason':'1387/1336路径关联'})
            keep(p,'1387/1336关联文件')
    # Read source receipts and batch manifests; no text is modified.
    jsons=[r for r in rows if r['ext']=='.json' and r['size']<=16*2**20]
    for i,r in enumerate(jsons,1):
        p=Path(r['path'])
        try:
            raw=p.read_bytes()
            if re.search(rb'29201387|29201336',raw) or any(w.encode() in raw for w in ['天谕神坛','紫蚀魔堡']):
                scope=batch_scope(p)
                if scope:scopes.setdefault(scope,[]).append({'evidence':str(p),'reason':'manifest/请求内关联未完ID'})
            data=json.loads(raw.decode('utf-8-sig'))
            for obj in walk_dict(data):
                url=next((obj[k] for k in ['url','download_url','source_url','artifact_url'] if isinstance(obj.get(k),str) and obj[k].startswith(('https://','http://'))),None)
                value=next((obj[k].lower() for k in ['sha256','file_sha256','source_sha256'] if isinstance(obj.get(k),str) and re.fullmatch('[0-9a-fA-F]{64}',obj[k])),None)
                if url and value:urls.setdefault(value,[]).append({'url':url,'evidence':str(p),'historical_http':obj.get('http'),'type':'recorded exact SHA URL'})
                if isinstance(obj.get('physical_source'),dict) and obj.get('sha256') and obj.get('url'):
                    physical[obj['physical_source'].get('hash')]={'sha256':obj['sha256'],'url':obj['url'],'evidence':str(p)}
                if obj.get('source_sha256') and isinstance(obj.get('source_bundle'),dict):
                    derived.append({'output_sha256':obj['source_sha256'],'source_physical_hash':obj['source_bundle'].get('hash'),'evidence':str(p),'source_file':obj.get('source_file')})
        except (OSError,ValueError,TypeError) as ex:json_errors.append({'path':str(p),'error':str(ex)})
        if i%2000==0:print('RECEIPTS',i,'/',len(jsons),flush=True)
    for d in derived:
        src=physical.get(d['source_physical_hash'])
        if src:urls.setdefault(d['output_sha256'],[]).append({**src,'type':'re-extract logical Unity bundle from recorded physical package','derived_evidence':d['evidence'],'source_package_sha256':src['sha256'],'expected_output_sha256':d['output_sha256']})
    # Expand entire related batch directories; keep the exact evidence for review.
    scope_paths=sorted(scopes,key=len)
    scope_prefixes=tuple(os.path.normcase(p).rstrip('\\/')+'\\' for p in scope_paths)
    print('HOLD_EXPAND_BEGIN',len(scope_paths),'scopes',flush=True)
    dump(out/'source_scan_checkpoint.json',{'protected_paths':protected,'hold_scopes':scopes,'recorded_recovery':urls,'metadata_errors':json_errors})
    for r in rows:
        if scope_prefixes and os.path.normcase(r['path']).startswith(scope_prefixes):keep(r['path'],'1387/1336相关整批目录保留')
    print('HOLD_EXPAND_DONE',len(protected),'protected',flush=True)
    # Protect local hyperlinks from KB deliverables, not mere prose provenance paths.
    kb=Path(r'C:\ADHD_agent\KB\竞品节日限定知识库');kb_links=[]
    link_re=re.compile(r'(?:\]\(<?|(?:href|src)=["\'])(?:file:///)?([A-Za-z]:[/\\][^\n\r"\'<>)]{1,2000})')
    kb_read=0;kb_docs=0
    print('KB_LINK_SCAN_BEGIN',flush=True)
    for folder,dirs,files in os.walk(kb,followlinks=False):
        dirs[:]=[x for x in dirs if not (Path(folder)/x).lstat().st_file_attributes&stat.FILE_ATTRIBUTE_REPARSE_POINT]
        for name in files:
            p=Path(folder)/name
            if p.suffix.lower() not in {'.md','.html','.htm'}:continue
            try:
                with p.open('r',encoding='utf-8',errors='replace') as fh:
                    previous=''
                    while chunk:=fh.read(2*2**20):
                        kb_read+=len(chunk)
                        text=previous+chunk
                        for m in link_re.finditer(text):
                            target=m[1].strip().rstrip('>')
                            if any(target.lower().startswith(str(root).lower()) for root in ROOTS):
                                keep(target,'KB交付文档实际链接目标保留');kb_links.append({'document':str(p),'target':target})
                        previous=text[-4096:]
                kb_docs+=1
                if kb_docs%100==0:print('KB_LINK_DOCS',kb_docs,'MiB',round(kb_read/2**20,1),flush=True)
            except OSError as ex:json_errors.append({'path':str(p),'error':str(ex)})
    # All binaries may participate in a SHA-based recovery chain. Hash true objects once.
    objects=collections.defaultdict(list)
    for r in rows:objects[(r['dev'],r['ino'])].append(r)
    todo=[v[0] for v in objects.values() if any(x['ext'] not in TEXT|MEDIA for x in v) and not all(x.get('sha256') for x in v)]
    hash_errors=[];hashed=0;bytecount=0
    print('HASH_OBJECTS',len(todo),'GiB',round(sum(r['size'] for r in todo)/2**30,3),flush=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        for start in range(0,len(todo),500):
            fs={pool.submit(fresh_hash,r):r for r in todo[start:start+500]}
            for future in concurrent.futures.as_completed(fs):
                r=fs[future]
                try:
                    h=future.result();db.execute('UPDATE files SET sha256=? WHERE dev=? AND ino=?',(h,r['dev'],r['ino']));hashed+=1;bytecount+=r['size']
                except Exception as ex:hash_errors.append({'path':r['path'],'error':str(ex)})
            db.commit();print('HASHED',hashed,'GiB',round(bytecount/2**30,3),flush=True)
    dump(out/'protection_and_sources.json',{'at':dt.datetime.now().astimezone().isoformat(),'protected_paths':protected,'hold_scopes':scopes,'KB_hyperlinks':kb_links,'recorded_recovery':urls,'current_media_sha256':list(cur['media']),'metadata_errors':json_errors,'hash_errors':hash_errors,'fresh_hashed_objects':hashed,'fresh_hashed_bytes':bytecount})
    db.close();print('PREPARED',len(protected),'protected paths',len(scopes),'hold scopes',flush=True)


def analyze(output):
    out=Path(output)
    if not (out/'protection_and_sources.json').exists():prepare(output)
    build_plan(output)


def build_plan(output):
    out=Path(output);db=sqlite3.connect(out/'inventory.sqlite');db.row_factory=sqlite3.Row
    rows=[dict(r) for r in db.execute('SELECT * FROM files')];db.close()
    prepared=json.loads((out/'protection_and_sources.json').read_text(encoding='utf-8'))
    urls=prepared['recorded_recovery']
    bypath={r['path']:r for r in rows};byhash=collections.defaultdict(list);objects=collections.defaultdict(list)
    actual_names={os.path.normcase(os.path.normpath(r['path'])):r['path'] for r in rows}
    protected={}
    for p,reasons in prepared['protected_paths'].items():
        normalized=os.path.normcase(os.path.normpath(urllib.parse.unquote(p)))
        actual=actual_names.get(normalized,p)
        protected.setdefault(actual,[]).extend(reasons)
    # Keep existing frame archives in place, including the source references in
    # current detail metadata that are not covered by the older receipt index.
    current=json.loads((OLD/'current_published_index.json').read_text(encoding='utf-8'))
    for ref in current['source_paths']:
        if Path(ref['path']).suffix.lower()=='.zip' or Path(ref['path']).suffix.lower() in MEDIA:
            actual=actual_names.get(os.path.normcase(os.path.normpath(ref['path'])))
            if actual:protected.setdefault(actual,[]).append('当前交付metadata引用的媒体/原帧ZIP原位保留')
    raw_archive=re.compile(r'(?i)(native.*frames?|original.*frames?|原.*(?:png|帧)|frames?\.zip)')
    for r in rows:
        if r['ext']=='.zip' and raw_archive.search(r['path']):
            protected.setdefault(r['path'],[]).append('原帧ZIP原位保留，避免误当下载包迁移')
    pending_original_sha=set();pending_original_names=set()
    for name in ['29201387','29201336']:
        p=Path(r'E:\CompetitorRender\SSCity_01a1f316_20261120\批量303\其余219原根')/(name+'.json')
        if p.is_file():
            obj=json.loads(p.read_text(encoding='utf-8-sig'));b=obj.get('source_bundle',{})
            if obj.get('source_sha256'):pending_original_sha.add(obj['source_sha256'])
            pending_original_names.update(str(x) for x in [b.get('id'),b.get('hash')] if x is not None)
    for r in rows:
        if r['sha256'] in pending_original_sha or r['name'].split('.')[0] in pending_original_names:
            protected.setdefault(r['path'],[]).append('1387/1336原始束同内容/物理源包副本保留')
    # A pending batch can reference shared inputs outside its directory. Protect
    # those exact source paths too, so its retained manifest remains usable.
    dependency_holds=[]
    for p,reasons in list(protected.items()):
        if p not in bypath or Path(p).suffix.lower()!='.json' or not any('1387/1336' in x for x in reasons):continue
        if bypath[p]['size']>16*2**20:continue
        try:
            data=json.loads(Path(p).read_text(encoding='utf-8-sig'))
            for obj in walk_dict(data):
                for value in obj.values():
                    if not isinstance(value,str):continue
                    if re.match(r'^[DE]:[/\\]',value):candidate=os.path.normpath(value)
                    elif ('_immutable' in value or value.startswith('../')) and not value.startswith('http'):candidate=os.path.normpath(str(Path(p).parent/value))
                    else:continue
                    if candidate in bypath:
                        protected.setdefault(candidate,[]).append('未完1387/1336批次引用的外部依赖保留')
                        dependency_holds.append({'source_manifest':p,'path':candidate})
        except (OSError,ValueError):continue
    for r in rows:
        objects[(r['dev'],r['ino'])].append(r)
        if r['sha256']:byhash[r['sha256']].append(r)
    errors=[];stages={};mappings=[];stage_objects=set();copy_hashes={};copy_cost=0
    central=Path(r'E:\CompetitorRender\_tools')

    def stage(source,destination,category):
        nonlocal copy_cost
        p=Path(source);r=bypath.get(str(p))
        if not r:raise RuntimeError('stage source outside fresh inventory '+str(p))
        h=r['sha256'] or fresh_hash(r);r['sha256']=h
        dest=str(destination)
        if dest in stages:
            if stages[dest]['sha256']!=h:raise RuntimeError('central destination collision '+dest)
            return stages[dest]
        # Preserve held source object metadata: copy rather than linking it.
        if h in copy_hashes:
            method='hardlink_staged';keeper=copy_hashes[h]
        elif p.drive.upper()=='E:' and str(p) not in protected:
            method='hardlink_source';keeper=str(p);stage_objects.add((r['dev'],r['ino']))
        else:
            method='copy_source';keeper=str(p);copy_cost+=r['allocated']
        item={'source':str(p),'path':dest,'sha256':h,'bytes':r['size'],'allocated':r['allocated'],'source_object':[r['dev'],r['ino']],
              'source_mtime_ns':r['mtime_ns'],'method':method,'keeper':keeper,'category':category}
        stages[dest]=item;copy_hashes.setdefault(h,dest);return item

    def preferred(group):
        return sorted(group,key=lambda r:(r['path'] in protected,not r['path'].startswith('E:'),len(r['path'])))[0]

    # Standalone ffmpeg/ffprobe binaries: one content version, mapped from every old path.
    tools=collections.defaultdict(list)
    for r in rows:
        if r['ext']=='.exe' and r['sha256']:tools[(r['name'].lower(),r['sha256'])].append(r)
    tool_recipes={};sdk_scopes={}
    for (name,h),group in tools.items():
        source=preferred(group)
        if name in {'ffmpeg.exe','ffprobe.exe'}:
            item=stage(source['path'],central/(Path(name).stem+'_'+h[:8])/name,'standalone tool')
            for r in group:
                tool_recipes[r['path']]={'method':'集中工具重获','keeper':item['path'],'sha256':h}
                mappings.append({'old_path':r['path'],'shared_path':item['path'],'sha256':h,'tool':name})
        else:
            # The SDK compiler executables are not standalone. Preserve the whole
            # nearest package closure, then map duplicates by exact content SHA.
            p=Path(source['path']);scope=None
            for parent in p.parents:
                if not any(parent.is_relative_to(root) for root in ROOTS):break
                if (parent/'package.json').is_file():scope=parent;break
            if scope is None:
                for r in group:protected.setdefault(r['path'],[]).append('非独立工具，运行依赖未闭合，暂保留')
                continue
            sdk_scopes[str(scope)]=scope
    for scope in sdk_scopes.values():
        package_hash=digest(scope/'package.json');destroot=central/(scope.name+'_'+package_hash[:8])
        scope_prefix=os.path.normcase(str(scope)).rstrip('\\/')+'\\'
        members=[r for r in rows if os.path.normcase(r['path']).startswith(scope_prefix)]
        for r in members:
            item=stage(r['path'],destroot/Path(r['path']).relative_to(scope),'SDK tool closure')
            for alias in byhash.get(item['sha256'],[]):
                tool_recipes.setdefault(alias['path'],{'method':'集中SDK运行闭包重获','keeper':item['path'],'sha256':item['sha256']})
                if alias['ext']=='.exe':mappings.append({'old_path':alias['path'],'shared_path':item['path'],'sha256':item['sha256'],'tool':alias['name']})

    # Exact external copies from the already audited source cache are valid
    # recovery sources only after a new SHA check; no external file is changed.
    external={};external_checks={}
    current=json.loads((OLD/'current_published_index.json').read_text(encoding='utf-8'))
    outside_candidates=collections.defaultdict(list)
    for x in current['source_paths']:
        h=x.get('sha256');p=Path(x['path'])
        if h in byhash and not any(p.is_relative_to(root) for root in ROOTS):outside_candidates[h].append(str(p))
    prior_dupes=json.loads((OLD/'duplicate_packages_tools.json').read_text(encoding='utf-8'))
    for group in prior_dupes['duplicate_groups']:
        h=group['sha256']
        if h not in byhash:continue
        for obj in group['objects']:
            outside_candidates[h].extend(p for p in obj['paths'] if not any(Path(p).is_relative_to(root) for root in ROOTS))
    for h,paths in outside_candidates.items():
        for p in sorted(set(paths)):
            q=Path(p)
            try:
                if not q.is_file() or q.lstat().st_file_attributes&stat.FILE_ATTRIBUTE_REPARSE_POINT:continue
                before=q.stat()
                if before.st_size!=byhash[h][0]['size']:continue
                checked=digest(q);after=q.stat()
                if checked==h and (before.st_size,before.st_mtime_ns)==(after.st_size,after.st_mtime_ns):
                    external[h]={'method':'已保留源缓存逐SHA复制','keeper':p,'sha256':h,'source_package_sha256':h}
                    external_checks[p]={'sha256':h,'bytes':after.st_size,'mtime_ns':after.st_mtime_ns};break
            except OSError:continue
    print('EXTERNAL_VERIFIED',len(external),'tool stages',len(stages),flush=True)

    # Record PyPI artifact URLs only if PyPI advertises the exact wheel SHA.
    pypi_cache={}
    for h,group in byhash.items():
        wheel=next((r for r in group if r['ext']=='.whl'),None)
        if not wheel:continue
        parts=wheel['name'].split('-')
        if len(parts)<5:continue
        package,version=parts[:2];key=(package,version)
        try:
            if key not in pypi_cache:
                with urllib.request.urlopen('https://pypi.org/pypi/'+package+'/'+version+'/json',timeout=20) as response:pypi_cache[key]=json.load(response)
            for item in pypi_cache[key].get('urls',[]):
                if item.get('filename')==wheel['name'] and item.get('digests',{}).get('sha256')==h:
                    urls.setdefault(h,[]).append({'url':item['url'],'package':package,'version':version,'type':'PyPI exact wheel SHA verified'})
        except Exception as ex:errors.append({'phase':'PyPI optional source lookup','package':package,'version':version,'error':str(ex)})

    packages={};package_rows=[]
    for h,group in byhash.items():
        pack=next((r for r in group if r['ext'] in PACK),None)
        if not pack:continue
        if h in external:packages[h]=external[h];continue
        if urls.get(h):
            packages[h]={'method':'记录URL与SHA重下载','sources':urls[h],'sha256':h,'source_package_sha256':h};continue
        kept=next((r for r in group if r['path'] in protected),None)
        if kept:
            packages[h]={'method':'保留原帧/未完批次内相同包逐SHA复制','keeper':kept['path'],'sha256':h,'source_package_sha256':h}
        else:
            source=preferred([r for r in group if r['ext'] in PACK]);dest=central/'_packages'/(Path(source['name']).stem+'_'+h[:8])/source['name']
            item=stage(source['path'],dest,'local package fallback')
            packages[h]={'method':'无可靠下载URL，自编/未知包保留一份后重获','keeper':item['path'],'sha256':h,'source_package_sha256':h}
        package_rows.append((pack,packages[h]))

    # A retained source archive can reconstruct unpacked members exactly.
    members={};sizes={r['size'] for r in rows if r['sha256'] and r['path'] not in protected and r['ext'] not in PACK|{'.exe'}}
    archive_errors=[]
    for i,(r,recipe) in enumerate(package_rows,1):
        p=Path(r['path']);container_sha=r['sha256']
        try:
            if zipfile.is_zipfile(p):
                with zipfile.ZipFile(p) as archive:
                    for entry in archive.infolist():
                        if entry.is_dir() or entry.file_size not in sizes or Path(entry.filename).suffix.lower() in TEXT|MEDIA:continue
                        with archive.open(entry) as f:h=hashlib.file_digest(f,'sha256').hexdigest()
                        if h in byhash:members.setdefault(h,{'method':'从保留源包按成员路径重新解包','source_package_sha256':container_sha,'source_package':recipe,'member':entry.filename,'sha256':h})
            elif p.suffix.lower() in {'.gz','.tar'} and tarfile.is_tarfile(p):
                with tarfile.open(p,'r:*') as archive:
                    for entry in archive:
                        if not entry.isfile() or entry.size not in sizes or Path(entry.name).suffix.lower() in TEXT|MEDIA:continue
                        with archive.extractfile(entry) as f:h=hashlib.file_digest(f,'sha256').hexdigest()
                        if h in byhash:members.setdefault(h,{'method':'从保留tar源包按成员路径重新解包','source_package_sha256':container_sha,'source_package':recipe,'member':entry.name,'sha256':h})
        except (OSError,ValueError,zipfile.BadZipFile,tarfile.TarError) as ex:archive_errors.append({'path':str(p),'error':str(ex)})
        if i%20==0:print('ARCHIVES_INDEXED',i,'/',len(package_rows),'recoverable member SHA',len(members),flush=True)

    # Recovery via an untouched object inside the cleanup roots is also valid.
    kept_hash={}
    for h,group in byhash.items():
        for r in group:
            if r['path'] in protected:
                kept_hash[h]={'method':'保留文件同SHA重获','keeper':r['path'],'sha256':h};break
    stage_byhash={s['sha256']:s for s in stages.values()}
    candidates=[];deferred=[]
    for r in rows:
        p=r['path'];h=r['sha256']
        if p in protected:continue
        if not h:
            deferred.append({'path':p,'bytes':r['size'],'reason':'本轮未取得新鲜SHA'});continue
        recipe=None;category=None
        if p in tool_recipes:recipe=tool_recipes[p];category='重复工具/SDK副本'
        elif h in packages:recipe=packages[h];category='APK/whl/下载或源包副本'
        elif h in stage_byhash:recipe={'method':'集中保留副本逐SHA重获','keeper':stage_byhash[h]['path'],'sha256':h};category='输入/依赖重复副本'
        elif h in external:recipe=external[h];category='已有源缓存的解包原料/输入'
        elif h in members:recipe=members[h];category='可从保留源包重解的输入'
        elif h in kept_hash:recipe=kept_hash[h];category='已有保留副本的重复输入'
        elif urls.get(h):recipe={'method':'按记录URL重下物理包或按源包SHA重解','sources':urls[h],'sha256':h,'source_package_sha256':urls[h][0].get('source_package_sha256',h)};category='有来源凭据的解包原料/输入'
        elif any(part.lower() in {'library','temp','.gradle','obj','_pip_temp'} for part in Path(p).parts):
            recipe={'method':'源代码/工程配置保留后重新构建缓存','sha256':h,'exact_cache_bytes_rebuild_guaranteed':False};category='失败/临时构建缓存'
        if recipe:
            candidates.append({'path':p,'category':category,'bytes':r['size'],'allocated':r['allocated'],'object':[r['dev'],r['ino']],'nlink':r['nlink'],'mtime_ns':r['mtime_ns'],'sha256':h,'batch':r['batch'],'action':'delete_file','recovery':recipe,'unique_object_reclaim_bytes':0})
        else:deferred.append({'path':p,'bytes':r['size'],'sha256':h,'reason':'重获链未闭合，保留供leader裁定，不计收益'})
    selected={c['path']:c for c in candidates};gross=collections.Counter();attributed=set();outside_retained=0
    for key,aliases in objects.items():
        hit=[r for r in aliases if r['path'] in selected]
        if not hit:continue
        if len(hit)==max(r['nlink'] for r in aliases) and key not in stage_objects:
            owner=selected[sorted(r['path'] for r in hit)[0]];owner['unique_object_reclaim_bytes']=aliases[0]['allocated'];gross[owner['path'][0]]+=aliases[0]['allocated'];attributed.add(key)
        else:outside_retained+=1
    totals={d:{'gross_reclaim_bytes':gross[d],'new_canonical_copy_bytes':copy_cost if d=='E' else 0,'net_estimate_bytes':gross[d]-(copy_cost if d=='E' else 0)} for d in 'DE'}
    batches=collections.defaultdict(lambda:collections.Counter())
    for r in rows:batches[r['batch']]['before_logical_bytes']+=r['size']
    for c in candidates:
        b=batches[c['batch']];b['candidate_paths']+=1;b['delete_logical_bytes']+=c['bytes'];b['unique_reclaim_bytes']+=c['unique_object_reclaim_bytes']
    for r in rows:
        if r['path'] in protected:batches[r['batch']]['protected_logical_bytes']+=r['size']
    frozen={'schema':'competitor_deep_review_v1','at':dt.datetime.now().astimezone().isoformat(),'status':'review_only_wait_leader_and_final_user_approval','authority':None,
            'roots':[str(r) for r in ROOTS],'online_manifest_url':SITE+'media-manifest.json','online_manifest_sha256':EXPECTED,'online_snapshot_receipt':str(out/'online_snapshot_receipt.json'),
            'candidates':candidates,'stage_before_delete':list(stages.values()),'tool_mappings':mappings,'protected_paths':protected,'hold_scopes':prepared['hold_scopes'],
            'deferred':deferred,'totals_by_drive':totals,'new_canonical_stage_copy_bytes':copy_cost,'objects_retained_by_other_links_or_canonical':outside_retained,
            'batch_summary':[{'batch':p,**dict(v)} for p,v in sorted(batches.items(),key=lambda kv:-kv[1]['unique_reclaim_bytes'])],
            'source_verification':{'fresh_hashed_objects':prepared['fresh_hashed_objects'],'fresh_hashed_bytes':prepared['fresh_hashed_bytes'],'external_sources':external_checks,'recorded_source_count':len(urls),'archive_member_recipes':len(members),
                                   'optional_lookup_errors':errors,'archive_index_errors':archive_errors,'metadata_errors':prepared['metadata_errors'],'hash_errors':prepared['hash_errors']},
            'actual_deleted_bytes':0,'actual_staged_bytes':0,'free_GiB':{d:shutil.disk_usage(d+':/').free/2**30 for d in 'CDE'}}
    dump(out/'deep_review_frozen.json',frozen)
    dump(out/'pending_dependency_holds.json',dependency_holds)
    dump(out/'package_source_lookups.json',{k[0]+'=='+k[1]:v for k,v in pypi_cache.items()})
    (out/'deep_review_frozen.sha256').write_text(digest(out/'deep_review_frozen.json')+'\n',encoding='ascii')
    dump(out/'build_summary.json',{'at':frozen['at'],'candidates':len(candidates),'stages':len(stages),'mappings':len(mappings),'deferred':len(deferred),'totals':totals,'sha256':digest(out/'deep_review_frozen.json')})
    print(json.dumps({'candidates':len(candidates),'stages':len(stages),'totals':totals,'deferred':len(deferred),'frozen':str(out/'deep_review_frozen.json')},ensure_ascii=False),flush=True)


def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--phase',choices=['inventory','analyze'],required=True);ap.add_argument('--output',required=True);a=ap.parse_args()
    if a.phase=='inventory':inventory(a.output)
    else:analyze(a.output)


if __name__=='__main__':main()
