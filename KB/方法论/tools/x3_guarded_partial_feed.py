"""Prepare/apply a guarded local X3 partial feed. Never replace a whole MD5 manifest.

Preparation validates current data preservation against an official export and writes
a reviewable D-drive plan. Apply requires all four local servers stopped, an idle
Editor, and exclusive runtime ownership arranged by the caller. No deletes/rollback.
"""
import argparse
import datetime
import hashlib
import importlib
import json
from pathlib import Path
import shutil
import subprocess
import sys


def sha(data):
    return hashlib.sha256(data).hexdigest()


def save(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')


def manifest_delta(raw, desired):
    result, found, unrelated = [], set(), []
    newline = b'\r\n' if b'\r\n' in raw else b'\n'
    for line in raw.splitlines(keepends=True):
        body = line.rstrip(b'\r\n')
        key = body.split(b' : ', 1)[0].decode('utf-8') if b' : ' in body else None
        if key in desired:
            assert key not in found, ('duplicate manifest key', key)
            found.add(key)
            ending = line[len(body):]
            result.append(key.encode() + b' : ' + desired[key].encode() + ending)
        else:
            result.append(line)
            unrelated.append(line)
    if set(desired) - found and result and not result[-1].endswith(b'\n'):
        result.append(newline)
    for key in sorted(set(desired) - found):
        result.append(key.encode() + b' : ' + desired[key].encode() + newline)
    out = b''.join(result)
    retained = [line for line in out.splitlines(keepends=True)
                if (line.rstrip(b'\r\n').split(b' : ', 1)[0].decode('utf-8')
                    if b' : ' in line else None) not in desired]
    assert b''.join(retained).rstrip(b'\r\n') == b''.join(unrelated).rstrip(b'\r\n')
    return out


def preserve_message(old, new, location):
    """Derived indexes: preserve maps, repeated subsequences and nondefault scalars."""
    for field, value in old.ListFields():
        if field.name == 'Configs':
            continue
        updated = getattr(new, field.name)
        if field.name == 'CfgCount':
            assert updated == len(new.Configs), (location, 'incorrect derived count')
            continue
        if field.label == field.LABEL_REPEATED:
            if field.message_type and field.message_type.GetOptions().map_entry:
                for key in value:
                    assert key in updated, (location, field.name, key, 'derived map key lost')
                    a, b = value[key], updated[key]
                    if hasattr(a, 'SerializeToString'):
                        preserve_message(a, b, (location, field.name, key))
                    else:
                        assert a == b, (location, field.name, key, 'derived map value changed')
            else:
                def token(v):
                    return v.SerializeToString(deterministic=True) if hasattr(v, 'SerializeToString') else v
                iterator = iter(map(token, updated))
                for element in map(token, value):
                    assert any(element == candidate for candidate in iterator), (location, field.name, 'derived order lost')
        elif field.message_type:
            preserve_message(value, updated, (location, field.name))
        else:
            assert value == updated, (location, field.name)


def prepare(args):
    audit = args.audit
    base = json.loads((audit / 'baseline_info.json').read_text(encoding='utf-8'))
    targets = json.loads((audit / 'target_tables.json').read_text(encoding='utf-8'))
    allowed_keys = set(json.loads((audit / 'allowed_language_keys.json').read_text(encoding='utf-8')))
    package = json.loads((args.package / 'partial_package_manifest.json').read_text(encoding='utf-8'))
    sys.path.insert(0, str(Path(base['official_export_reused']) / 'python_pb'))
    args.output.mkdir(parents=True, exist_ok=False)
    guards = json.loads((audit / 'audit/live_read_guard.json').read_text(encoding='utf-8'))
    extra = json.loads((audit / 'multi_surface_audit.json').read_text(encoding='utf-8'))
    guards.update(extra['read_guard'])
    for path, expected in guards.items():
        assert sha(Path(path).read_bytes()) == expected, ('audit source changed', path)
    for path in extra['absent_files']:
        assert not Path(path).exists(), ('audit absent file now exists', path)
    sources, md5s, operations, counts = {}, {}, [], {}
    for rel, row in package['files'].items():
        source = Path(row['path'])
        data = source.read_bytes()
        assert sha(data) == row['sha256'], ('package changed', rel)
        assert hashlib.md5(data).hexdigest() == row['md5'], ('package MD5 mismatch', rel)
        sources[rel], md5s[rel] = data, row['md5']
    assert len(sources) == 33
    for label, root in base['surfaces'].items():
        root = Path(root)
        count = 0
        for rel, data in sources.items():
            current = root / rel
            before = current.read_bytes() if current.exists() else None
            if before is not None:
                table = Path(rel).stem
                language = rel.startswith('i18n')
                if language:
                    cls = importlib.import_module('CustomMessage_pb2').CDictStringStringInnerMessage
                else:
                    cls = getattr(importlib.import_module(table + '_pb2'), 'C' + table)
                old, new = cls(), cls()
                old.ParseFromString(before)
                new.ParseFromString(data)
                allowed = allowed_keys if language else set(map(str, targets[table]))
                old_rows, new_rows = (old.Vals, new.Vals) if language else (old.Configs, new.Configs)
                for key, value in old_rows.items():
                    if str(key) in allowed:
                        continue
                    assert key in new_rows, (label, rel, key, 'row lost')
                    updated = new_rows[key]
                    if table == 'HeroSkin' and str(key) == '104404':
                        a, b = value, updated
                        ac, bc = type(a)(), type(b)()
                        ac.CopyFrom(a); bc.CopyFrom(b)
                        ac.ClearField('AdvanceCost'); bc.ClearField('AdvanceCost')
                        assert ac.SerializeToString(deterministic=True) == bc.SerializeToString(deterministic=True)
                    else:
                        assert value == updated, (label, rel, key, 'non-target changed')
                    count += 1
                if not language:
                    preserve_message(old, new, (label, rel))
            payload = args.output / 'payload' / label / rel
            payload.parent.mkdir(parents=True, exist_ok=True)
            payload.write_bytes(data)
            operations.append({'surface': label, 'relative': rel, 'target': str(current),
                               'before': sha(before) if before is not None else None,
                               'after': sha(data), 'source': str(payload)})
        manifest = root / 'AllTableDataMd5.txt'
        raw = manifest.read_bytes()
        updated = manifest_delta(raw, md5s)
        payload = args.output / 'payload' / label / manifest.name
        payload.write_bytes(updated)
        operations.append({'surface': label, 'relative': manifest.name, 'target': str(manifest),
                           'before': sha(raw), 'after': sha(updated), 'source': str(payload)})
        counts[label] = count
    plan = {'status': 'PREPARED_NOT_APPLIED', 'utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
            'workspace': r'C:\x3-project', 'branch': 'local/bf-df11-merge-20261027',
            'preserved_non_target_values': counts, 'ops': operations,
            'audit': str(audit), 'qa_only': True, 'whole_manifest_replaced': False}
    save(args.output / 'plan.json', plan)
    print(json.dumps({k:v for k,v in plan.items() if k != 'ops'}, ensure_ascii=False))


def apply(plan_path):
    plan = json.loads(plan_path.read_text(encoding='utf-8'))
    branch = subprocess.check_output(['git', '-C', plan['workspace'], 'branch', '--show-current'], text=True).strip()
    assert branch == plan['branch'], ('branch changed', branch)
    import psutil
    for process in psutil.process_iter(['name', 'cmdline']):
        try:
            command = ' '.join(process.info['cmdline'] or [])
            if any(name.lower() in (process.info['name'] or '').lower() for name in ['GameServer', 'MapServer', 'CenterServer']):
                assert str(Path(plan['workspace']) / 'server').lower() not in command.lower(), ('server still running', process.pid)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    backup = plan_path.parent / 'before'
    backup.mkdir(exist_ok=False)
    for operation in plan['ops']:
        target = Path(operation['target'])
        actual = sha(target.read_bytes()) if target.exists() else None
        assert actual == operation['before'], ('precondition changed', str(target))
        assert sha(Path(operation['source']).read_bytes()) == operation['after']
    # Complete every backup before the first mutation.
    for operation in plan['ops']:
        target = Path(operation['target'])
        if operation['before'] is not None:
            dest = backup / operation['surface'] / operation['relative']
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(target, dest)
            assert sha(dest.read_bytes()) == operation['before']
    receipt = {'status': 'APPLYING', 'verified': []}
    save(plan_path.parent / 'receipt.json', receipt)
    for operation in plan['ops']:
        target = Path(operation['target'])
        assert (sha(target.read_bytes()) if target.exists() else None) == operation['before']
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(Path(operation['source']).read_bytes())
        assert sha(target.read_bytes()) == operation['after']
        receipt['verified'].append(operation['target'])
        save(plan_path.parent / 'receipt.json', receipt)
    receipt['status'] = 'APPLIED_EXACT_DISK_NOT_MEMORY_PROOF'
    save(plan_path.parent / 'receipt.json', receipt)
    print(receipt['status'], len(receipt['verified']))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--package', type=Path)
    parser.add_argument('--audit', type=Path)
    parser.add_argument('--output', type=Path)
    parser.add_argument('--apply-plan', type=Path)
    args = parser.parse_args()
    if args.apply_plan:
        apply(args.apply_plan)
    else:
        assert args.package and args.audit and args.output
        prepare(args)
