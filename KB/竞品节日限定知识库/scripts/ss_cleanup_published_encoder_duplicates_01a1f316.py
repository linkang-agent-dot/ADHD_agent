"""Clean identical staged encoder tools for fully published own SS batches.

Dry-run first; execution rechecks exact paths, publication proofs, retained
masters, and process usage. Finished media and source inputs are never targets.
"""
import argparse
import hashlib
import json
import shutil
import subprocess
from datetime import datetime
from pathlib import Path

from ss_online_receipt_sources import resolve_receipt

ROOT = Path('E:/CompetitorRender/SSCity_01a1f316_20261120').resolve()
HISTORY = Path('D:/CompetitorRender/SSCity_01a1f316_20261120').resolve()
DEST = Path('D:/CodexCleanupReports/01a1f316').resolve()
KB = Path(__file__).resolve().parent.parent
EXCLUDED = {'29201248', '29201659', '29201474'} | {
    '29200148', '29200150', '29200151', '29200152', '29200153',
    '29200154', '29200155', '29200156', '29200157'}


def read(p):
    return json.loads(p.read_text(encoding='utf-8-sig'))


def write(p, value):
    p.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding='utf-8')


hashes = {}


def sha(p):
    st = p.stat()
    key = st.st_dev, st.st_ino, st.st_size, st.st_mtime_ns
    if key not in hashes:
        h = hashlib.sha256()
        with p.open('rb') as stream:
            for part in iter(lambda: stream.read(2**20), b''):
                h.update(part)
        hashes[key] = h.hexdigest()
    return hashes[key]


def disks():
    return {v: shutil.disk_usage(v + ':/').free / 2**30 for v in 'CDE'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True)
    parser.add_argument('--execute', action='store_true')
    args = parser.parse_args()
    out = Path(args.output).resolve()
    assert out.drive.upper() == 'D:' and out.is_relative_to(DEST) and out != DEST
    assert ROOT.name == 'SSCity_01a1f316_20261120'
    assert not (out / '执行回执.json').exists(), 'Already executed; do not repeat'
    out.mkdir(parents=True, exist_ok=True)
    old_plan = read(HISTORY / '磁盘停写E_1425补达/已批导出输入_重复工具依赖_待批准清单.json')
    masters = {Path(p).name.lower(): Path(p).resolve() for p in old_plan['retained_masters']}
    assert all(p.is_file() for p in masters.values())
    published, proofs = set(), []
    for p in (KB / '美术资产').glob('SS*线上交付*.json'):
        result = resolve_receipt(p)
        if result:
            _, _, bindings, proof = result
            published.update(k.rsplit('-', 1)[1] for k in bindings)
            proofs.append(proof)
    candidates, skipped = [], []
    for batch in sorted((ROOT / '导出输入').glob('*/batch.json')):
        files = list(batch.parent.glob('tools/*.exe')) + list(batch.parent.glob('wheels/*.whl'))
        if not files:
            continue
        ids = {str(row['id']) for row in read(batch)['runs']}
        if not ids or not ids <= published or ids & EXCLUDED:
            skipped.append({'batch': str(batch), 'reason': 'unpublished IDs or excluded construction/aliases',
                            'ids': sorted(ids)})
            continue
        for p in files:
            target = p.resolve()
            assert target.is_relative_to(ROOT) and not p.is_symlink()
            assert target.relative_to(ROOT).parts[0] == '导出输入'
            master = masters.get(p.name.lower())
            if master is None or sha(p) != sha(master):
                skipped.append({'path': str(p), 'reason': 'No byte-identical retained master'})
                continue
            st = p.stat()
            candidates.append({'path': str(target), 'bytes': st.st_size, 'mtime_ns': st.st_mtime_ns,
                               'sha256': sha(p), 'hardlinks': st.st_nlink, 'ids': sorted(ids),
                               'batch': str(batch), 'batch_sha256': sha(batch),
                               'retained_master': str(master), 'retained_master_sha256': sha(master)})
    targets = {Path(row['path']) for row in candidates}
    assert not targets.intersection(masters.values())
    processes = subprocess.run(
        ['pwsh', '-NoProfile', '-Command',
         'Get-CimInstance Win32_Process | Select-Object ProcessId,Name,ExecutablePath,CommandLine | ConvertTo-Json -Compress'],
        check=True, capture_output=True, text=True, encoding='utf-8', errors='replace')
    procs = json.loads(processes.stdout or '[]')
    if isinstance(procs, dict):
        procs = [procs]
    occupied = []
    for proc in procs:
        exe = (proc.get('ExecutablePath') or '').lower()
        cmd = (proc.get('CommandLine') or '').lower()
        for target in targets:
            value = str(target).lower()
            if exe == value or value in cmd:
                occupied.append({'path': str(target), 'process': proc})
    assert not occupied, occupied
    report = {'time': datetime.now().astimezone().isoformat(), 'root': str(ROOT),
              'authority': 'User-authorized own approved+online encoding intermediates cleanup; leader14:43/14:50/23:38',
              'candidate_files': candidates, 'candidate_count': len(candidates),
              'affected_ids': sorted({sid for row in candidates for sid in row['ids']}),
              'logical_bytes': sum(row['bytes'] for row in candidates),
              'skipped_retained': skipped, 'publication_proofs': proofs,
              'retained_masters': [str(p) for p in masters.values()],
              'occupied_processes': occupied, 'free_GiB_before': disks()}
    write(out / '删除与保留清单.json', report)
    if not args.execute:
        print(json.dumps({'mode': 'dry-run', 'files': len(candidates),
                          'logical_GiB': report['logical_bytes'] / 2**30,
                          'ids': report['affected_ids'], 'output': str(out)}, ensure_ascii=False))
        return
    before = {str(p): (p.stat().st_size, p.stat().st_mtime_ns)
              for p in ROOT.rglob('*') if p.is_file() and p.resolve() not in targets}
    # All checks precede any deletion; preserve the report even if later interrupted.
    for row in candidates:
        p = Path(row['path'])
        assert p.resolve().is_relative_to(ROOT) and not p.is_symlink()
        assert (p.stat().st_size, p.stat().st_mtime_ns) == (row['bytes'], row['mtime_ns'])
        assert sha(Path(row['batch'])) == row['batch_sha256']
        assert Path(row['retained_master']).is_file()
    report.update(state='deleting', deleted=[])
    write(out / '执行回执.json', report)
    for row in candidates:
        Path(row['path']).unlink()
        report['deleted'].append(row['path'])
    changed = [name for name, meta in before.items()
               if not Path(name).is_file() or (Path(name).stat().st_size, Path(name).stat().st_mtime_ns) != meta]
    report.update(state='completed', finished_at=datetime.now().astimezone().isoformat(),
                  free_GiB_after=disks(), protected_file_count=len(before),
                  protected_changes=changed, all_targets_absent=all(not p.exists() for p in targets),
                  retained_master_checks={str(p): sha(p) for p in masters.values()})
    report['E_net_free_change_GiB'] = report['free_GiB_after']['E'] - report['free_GiB_before']['E']
    write(out / '执行回执.json', report)
    assert not changed and report['all_targets_absent']
    print(json.dumps({k: report[k] for k in ['state', 'candidate_count', 'logical_bytes',
          'E_net_free_change_GiB', 'free_GiB_after', 'protected_file_count', 'protected_changes']}, ensure_ascii=False))


if __name__ == '__main__':
    main()
