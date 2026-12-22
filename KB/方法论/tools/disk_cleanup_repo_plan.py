"""Explicitly approved repository cleanup, called only by disk_cleanup.py.

Freeze original exact metadata intersection, then bind execution to a manifest
hash. Does not change default cleanup rules or permit whole-repository deletion.
"""
import collections
import copy
import ctypes
import ctypes.wintypes as win
import datetime as dt
import hashlib
import json
import msvcrt
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import types


def sha(path):
    with open(path, 'rb') as f:return hashlib.file_digest(f, 'sha256').hexdigest()


def save(path, data):
    Path(path).write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')


def fingerprint(path, exclusive=False):
    p=Path(path);before=p.lstat()
    if not stat.S_ISREG(before.st_mode) or before.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT:
        raise RuntimeError('不是普通非链接文件 '+str(p))
    if exclusive:
        kernel=ctypes.WinDLL('kernel32',use_last_error=True)
        create=kernel.CreateFileW
        create.argtypes=[win.LPCWSTR,win.DWORD,win.DWORD,win.LPVOID,win.DWORD,win.DWORD,win.HANDLE]
        create.restype=win.HANDLE
        handle=create(str(p),0x80000000,0,None,3,0x80,None)
        if handle==ctypes.c_void_p(-1).value:raise ctypes.WinError(ctypes.get_last_error())
        fd=msvcrt.open_osfhandle(handle,os.O_RDONLY|os.O_BINARY)
        with os.fdopen(fd,'rb') as f:digest=hashlib.file_digest(f,'sha256').hexdigest()
    else:digest=sha(p)
    after=p.lstat()
    if (before.st_size,before.st_mtime_ns,before.st_ino)!=(after.st_size,after.st_mtime_ns,after.st_ino):
        raise RuntimeError('读取时文件变化 '+str(p))
    return {'path':str(p),'size':after.st_size,'mtime_ns':after.st_mtime_ns,'ino':after.st_ino,'sha256':digest}


def tree_files(root):
    result={};stack=[Path(root)]
    while stack:
        p=stack.pop();s=p.lstat()
        if s.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT:raise RuntimeError('含链接，保留 '+str(p))
        if stat.S_ISDIR(s.st_mode):
            with os.scandir(p) as entries:stack.extend(Path(e.path) for e in entries)
        elif stat.S_ISREG(s.st_mode):result[str(p)]=s
        else:raise RuntimeError('含非普通文件 '+str(p))
    return result


def allowed_root(repo, path):
    rel=Path(path).relative_to(repo).as_posix()
    if any(rel==p or rel.startswith(p+'/') for p in ('client/Library','client/Temp','client/Logs','client/UserSettings',
            'server/GameServer/bin','server/MapServer/bin','server/CenterServer/bin')):return False
    return (rel=='client/obj' or '__pycache__' in Path(rel).parts or
            rel in ('server/Tests/bin','server/AllBuild/bin') or
            bool(re.fullmatch(r'server/Tools/[^/]+/bin',rel)) or
            bool(re.fullmatch(r'server/(?:[^/]+/)*obj',rel)))


def assert_contained(repo, path):
    p=Path(path)
    if not p.resolve(strict=True).is_relative_to(repo):raise RuntimeError('解析路径越过主仓')
    for parent in [p,*p.parents]:
        if parent==repo:break
        if parent.lstat().st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT:
            raise RuntimeError('路径或祖先是junction/symlink '+str(parent))


def runtime_snapshot(repo):
    rows=[]
    for host in ['GameServer','MapServer','CenterServer']:
        root=repo/'server'/host/'bin/Debug/net8.0';stack=[root]
        while stack:
            p=stack.pop();st=p.lstat()
            if st.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT:
                rows.append({'path':str(p),'link_target':str(p.resolve()),'attributes':st.st_file_attributes});continue
            if p.is_dir():
                if p.name.lower()=='logs':continue
                with os.scandir(p) as entries:stack.extend(Path(e.path) for e in entries)
            elif p.suffix.lower() in {'.exe','.dll','.json','.config','.cfg','.xml','.yaml','.yml'}:
                rows.append(fingerprint(p))
    return sorted(rows,key=lambda r:r['path'])


def process_rows():
    code='Get-CimInstance Win32_Process | Select-Object ProcessId,ExecutablePath,CommandLine | ConvertTo-Json -Compress'
    p=subprocess.run(['pwsh','-NoProfile','-Command',code],capture_output=True,encoding='utf-8',errors='replace',timeout=30,
                     creationflags=subprocess.CREATE_NO_WINDOW)
    if p.returncode:raise RuntimeError('进程清单读取失败 '+p.stderr[:200])
    rows=json.loads(p.stdout) if p.stdout.strip() else []
    return rows if isinstance(rows,list) else [rows]


def process_conflicts(path, rows):
    needle=str(Path(path)).replace('/','\\').lower()
    return [r['ProcessId'] for r in rows if r['ProcessId']!=os.getpid() and
            needle in ((r.get('ExecutablePath') or '')+' '+(r.get('CommandLine') or '')).replace('/','\\').lower()]


def snapshot(repo, baseline, engine):
    commands={}
    for args in [('branch','--show-current'),('rev-parse','HEAD'),('status','--porcelain=v1','-z','--untracked-files=all'),('show-ref',)]:
        rc,out,err=engine.git(repo,*args)
        if rc:raise RuntimeError('Git只读核查失败 '+str(args)+' '+err[:200])
        commands[' '.join(args)]=out
    files=[]
    for row in commands['status --porcelain=v1 -z --untracked-files=all'].split('\0'):
        if row:
            if row[:2] not in (' M','??'):raise RuntimeError('出现未审查的索引/重命名状态 '+row[:120])
            files.append({'status':row[:2],**fingerprint(repo/row[3:])})
    old=baseline['commands']
    for key in ['branch --show-current','rev-parse HEAD','status --porcelain=v1 -z --untracked-files=all']:
        if commands[key]!=old[key]:raise RuntimeError('与原方案Git基线不符 '+key)
    old_sha={str(repo/r['path']):r['before_sha256'] for r in baseline['tracked_dirty_files']}
    if any(r['sha256']!=old_sha[r['path']] for r in files if r['path'] in old_sha):raise RuntimeError('原方案保护文件SHA变化，停止')
    return {'commands':commands,'files':files}


def owner_update(ownerfile, session, output, state):
    p=Path(ownerfile);raw=p.read_bytes();data=json.loads(raw.decode('utf-8-sig'))
    if data.get('current_owner') not in ('leader',session):raise RuntimeError('共享Unity已有其他owner '+str(data.get('current_owner')))
    entry={'at':dt.datetime.now().astimezone().isoformat(),'session':session,'state':state,'evidence':str(output),
           'scope':'仅已批准仓内编译产物/95旧轮转日志/prune-packed；不操作Unity或源码'}
    data.setdefault('disk_cleanup_history',[]).append(entry);data['disk_cleanup_execution']=entry
    data['at']=entry['at'];data['state']=state;data['current_owner']=session if state=='主仓精简执行中' else 'leader';data['handoff_to']='leader'
    if p.read_bytes()!=raw:raise RuntimeError('owner并发写入，停止更新')
    temp=p.with_name(p.name+'.'+session+'.tmp');save(temp,data);os.replace(temp,p)


def run_command(a, rules, engine):
    output=Path(a.output);output.mkdir(parents=True,exist_ok=True)
    plan_path=Path(a.plan);meta_path=Path(a.metadata);base_path=Path(a.baseline)
    plan=json.loads(plan_path.read_text(encoding='utf-8'));meta=json.loads(meta_path.read_text(encoding='utf-8'))
    baseline=json.loads(base_path.read_text(encoding='utf-8'));repo=Path(plan['scope']).resolve(strict=True)
    if repo!=Path('C:/x3-project') or not a.authority.strip():raise RuntimeError('仅支持已批准共享主仓清单')
    roots=[str(Path(r['path'])) for r in plan['candidate_roots']];logs=[r['path'] for r in plan['optional_logs']]
    if len(set(roots))!=len(roots) or any(not allowed_root(repo,p) for p in roots):raise RuntimeError('目录白名单形状不符')
    if any(not re.fullmatch(r'server/(?:GameServer|MapServer|CenterServer)/bin/Debug/net8\.0/logs/[^/]+\.20\d{6}(?:\.\d+)?\.log',Path(p).relative_to(repo).as_posix()) for p in logs):raise RuntimeError('日志路径形状不符')
    inputs={str(p):sha(p) for p in [plan_path,meta_path,base_path]}
    manifest_path=output/'execution_manifest.json'
    if not a.execute:
        if manifest_path.exists():raise RuntimeError('不覆盖已冻结执行清单')
        snap=snapshot(repo,baseline,engine);save(output/'protected_before_freeze.json',snap)
        processes=process_rows();expected={r['path']:r for r in meta['candidate_file_metadata']};ready=[];skipped=[]
        for kind,paths in [('directory',roots),('log',logs)]:
            for path in paths:
                try:
                    if process_conflicts(path,processes):raise RuntimeError('进程命令行占用')
                    rc,tracked,err=engine.git(repo,'ls-files','-z','--',Path(path).relative_to(repo).as_posix())
                    if rc or tracked:raise RuntimeError('git ls-files非空或失败')
                    actual=tree_files(path) if kind=='directory' else {path:Path(path).lstat()}
                    old={p:r for p,r in expected.items() if Path(p).is_relative_to(Path(path))} if kind=='directory' else {path:next(r for r in plan['optional_logs'] if r['path']==path)}
                    if set(actual)!=set(old):raise RuntimeError('原方案文件集合变化')
                    for p,s in actual.items():
                        r=old[p]
                        if (s.st_size,s.st_mtime_ns)!=(r.get('size',r.get('bytes')),r['mtime_ns']):raise RuntimeError('原冻结大小/mtime不符 '+p)
                        if 'ino' in r and s.st_ino!=r['ino']:raise RuntimeError('原文件身份变化 '+p)
                    frozen=[fingerprint(p,True) for p in sorted(actual)]
                    ready.append({'kind':kind,'path':path,'files':frozen,'bytes':sum(r['size'] for r in frozen)})
                    print('FROZEN',kind,path,len(frozen),flush=True)
                except Exception as ex:skipped.append({'kind':kind,'path':path,'reason':str(ex)})
        manifest={'at':dt.datetime.now().astimezone().isoformat(),'authority':a.authority,'session':a.session,'inputs':inputs,'repo':str(repo),'owner_file':a.owner_file,
                  'historical_sha_note':'原方案无候选SHA；先按原大小/mtime/文件身份过滤，当前独占读取SHA冻结，执行前再核。','ready':ready,'skipped':skipped,'snapshot':snap}
        save(manifest_path,manifest);print(json.dumps({'manifest':str(manifest_path),'sha256':sha(manifest_path),'ready':len(ready),'skipped':skipped},ensure_ascii=False),flush=True)
        return
    if not a.manifest_sha256 or sha(manifest_path)!=a.manifest_sha256:raise RuntimeError('执行manifest SHA不符')
    manifest=json.loads(manifest_path.read_text(encoding='utf-8'))
    if manifest['inputs']!=inputs or manifest['session']!=a.session or manifest['authority']!=a.authority or manifest['owner_file']!=a.owner_file:raise RuntimeError('批准/输入/owner绑定不符')
    if dt.datetime.now().astimezone()-dt.datetime.fromisoformat(manifest['at'])>dt.timedelta(hours=2):raise RuntimeError('执行清单超过2小时，须重新复核')
    if snapshot(repo,baseline,engine)!=manifest['snapshot']:raise RuntimeError('冻结后保护状态变化')
    receipt={'started':dt.datetime.now().astimezone().isoformat(),'manifest_sha256':a.manifest_sha256,'authority':a.authority,'free_before_GiB':{d:shutil.disk_usage(d+':/').free/2**30 for d in 'CDE'},'done':[],'skipped':list(manifest['skipped']),'prune_packed':{},'log':[]}
    receipt_path=output/'receipt.json';save(receipt_path,receipt)
    save(output/'owner_before.json',json.loads(Path(a.owner_file).read_text(encoding='utf-8-sig')))
    owner_update(a.owner_file,a.session,output,'主仓精简执行中')
    try:
        runtime_before=runtime_snapshot(repo);save(output/'runtime_protected_before.json',runtime_before)
        processes=process_rows()
        for row in manifest['ready']:
            try:
                owner=json.loads(Path(a.owner_file).read_text(encoding='utf-8-sig'))
                if owner.get('current_owner')!=a.session:raise RuntimeError('保护状态变化：owner已转交，停止剩余项')
                path=row['path']
                assert_contained(repo,path)
                if process_conflicts(path,processes):raise RuntimeError('进程命令行占用')
                rc,tracked,err=engine.git(repo,'ls-files','-z','--',Path(path).relative_to(repo).as_posix())
                if rc or tracked:raise RuntimeError('执行前git ls-files非空或失败')
                actual=tree_files(path) if row['kind']=='directory' else {path:Path(path).lstat()}
                if set(actual)!={r['path'] for r in row['files']}:raise RuntimeError('冻结后文件集合变化')
                for f in row['files']:
                    if fingerprint(f['path'],True)!=f:raise RuntimeError('执行前SHA/大小/身份变化 '+f['path'])
                # The explicit authority is a per-path exception to the repo-root
                # global keep. No default rules or persistent protection change.
                scoped=types.SimpleNamespace(DELETE_ALLOWED_ROOTS=[path],PROTECT=copy.deepcopy(rules.PROTECT))
                scoped.PROTECT['never_touch']=[p for p in scoped.PROTECT['never_touch'] if engine.norm(p)!=engine.norm(repo)]
                engine.safe_delete(path,scoped,receipt['log'])
                receipt['done'].append({'path':path,'kind':row['kind'],'bytes':row['bytes'],'files':len(row['files'])})
                print('DELETED',row['kind'],path,flush=True)
            except Exception as ex:
                receipt['skipped'].append({'path':row['path'],'reason':str(ex)})
                if '保护状态变化' in str(ex):break
            finally:save(receipt_path,receipt)
        rc,preview,err=engine.git(repo,'prune-packed','-n')
        original=Path(meta_path.parent/'prune_packed_dryrun.txt').read_text(encoding='utf-8')
        if rc or set(preview.splitlines())!=set(original.splitlines()):
            receipt['prune_packed']={'result':'skipped','reason':'当前dry-run与原冻结集合不符'}
        elif snapshot(repo,baseline,engine)!=manifest['snapshot']:
            receipt['prune_packed']={'result':'skipped','reason':'保护状态变化'}
        else:
            rc,out,err=engine.git(repo,'prune-packed')
            remaining=[r['path'] for r in meta['prune_packed_objects'] if Path(r['path']).exists()]
            receipt['prune_packed']={'result':'done' if rc==0 and not remaining else 'failed','exit':rc,'stderr':err,'remaining':remaining,
                                    'removed_bytes':sum(r['bytes'] for r in meta['prune_packed_objects'] if not Path(r['path']).exists()),'objects':len(meta['prune_packed_objects'])-len(remaining)}
        after=snapshot(repo,baseline,engine);save(output/'protected_after.json',after)
        receipt['protected_snapshot_unchanged']=after==manifest['snapshot']
        runtime_after=runtime_snapshot(repo);save(output/'runtime_protected_after.json',runtime_after)
        receipt['runtime_program_config_unchanged']=runtime_after==runtime_before
    except Exception as ex:receipt['fatal_error']=str(ex)
    finally:
        receipt['ended']=dt.datetime.now().astimezone().isoformat();receipt['free_after_GiB']={d:shutil.disk_usage(d+':/').free/2**30 for d in 'CDE'}
        receipt['deleted_logical_bytes']=sum(r['bytes'] for r in receipt['done'])+receipt['prune_packed'].get('removed_bytes',0)
        save(receipt_path,receipt)
        owner_update(a.owner_file,a.session,output,'主仓精简完成_交回leader' if receipt.get('protected_snapshot_unchanged') else '主仓精简需复核_交回leader')
        print(json.dumps({k:v for k,v in receipt.items() if k not in ['log','done']},ensure_ascii=False),flush=True)
