"""Read-only disk attribution and large-item inventory; never follows links or scans x3 worktrees.

Recently modified file sizes are a write footprint, not a measured growth delta.
Process matches prove current references, not historical authorship.
"""
import argparse, collections, concurrent.futures, datetime as dt, json, os, re, shutil, stat, time
from pathlib import Path

OUT = Path(r'D:\CodexEvidence\DiskCleanup_01a1f7eb')
REPARSE = stat.FILE_ATTRIBUTE_REPARSE_POINT
PROTECTED = {r'C:\x3-project', r'E:\x3-lfs-store', r'D:\X3Worktrees', r'D:\x3wt', r'D:\x3wt_parked'}
PROTECTED = {p.lower() for p in PROTECTED}

def timestamp(value):
    try: return dt.datetime.fromtimestamp(value, dt.timezone.utc).astimezone().isoformat() if value else None
    except (OSError, ValueError, OverflowError): return 'unrepresentable_timestamp:' + str(value)

def prohibited(p):
    n = p.name.lower()
    return str(p).lower() in PROTECTED or n.startswith(('x3p-wt-', 'x3wt', 'x3main', 'x3inflight'))

def scan(root, cutoff, deadline, until):
    stats = collections.defaultdict(lambda: {'bytes': 0, 'files': 0, 'newest': 0, 'recent_bytes': 0, 'recent_files': 0, 'modified_in_window_bytes': 0, 'created_in_window_bytes': 0})
    skipped, errors, largest, recent_objects = [], [], [], {}
    stack = [root]
    while stack and time.monotonic() < deadline:
        folder = stack.pop()
        try:
            if prohibited(folder): skipped.append({'path': str(folder), 'reason': 'protected x3/worktree'}); continue
            if (folder / '.git').exists() and folder != Path(r'C:\ADHD_agent'):
                skipped.append({'path': str(folder), 'reason': 'repository/worktree'}); continue
            with os.scandir(folder) as entries:
                for e in entries:
                    try:
                        s = e.stat(follow_symlinks=False)
                        p = Path(e.path)
                        if s.st_file_attributes & REPARSE:
                            skipped.append({'path': str(p), 'reason': 'reparse'}); continue
                        if e.is_dir(follow_symlinks=False):
                            if not prohibited(p): stack.append(p)
                            else: skipped.append({'path': str(p), 'reason': 'protected x3/worktree'})
                            continue
                        rel = p.relative_to(root)
                        # Include up to three levels for candidates and recent writers.
                        groups = [root] + [root.joinpath(*rel.parts[:i]) for i in range(1, min(4, len(rel.parts)))]
                        modified = cutoff <= s.st_mtime <= until
                        created = cutoff <= getattr(s, 'st_birthtime', 0) <= until
                        for group in groups:
                            row = stats[str(group)]; row['bytes'] += s.st_size; row['files'] += 1
                            row['newest'] = max(row['newest'], s.st_mtime)
                            if modified: row['modified_in_window_bytes'] += s.st_size
                            if created: row['created_in_window_bytes'] += s.st_size
                            if modified or created: row['recent_bytes'] += s.st_size; row['recent_files'] += 1
                        if modified or created:
                            real = p.lstat()  # DirEntry IDs can be zero on Python3.14 Windows.
                            recent_objects[(real.st_dev, real.st_ino)] = real.st_size
                            if s.st_size >= 8 * 2**20:
                                largest.append({'path': str(p), 'bytes': s.st_size, 'mtime': s.st_mtime, 'birthtime': getattr(s,'st_birthtime',None)})
                    except OSError as exc:
                        if len(errors) < 30: errors.append({'path': e.path, 'error': str(exc)})
        except OSError as exc:
            if len(errors) < 30: errors.append({'path': str(folder), 'error': str(exc)})
    rows = [{'path': p, **v, 'last_modified': timestamp(v['newest'])} for p, v in stats.items()]
    return {'root': str(root), 'partial': bool(stack), 'remaining_directories': len(stack), 'directories': rows,
            'recent_unique_object_bytes': sum(recent_objects.values()), 'errors': errors, 'skipped': skipped,
            'largest_recent_files': sorted(largest, key=lambda x: -x['bytes'])[:40]}

def main():
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--minutes', type=int, default=60)
    ap.add_argument('--seconds', type=int, default=90)
    ap.add_argument('--roots', nargs='+', help='Optional exact roots, verified before scanning')
    ap.add_argument('--since', help='ISO timestamp lower bound for modification footprint')
    ap.add_argument('--until', help='ISO timestamp upper bound; includes newly created copies with preserved mtime')
    args = ap.parse_args()
    start = dt.datetime.now().astimezone(); cutoff = dt.datetime.fromisoformat(args.since).timestamp() if args.since else time.time() - args.minutes * 60
    until = dt.datetime.fromisoformat(args.until).timestamp() if args.until else time.time()
    # C candidates only; no scan of the forbidden main checkout or x3 worktrees.
    roots = [Path('D:\\')] + [p for p in (Path(r'C:\Users\linkang'), Path(r'C:\ADHD_agent'), Path(r'C:\Temp'), Path(r'C:\tmp')) if p.exists()]
    if args.roots:
        roots = [Path(p) for p in args.roots]
        assert all(p.is_absolute() and p.is_dir() and not prohibited(p) and not p.lstat().st_file_attributes & REPARSE for p in roots)
    result = {'at': start.isoformat(), 'window_minutes': args.minutes, 'window_since': timestamp(cutoff), 'window_until': timestamp(until), 'recent_size_is_not_growth_delta': True,
              'before_GiB': {d: round(shutil.disk_usage(d+':\\').free/2**30, 4) for d in 'CDE'}, 'roots': []}
    OUT.mkdir(parents=True, exist_ok=True); output = OUT / ('写入来源与大项盘点_' + start.strftime('%Y%m%d_%H%M%S') + '.json')
    with concurrent.futures.ThreadPoolExecutor(max_workers=len(roots)) as pool:
        futures = [pool.submit(scan, root, cutoff, time.monotonic() + args.seconds, until) for root in roots]
        for future in concurrent.futures.as_completed(futures): result['roots'].append(future.result())
    procs_path = OUT / '进程快照_20261121_0924.json'
    procs = json.loads(procs_path.read_text(encoding='utf-8-sig')) if procs_path.exists() else []
    for r in result['roots']:
        for row in r['directories']:
            path = row['path'].lower()
            row['current_process_references'] = [{'pid': p['ProcessId'], 'name': p['Name'], 'parent_pid': p['ParentProcessId']} for p in procs if path in (p.get('CommandLine') or '').replace('/', '\\').lower()]
            row['window_id_hint'] = re.findall(r'01a[0-9a-f]{5}', row['path'])
    result['after_GiB'] = {d: round(shutil.disk_usage(d+':\\').free/2**30, 4) for d in 'CDE'}
    output.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps({'evidence': str(output), 'roots': [{'path': r['root'], 'partial': r['partial'], 'errors': len(r['errors'])} for r in result['roots']], 'free_GiB': result['after_GiB']}, ensure_ascii=False))

if __name__ == '__main__': main()
