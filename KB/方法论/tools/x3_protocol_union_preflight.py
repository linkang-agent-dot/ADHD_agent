"""Read-only protocol-number gate for a protected working-tree integration.

Compare live protobuf declarations/msgid.def with HEAD and the requested target.
Exit 2 means stop for same-number semantic conflicts or new duplicate fields.
This lexical audit does not replace official protocol generation/compilation.
"""
import argparse
import hashlib
import json
import pathlib
import re
import subprocess


def fields(text, path):
    text = re.sub(r'/\*.*?\*/|//[^\r\n]*', '', text, flags=re.S)
    package = re.search(r'\bpackage\s+([\w.]+)', text)
    package = package.group(1) if package else ''
    token = (r'\b(message|enum|service|oneof)\s+(\w+)\s*\{|[{}]|'
             r'(?:\b(repeated|required|optional)\s+)?'
             r'(map\s*<[^>]+>|[\w.]+)\s+(\w+)\s*=\s*(\d+)\s*(?:\[[^;]*\])?\s*;')
    stack, result = [], {}
    for match in re.finditer(token, text):
        if match.group(1):
            stack.append((match.group(1), match.group(2)))
        elif match.group(0) == '{':
            stack.append(('other', ''))
        elif match.group(0) == '}':
            if stack:
                stack.pop()
        elif match.group(6) and stack and stack[-1][0] in ('message', 'oneof'):
            scope = '.'.join(name for kind, name in stack if kind == 'message')
            key = (package, scope, int(match.group(6)))
            value = {'signature': (match.group(3) or '', re.sub(r'\s+', '', match.group(4)), match.group(5)),
                     'path': path}
            if key in result:
                value['previous'] = result[key]
            result[key] = value
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', required=True)
    parser.add_argument('--target', default='origin/dev_festival_11')
    parser.add_argument('--out', required=True, help='JSON evidence path outside the live project')
    parser.add_argument('--overlay-root', help='Offline staged files; requires --overlay-plan')
    parser.add_argument('--overlay-plan', help='plan.json for the staged overlay')
    args = parser.parse_args()
    repo = pathlib.Path(args.repo).resolve()
    assert not pathlib.Path(args.out).resolve().is_relative_to(repo), 'Evidence output must be outside live repo'
    assert bool(args.overlay_root) == bool(args.overlay_plan), 'Overlay root/plan must be supplied together'
    overlay = pathlib.Path(args.overlay_root).resolve() if args.overlay_root else None
    entries = {}
    if overlay:
        assert not overlay.is_relative_to(repo), 'Overlay must be outside live repo'
        entries = {entry['path']: entry for entry in json.loads(pathlib.Path(args.overlay_plan).read_text(encoding='utf-8'))['files']}
    def git(*a):
        return subprocess.check_output(['git', '-C', str(repo), *a])
    target = git('rev-parse', args.target).decode().strip()
    head = git('rev-parse', 'HEAD').decode().strip()
    status = git('status', '--porcelain=v1', '-uall', '-z')
    prefix = 'client/Assets/TFWConfig/Protobuf/'
    paths = set(git('ls-tree', '-r', '--name-only', head, '--', prefix).decode().splitlines()
                + git('ls-tree', '-r', '--name-only', target, '--', prefix).decode().splitlines())
    paths |= {p.relative_to(repo).as_posix() for p in (repo / prefix).glob('*.proto')}
    mappings = {k: {} for k in (('base', 'ours', 'theirs', 'staged') if overlay else ('base', 'ours', 'theirs'))}
    source_hashes = {}
    staged_source_hashes = {}
    messages = {k: {} for k in mappings}
    for path in sorted(paths):
        if not path.endswith(('.proto', '/msgid.def')):
            continue
        versions = [('base', head), ('ours', None), ('theirs', target)]
        if overlay:
            versions.append(('staged', None))
        for label, ref in versions:
            if ref:
                proc = subprocess.run(['git', '-C', str(repo), 'show', f'{ref}:{path}'], capture_output=True)
                raw = proc.stdout if proc.returncode == 0 else b''
            else:
                selected = repo/path
                if label == 'staged' and path in entries:
                    selected = overlay/path
                    raw = b'' if entries[path]['delete'] else selected.read_bytes()
                else:
                    raw = selected.read_bytes() if selected.is_file() else b''
                hashes = staged_source_hashes if label == 'staged' else source_hashes
                hashes[path] = hashlib.sha256(raw).hexdigest() if raw else None
            if path.endswith('/msgid.def'):
                for line in raw.decode('utf-8-sig').splitlines():
                    parts = line.split()
                    assert len(parts) == 2 and parts[0].isdigit(), f'Unrecognized msgid line: {line}'
                    number, name = int(parts[0]), parts[1]
                    messages[label].setdefault(number, []).append(name)
                continue
            for key, value in fields(raw.decode('utf-8-sig'), path).items():
                if key in mappings[label]:
                    value['other_file'] = mappings[label][key]
                mappings[label][key] = value
    conflicts = []
    warnings = []
    for key in sorted(mappings['ours'].keys() & mappings['theirs'].keys()):
        ours, theirs = mappings['ours'][key], mappings['theirs'][key]
        if ours['signature'] != theirs['signature']:
            conflicts.append({'kind': 'field_number', 'key': key, 'base': mappings['base'].get(key),
                              'ours': ours, 'theirs': theirs})
    for label in [side for side in mappings if side != 'base']:
        field_names = {}
        for key, value in mappings[label].items():
            name_key = key[:2] + (value['signature'][2],)
            field_names.setdefault(name_key, []).append(key[2])
            if 'previous' in value or 'other_file' in value:
                item = {'kind': 'duplicate_declaration', 'side': label, 'key': key, 'value': value}
                if value == mappings['base'].get(key):
                    warnings.append(item)
                else:
                    conflicts.append(item)
        for name_key, numbers in field_names.items():
            if len(set(numbers)) > 1:
                conflicts.append({'kind': 'same_field_name_multiple_tags', 'side': label, 'key': name_key, 'tags': numbers})
    if overlay:
        for side in ('ours', 'theirs'):
            for key, value in mappings[side].items():
                if side == 'ours' and value == mappings['base'].get(key):
                    continue
                final = mappings['staged'].get(key)
                if final is None or final['signature'] != value['signature']:
                    conflicts.append({'kind': 'staged_field_loss', 'side': side, 'key': key, 'expected': value, 'actual': final})
        for side in ('ours', 'theirs'):
            for number, names in messages[side].items():
                if set(names) != set(messages['staged'].get(number, [])):
                    conflicts.append({'kind': 'staged_msgid_loss', 'side': side, 'id': number, 'expected': names})
    for number in sorted(messages['ours'].keys() & messages['theirs'].keys()):
        if set(messages['ours'][number]) != set(messages['theirs'][number]):
            conflicts.append({'kind': 'message_id', 'id': number, 'ours': messages['ours'][number],
                              'theirs': messages['theirs'][number]})
    for label, mapping in messages.items():
        byname = {}
        for number, names in mapping.items():
            if len(set(names)) > 1:
                conflicts.append({'kind': 'duplicate_message_id', 'side': label, 'id': number, 'names': names})
            for name in names:
                byname.setdefault(name, set()).add(number)
        for name, numbers in byname.items():
            if len(numbers) > 1:
                conflicts.append({'kind': 'renumbered_message', 'side': label, 'name': name, 'ids': sorted(numbers)})
    by_side = {}
    for side in ('ours', 'theirs'):
        by_side[side] = {name: number for number, names in messages[side].items() for name in names}
    for name in by_side['ours'].keys() & by_side['theirs'].keys():
        if by_side['ours'][name] != by_side['theirs'][name]:
            conflicts.append({'kind': 'cross_side_message_renumber', 'name': name,
                              'ours': by_side['ours'][name], 'theirs': by_side['theirs'][name]})
    assert git('rev-parse', 'HEAD').decode().strip() == head
    assert git('status', '--porcelain=v1', '-uall', '-z') == status, 'Working tree status moved during scan'
    result = {'repo': str(repo), 'head': head, 'target': target, 'status_sha256': hashlib.sha256(status).hexdigest(),
              'source_hashes': source_hashes, 'field_counts': {k: len(v) for k,v in mappings.items()},
              'staged_source_hashes': staged_source_hashes, 'staged_verified': bool(overlay),
              'conflicts': conflicts, 'inherited_warnings': warnings, 'passed': not conflicts,
              'scope': 'lexical number audit only; protocol generation and both endpoint compilations still required'}
    path = pathlib.Path(args.out)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps({'head': head, 'target': target, 'field_counts': result['field_counts'],
                      'conflicts': len(conflicts), 'inherited_warnings': len(warnings), 'evidence': str(path)}))
    return 2 if conflicts else 0


if __name__ == '__main__':
    raise SystemExit(main())
