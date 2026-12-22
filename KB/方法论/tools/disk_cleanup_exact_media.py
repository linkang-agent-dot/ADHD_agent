"""Exact, user-approved render leaf actions for disk_cleanup.py --approved-plan.

No discovery, recursive deletion, codec conversion or website mutation. The
default is a full dry run; every target must be in both frozen and approved lists.
"""
from pathlib import Path
import collections, contextlib, ctypes, datetime as dt, hashlib, json, os
import shutil, stat, time, urllib.request
from disk_ffmpeg_hardlink_dedupe import locked, digest

ROOTS = tuple(map(Path, [r'D:\CompetitorRender', r'E:\CompetitorRender',
                       r'E:\CompetitorRender_fromD', r'D:\gamelab_cache']))
MANIFEST_URL = 'https://demo.tap4fun.com/gamelab-skin-library_c201/media-manifest.json'

def norm(path):
    return os.path.normcase(os.path.abspath(path))

def identity(s):
    return [str(s.st_dev), str(s.st_ino)]

def sha(path):
    with open(path, 'rb') as f:
        return digest(f)

def free():
    return {d: shutil.disk_usage(d + ':\\').free for d in 'CDE'}

def safe_path(path, roots=ROOTS):
    p = Path(path)
    if not p.is_absolute() or not any(p.is_relative_to(r) for r in roots):
        raise ValueError('outside render allowlist: ' + str(p))
    if any(x in str(p).lower() for x in ['lwlight_01a1f6a7', 'wos_', '\\.git\\']):
        raise ValueError('held producer or repository: ' + str(p))
    for q in [p, *p.parents]:
        s = q.lstat()
        if getattr(s, 'st_file_attributes', 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
            raise ValueError('reparse point: ' + str(q))
    if p.resolve() != p.absolute() or not p.is_file():
        raise ValueError('not a direct regular leaf: ' + str(p))
    return p

def unchanged(path, item):
    s = Path(path).lstat()
    if identity(s) != item['object'] or s.st_size != item['bytes']:
        raise ValueError('identity/size changed')
    if item.get('mtime_ns') is not None and s.st_mtime_ns != item['mtime_ns']:
        raise ValueError('mtime changed')
    return s

def allocation(path):
    k = ctypes.WinDLL('kernel32', use_last_error=True)
    k.GetCompressedFileSizeW.argtypes = [ctypes.c_wchar_p, ctypes.POINTER(ctypes.c_ulong)]
    k.GetCompressedFileSizeW.restype = ctypes.c_ulong
    hi = ctypes.c_ulong(); ctypes.set_last_error(0)
    lo = k.GetCompressedFileSizeW(str(path), ctypes.byref(hi))
    if lo == 0xffffffff and ctypes.get_last_error():
        raise ctypes.WinError(ctypes.get_last_error())
    return (hi.value << 32) | lo

def load_frozen(approval):
    if not approval.get('authority') or not approval.get('approved_paths'):
        raise ValueError('missing explicit authority/approved_paths')
    raw = Path(approval['frozen_plan']).read_bytes()
    if hashlib.sha256(raw).hexdigest() != approval['frozen_sha256']:
        raise ValueError('frozen plan SHA changed')
    plan = json.loads(raw)
    approved = {norm(p) for p in approval['approved_paths']}
    rows = []
    available = set()
    for c in plan['candidates']:
        if c['action'] not in ('delete_file', 'hardlink_files'):
            raise ValueError('unsupported exact action')
        for path in c.get('paths', [c.get('path')]):
            available.add(norm(path))
            if norm(path) in approved:
                rows.append({**c, 'path': path})
    if not approved <= available:
        raise ValueError('approved target outside frozen list')
    protected = {norm(x['path']) for x in plan['preserve_keyframes']}
    videos = {norm(x['path']) for vs in plan['verified_mp4s'].values() for x in vs}
    keepers = {norm(x['keeper']) for x in rows if x['action'] == 'hardlink_files'}
    if approved & (protected | videos | keepers):
        raise ValueError('target intersects retained keyframe/video/keeper')
    if len(rows) != len(approved):
        raise ValueError('duplicate frozen target')
    return plan, rows

def manifest_sha():
    with urllib.request.urlopen(MANIFEST_URL, timeout=30) as response:
        return hashlib.sha256(response.read()).hexdigest()

def acquire_mutex():
    k = ctypes.WinDLL('kernel32', use_last_error=True)
    k.CreateMutexW.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_wchar_p]
    k.CreateMutexW.restype = ctypes.c_void_p
    k.CloseHandle.argtypes = [ctypes.c_void_p]
    handle = k.CreateMutexW(None, False, 'Local\\CodexExactCompetitorSlim')
    if not handle:
        raise ctypes.WinError(ctypes.get_last_error())
    if ctypes.get_last_error() == 183:
        k.CloseHandle(handle)
        raise RuntimeError('another exact render cleanup is active')
    return k, handle

def run(args, approval, rules):
    from disk_specialist_approved_cleanup import processes
    plan, rows = load_frozen(approval)
    output = Path(approval['evidence_dir'])
    output.mkdir(parents=True, exist_ok=True)
    stamp = dt.datetime.now().strftime('%Y%m%d_%H%M%S_%f')
    mode = 'execute' if args.execute else 'dryrun'
    receipt_path = output / ('exact_' + mode + '_' + stamp + '.json')
    journal_path = output / ('exact_' + mode + '_' + stamp + '.jsonl')
    result = {'at': dt.datetime.now().astimezone().isoformat(), 'execute': args.execute,
              'authority': approval['authority'], 'frozen_plan': approval['frozen_plan'],
              'frozen_sha256': approval['frozen_sha256'], 'before_free_bytes': free(),
              'approved_targets': len(rows), 'items': [], 'protected': [],
              'released_data_bytes': 0, 'manifest_expected': plan['online_manifest_sha256']}
    def save():
        result['after_free_bytes'] = free()
        receipt_path.write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding='utf-8')
    mutex_k, mutex_h = acquire_mutex()
    try:
        with contextlib.ExitStack() as retained, journal_path.open('a', encoding='utf-8') as journal:
            def event(row):
                result['items'].append(row)
                journal.write(json.dumps(row, ensure_ascii=False) + '\n'); journal.flush()
            actual = manifest_sha(); result['manifest_actual'] = actual
            if actual != plan['online_manifest_sha256']:
                for c in rows:event({'path': c['path'], 'action': c['action'], 'status': 'skipped_manifest_changed'})
                result['result'] = 'SKIPPED_MANIFEST_CHANGED';save();return result
            # Keep all final MP4s deny-write locked during source-frame deletion.
            video_checks = {}; bad_keys = set()
            for key, videos in plan['verified_mp4s'].items():
                for video in videos:
                    try:
                        # Retained media is read-only and may live in a held owner's tree.
                        p = Path(video['path']).resolve(strict=True)
                        if not p.is_file() or p.suffix.lower() != '.mp4':
                            raise ValueError('retained MP4 missing')
                        s = p.lstat(); oid = tuple(identity(s))
                        if oid not in video_checks:
                            f = retained.enter_context(locked(p, False))
                            video_checks[oid] = digest(f)
                        if video_checks[oid] != video['sha256']:
                            raise ValueError('retained MP4 SHA changed')
                        result['protected'].append({'path':str(p),'kind':'mp4','sha256':video['sha256'],'object':identity(s),'status':'verified'})
                    except (OSError,ValueError) as e:
                        bad_keys.add(key);result['protected'].append({'path':video['path'],'kind':'mp4','status':'changed','reason':str(e)})
            bad_parents = set()
            for x in plan['preserve_keyframes']:
                try:
                    p = safe_path(x['path']); s = p.lstat()
                    if identity(s) != [x['dev'],x['ino']] or s.st_size!=x['size'] or s.st_mtime_ns!=x['mtime_ns']:
                        raise ValueError('retained frame changed')
                    result['protected'].append({'path':str(p),'kind':'keyframe','sha256':sha(p),'object':identity(s),'mtime_ns':s.st_mtime_ns,'status':'verified'})
                except (OSError,ValueError) as e:
                    bad_parents.add(str(Path(x['path']).parent));result['protected'].append({'path':x['path'],'kind':'keyframe','status':'changed','reason':str(e)})
            procs = processes(); result['process_snapshot_at'] = dt.datetime.now().astimezone().isoformat()
            cmds = [cmd for _,_,cmd in procs]
            checked_hashes = {}; prepared=[]; keeper_handles={}
            for c in rows:
                row={'path':c['path'],'action':c['action']}
                try:
                    p=safe_path(c['path']);s=unchanged(p,c)
                    # Match exact job/leaf references, not a broad root mentioned by a read-only auditor.
                    if any(norm(str(p.parent)) in cmd or norm(str(p)) in cmd for cmd in cmds):
                        raise ValueError('live process references target/job')
                    if c['action']=='delete_file':
                        if c['published_key'] in bad_keys or str(p.parent) in bad_parents:
                            raise ValueError('retained media/frame changed')
                        if p.suffix.lower() not in ('.png','.zip'):
                            raise ValueError('unexpected raw extension')
                        oid=tuple(identity(s))
                        if oid not in checked_hashes:
                            with locked(p,True) as f:checked_hashes[oid]=digest(f)
                        row['sha256']=checked_hashes[oid]
                    else:
                        keeper=safe_path(c['keeper']);ks=keeper.lstat()
                        if ks.st_dev!=s.st_dev:raise ValueError('cross-volume keeper')
                        koid=tuple(identity(ks))
                        if koid not in keeper_handles:
                            f=retained.enter_context(locked(keeper,False));keeper_handles[koid]=(f,digest(f))
                        if keeper_handles[koid][1]!=c['sha256']:raise ValueError('keeper SHA changed')
                        oid=tuple(identity(s))
                        if oid not in checked_hashes:
                            with locked(p,True) as f:checked_hashes[oid]=digest(f)
                        if checked_hashes[oid]!=c['sha256']:raise ValueError('target SHA changed')
                        row.update(keeper=str(keeper),sha256=c['sha256'])
                    row.update(status='preflight_verified',old_object=identity(s),old_nlink=s.st_nlink,old_mtime_ns=s.st_mtime_ns,bytes=s.st_size)
                    prepared.append((c,row))
                except (OSError,ValueError) as e:
                    row.update(status='skipped_changed_or_busy',reason=str(e));event(row)
            result['preflight_verified']=len(prepared);save()
            if manifest_sha()!=plan['online_manifest_sha256']:
                for c,row in prepared:row.update(status='skipped_manifest_changed');event(row)
            else:
                for i,(c,row) in enumerate(prepared):
                    try:
                        p=safe_path(c['path']);s=unchanged(p,c)
                        if not args.execute:row['status']='would_'+c['action'];event(row);continue
                        allocated=allocation(p);last=s.st_nlink==1
                        # Freeze original bytes before the final pathname mutation.
                        with locked(p,True) as f:
                            if digest(f)!=row['sha256']:raise ValueError('SHA changed since preflight')
                        unchanged(p,c)
                        if c['action']=='delete_file':
                            p.unlink();row['status']='deleted'
                        else:
                            keeper=Path(c['keeper']);temporary=p.with_name(p.name+'.exact-link-'+stamp)
                            if temporary.exists():raise ValueError('temporary path already exists')
                            os.link(keeper,temporary)
                            try:
                                unchanged(p,c);os.replace(temporary,p)
                            finally:
                                if temporary.exists():temporary.unlink()
                            if not os.path.samefile(p,keeper):raise RuntimeError('new link identity mismatch')
                            row.update(status='hardlinked',new_object=identity(p.lstat()))
                        row['released_data_bytes']=allocated if last else 0
                        result['released_data_bytes']+=row['released_data_bytes'];event(row)
                    except (OSError,ValueError) as e:
                        row.update(status='skipped_changed_or_busy',reason=str(e));event(row)
                    if (i+1)%1000==0:save();print('exact progress',i+1,'/',len(prepared),flush=True)
            result['protected_after_errors']=[]
            for item in result['protected']:
                if item['status']!='verified':continue
                p=Path(item['path'])
                if not p.is_file() or identity(p.lstat())!=item['object'] or sha(p)!=item['sha256']:
                    result['protected_after_errors'].append(str(p))
            result['counts']=dict(collections.Counter(x['status'] for x in result['items']))
            result['result']='PASS' if not result['protected_after_errors'] else 'PROTECTED_FILE_CHANGED'
            result['finished']=dt.datetime.now().astimezone().isoformat();save()
    finally:
        mutex_k.CloseHandle(mutex_h)
    print(json.dumps({'receipt':str(receipt_path),'result':result.get('result'),'counts':result.get('counts'),'released_GiB':result['released_data_bytes']/2**30},ensure_ascii=False),flush=True)
    return result
