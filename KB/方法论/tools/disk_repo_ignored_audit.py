"""Read-only size classification of a captured porcelain-v1 -z ignored status.

Never invokes clean/delete/move or writes the repository. Ignored is not a
deletion permission: source links, settings, active runtimes and Unity caches
remain explicit keep rows. Sizes are logical and directory links are skipped.
"""
import argparse
import collections
import ctypes
import ctypes.wintypes as win
import datetime as dt
import json
import os
from pathlib import Path
import re
import stat
import time


def inspect_rotated_logs(directories, cutoff=None):
    """Metadata plus brief read-only exclusive-open probe; never removes logs.

    The caller must obtain separate approval if a directory is a protected live
    runtime. A successful probe is only a point-in-time observation.
    """
    cutoff = cutoff or dt.datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    kernel = ctypes.WinDLL('kernel32', use_last_error=True)
    create = kernel.CreateFileW
    create.argtypes = [win.LPCWSTR, win.DWORD, win.DWORD, win.LPVOID, win.DWORD, win.DWORD, win.HANDLE]
    create.restype = win.HANDLE
    kernel.CloseHandle.argtypes = [win.HANDLE]
    rows = []
    for directory in map(Path, directories):
        if not directory.is_dir():continue
        for p in directory.iterdir():
            s = p.lstat()
            if not stat.S_ISREG(s.st_mode) or s.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT:continue
            match = re.search(r'\.(20\d{6})(?:\.\d+)?\.log$', p.name)
            old = bool(match and match[1] < cutoff.strftime('%Y%m%d') and s.st_mtime < cutoff.timestamp())
            row = {'path':str(p), 'bytes':s.st_size, 'mtime_ns':s.st_mtime_ns,
                   'historical_rotated':old, 'approved':False, 'exclusive_read_probe':None}
            if old:
                handle = create(str(p), 0x80000000, 0, None, 3, 0x80, None)
                if handle == ctypes.c_void_p(-1).value:
                    row['exclusive_read_probe'] = 'blocked'
                    row['winerror'] = ctypes.get_last_error()
                else:
                    kernel.CloseHandle(handle)
                    row['exclusive_read_probe'] = 'PASS'
            rows.append(row)
    return {'at':dt.datetime.now().astimezone().isoformat(), 'readonly':True,
            'authority':'none; protected runtime logs require new explicit user approval',
            'cutoff':cutoff.astimezone().isoformat(), 'rows':rows,
            'historical_unlocked_bytes':sum(r['bytes'] for r in rows if r['exclusive_read_probe']=='PASS'),
            'historical_unlocked_files':sum(r['exclusive_read_probe']=='PASS' for r in rows)}


def inventory(path):
    result={'bytes':0,'files':0,'newest':0,'links':[],'errors':[]}
    stack=[path]
    while stack:
        p=stack.pop()
        try:
            s=p.lstat()
            if p.is_symlink() or (stat.S_ISDIR(s.st_mode) and s.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT):
                result['links'].append({'path':str(p),'target':os.path.realpath(p)});continue
            if stat.S_ISDIR(s.st_mode):
                with os.scandir(p) as entries:stack.extend(Path(e.path) for e in entries)
            else:
                result['bytes']+=s.st_size;result['files']+=1;result['newest']=max(result['newest'],s.st_mtime)
        except OSError as e:result['errors'].append({'path':str(p),'error':str(e)})
    return result


def decision(relative, status, meta):
    parts=Path(relative).parts;lower=relative.replace('\\','/').lower()
    if status=='??':return 'keep','未跟踪源资源或meta，不能把未提交资产当过程垃圾'
    if meta['links']:return 'keep','包含源码/资源junction，只占链接元数据，拆除会破坏引用链'
    if lower.startswith(('client/library','client/temp','client/usersettings')):
        return 'keep','共享Unity当前在用'
    if any(lower.startswith('server/'+name+'/bin') for name in ('gameserver','mapserver','centerserver')):
        return 'keep','正在运行的Game3080/Map3081/Center65宿主目录，日志/配置一并保留'
    if any(x in lower for x in ('hotfix/bin','server/resource/','streamingassets','gdconfig/temp_dev')):
        return 'keep','运行时程序集/资源或配置来源，保持当前实机环境'
    if any(x in parts for x in ('obj','__pycache__')) or lower.startswith(('server/allbuild/bin','server/tests/bin','server/tools/')) and '/bin/' in lower+'/' :
        return 'candidate','可重建中间产物；执行前复核无构建/工具占用及无已跟踪子文件'
    if lower.endswith(('.csproj','.sln')):return 'keep','IDE生成项目可重建，但体积小，保留避免打断现有工具链'
    if any(x in lower for x in ('settings.local','.x3_hotfix_state','merge_conflicts','local_conf','local.json','.codex/skills','hotfixlogicmain','_qhomedemo')):
        return 'keep','本机设置/状态/源码或功能资源，忽略状态不代表可删除'
    return 'review','需逐项区分旧备份/过程文件与工具依赖，不自动删'


def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--repo',required=True)
    ap.add_argument('--status',required=True);ap.add_argument('--output',required=True)
    ap.add_argument('--prior-inventory',help='Reuse only the protected Unity Library size from prior full inventory')
    a=ap.parse_args();root=Path(a.repo);entries=Path(a.status).read_bytes().decode('utf-8','replace').split('\0')
    rows=[];tracked=[];prior={}
    if a.prior_inventory:
        d=json.loads(Path(a.prior_inventory).read_text(encoding='utf-8'))
        prior={x['path'].lower():x for drive in d['drives'] for x in drive['directories']}
    i=0
    while i<len(entries):
        line=entries[i];i+=1
        if not line:continue
        status,relative=line[:2],line[3:]
        if status not in ('??','!!'):
            tracked.append({'status':status,'path':relative})
            if 'R' in status or 'C' in status:i+=1
            continue
        path=root/relative
        if relative.rstrip('/').lower()=='client/library' and str(path).lower() in prior:
            old=prior[str(path).lower()]
            m={'bytes':old['bytes'],'files':old['files'],'newest':old['latest_mtime'],'links':[],'errors':[],
               'size_source':'prior full inventory; protected Library not rescanned'}
        else:m=inventory(path)
        action,why=decision(relative,status,m)
        rows.append({'status':status,'relative':relative,'path':str(path),**m,'decision':action,'reason':why})
    groups=collections.defaultdict(lambda:{'bytes':0,'entries':0})
    for r in rows:
        parts=Path(r['relative']).parts;key=str(Path(*parts[:min(3,len(parts))]))
        groups[key]['bytes']+=r['bytes'];groups[key]['entries']+=1
    result={'at':dt.datetime.now().astimezone().isoformat(),'readonly':True,'repo':str(root),
            'tracked_changes':tracked,'rows':sorted(rows,key=lambda r:-r['bytes']),
            'groups':[{'path':k,**v} for k,v in sorted(groups.items(),key=lambda kv:-kv[1]['bytes'])]}
    Path(a.output).write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'report':a.output,'tracked_change_count':len(tracked),
                      'status_counts':dict(collections.Counter(r['status'] for r in rows)),
                      'logical_GiB_by_decision':{s:sum(r['bytes'] for r in rows if r['decision']==s)/2**30 for s in ('candidate','keep','review')}},ensure_ascii=False),flush=True)


if __name__=='__main__':main()
