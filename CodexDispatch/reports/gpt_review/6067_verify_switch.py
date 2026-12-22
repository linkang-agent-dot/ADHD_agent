import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import urllib.parse
import urllib.request

sys.stdout.reconfigure(encoding='utf-8')
ROOT = Path(__file__).parent
HEAD = '18e9d3b546db5ca26a61328fed2f1a394570157a'
MERGE = 'ac290cf459024ffb0ccb38a313ab385128a7915d'

def read(revision, path):
    result = subprocess.run(['git', '-C', 'C:/x3-project', 'show', f'{revision}:{path}'], capture_output=True)
    if result.returncode == 0:
        return result.stdout
    encoded_path = urllib.parse.quote(path, safe='')
    url = f'https://git.tap4fun.com/api/v4/projects/2859/repository/files/{encoded_path}/raw?ref={revision}&lfs=true'
    request = urllib.request.Request(url, headers={'PRIVATE-TOKEN': os.environ['GITLAB_TAP4FUN_TOKEN']})
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.read()

def varint(blob, position):
    value = shift = 0
    while position < len(blob) and shift < 70:
        b = blob[position]
        position += 1
        value |= (b & 127) << shift
        if not b & 128:
            return value, position
        shift += 7
    raise ValueError('invalid varint')

def fields(blob):
    position = 0
    result = {}
    while position < len(blob):
        tag, position = varint(blob, position)
        field, wire = tag >> 3, tag & 7
        assert field > 0
        if wire == 0:
            value, position = varint(blob, position)
        elif wire == 2:
            length, position = varint(blob, position)
            value = blob[position:position + length]
            assert len(value) == length
            position += length
        elif wire in (1, 5):
            length = 8 if wire == 1 else 4
            value = blob[position:position + length]
            assert len(value) == length
            position += length
        else:
            raise ValueError(f'unsupported wire type {wire}')
        result.setdefault(field, []).append(value)
    return result

output = {'head': HEAD, 'merge_commit': MERGE, 'revisions': []}
for revision in (HEAD, MERGE):
    tsv_path = 'gdconfig/tsv/CardGallaryBook__CardGallaryBook.tsv'
    raw = read(revision, tsv_path)
    lines = raw.decode('utf-8-sig').splitlines()
    header_index = next(i for i, line in enumerate(lines) if line.startswith('Id\tComment\t'))
    header = lines[header_index].split('\t')
    tsv_rows = []
    for line in lines[header_index + 1:]:
        if not line.strip():
            continue
        values = line.split('\t')
        assert len(values) == len(header)
        row = dict(zip(header, values))
        tsv_rows.append({k: row[k] for k in ('Id', 'PrestigeOpen', 'PrestigeMaxRounds')})
    bytes_path = 'client/Assets/Res/Config/ProtoGen/CardGallaryBook.bytes'
    blob = read(revision, bytes_path)
    if blob.startswith(b'version https://git-lfs'):
        pointer = blob.decode('ascii').splitlines()
        oid = next(line.split('sha256:', 1)[1] for line in pointer if line.startswith('oid '))
        size = int(next(line.split()[1] for line in pointer if line.startswith('size ')))
        common = subprocess.run(['git', '-C', 'C:/x3-project', 'rev-parse', '--git-common-dir'], capture_output=True, text=True, encoding='utf-8', errors='replace', check=True).stdout.strip()
        common = (Path('C:/x3-project') / common).resolve()
        object_path = common / 'lfs' / 'objects' / oid[:2] / oid[2:4] / oid
        if object_path.is_file():
            blob = object_path.read_bytes()
        else:
            encoded_path = urllib.parse.quote(bytes_path, safe='')
            url = f'https://git.tap4fun.com/api/v4/projects/2859/repository/files/{encoded_path}/raw?ref={revision}&lfs=true'
            request = urllib.request.Request(url, headers={'PRIVATE-TOKEN': os.environ['GITLAB_TAP4FUN_TOKEN']})
            with urllib.request.urlopen(request, timeout=30) as response:
                blob = response.read()
            (ROOT / f'6067_{revision[:8]}_CardGallaryBook.bytes').write_bytes(blob)
        assert len(blob) == size and hashlib.sha256(blob).hexdigest() == oid
    book_table = fields(blob)
    binary_rows = []
    for entry_blob in book_table.get(2, []):
        entry = fields(entry_blob)
        record = fields(entry[2][0])
        binary_rows.append({'Id': entry[1][0], 'PrestigeOpen': record.get(16, [0])[0], 'PrestigeMaxRounds': record.get(17, [0])[0]})
    assert book_table[1][0] == len(binary_rows) == len(tsv_rows)
    assert {int(row['Id']): int(row['PrestigeOpen'] or 0) for row in tsv_rows} == {row['Id']: row['PrestigeOpen'] for row in binary_rows}
    assert all(row['PrestigeOpen'] == 0 for row in binary_rows)
    record = {'revision': revision, 'tsv_sha256': hashlib.sha256(raw).hexdigest(), 'bytes_sha256': hashlib.sha256(blob).hexdigest(), 'bytes_size': len(blob), 'tsv': tsv_rows, 'binary': binary_rows, 'all_off': True}
    output['revisions'].append(record)
changed_path = 'server/GameServer.Hotfix/PlayerMeta/ShopCardGallery/ShopCardGalleryMeta.Prestige.cs'
merged_source = read(MERGE, changed_path)
assert merged_source == (ROOT / '6067_source' / changed_path).read_bytes()
output['merged_changed_source_sha256'] = hashlib.sha256(merged_source).hexdigest()
output['merged_changed_source_matches_head'] = True
(ROOT / '6067_switch_evidence.json').write_text(json.dumps(output, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps(output, ensure_ascii=False, indent=2))
