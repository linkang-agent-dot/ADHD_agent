"""Inspect downloaded WOS APK manifest and target holiday modules (no execution)."""
import hashlib
import json
import re
import struct
import zipfile
from pathlib import Path

ROOT = Path('D:/gamelab_cache/wos/probe_20261116')


def manifest_attributes(data):
    strings = []
    pos = struct.unpack_from('<H', data, 2)[0]
    while pos + 8 <= len(data):
        kind, head, size = struct.unpack_from('<HHI', data, pos)
        assert size >= head >= 8 and pos + size <= len(data), 'Invalid AXML chunk'
        if kind == 1:
            count, _, flags, start, _ = struct.unpack_from('<IIIII', data, pos + 8)
            for idx in range(count):
                off = pos + start + struct.unpack_from('<I', data, pos + head + 4 * idx)[0]
                if flags & 0x100:
                    def u8_length(at):
                        value = data[at]
                        return (((value & 127) << 8) | data[at + 1], at + 2) if value & 128 else (value, at + 1)
                    _, off = u8_length(off)
                    length, off = u8_length(off)
                    strings.append(data[off:off + length].decode('utf-8'))
                else:
                    length = struct.unpack_from('<H', data, off)[0]
                    off += 2
                    if length & 0x8000:
                        length = ((length & 0x7fff) << 16) | struct.unpack_from('<H', data, off)[0]
                        off += 2
                    strings.append(data[off:off + length * 2].decode('utf-16le'))
        elif kind == 0x102:
            name = struct.unpack_from('<I', data, pos + 20)[0]
            if strings[name] == 'manifest':
                astart, asize, count = struct.unpack_from('<HHH', data, pos + 24)
                output = {}
                for idx in range(count):
                    offset = pos + 16 + astart + asize * idx
                    _, key, raw = struct.unpack_from('<III', data, offset)
                    vtype = data[offset + 15]
                    value = struct.unpack_from('<I', data, offset + 16)[0]
                    output[strings[key]] = strings[raw] if raw != 0xffffffff else strings[value] if vtype == 3 else value
                return output
        pos += size
    raise ValueError('No manifest tag')


with zipfile.ZipFile(ROOT / 'base.apk') as archive:
    names = archive.namelist()
    manifest = archive.read('AndroidManifest.xml')
    out = ROOT / 'apk_extracted'
    out.mkdir(exist_ok=True)
    (out / 'AndroidManifest.xml').write_bytes(manifest)
    attrs = manifest_attributes(manifest)
    receipt = {'apk': str(ROOT / 'base.apk'), 'size': (ROOT / 'base.apk').stat().st_size,
               'sha256': hashlib.sha256((ROOT / 'base.apk').read_bytes()).hexdigest(),
               'zip_members': len(names), 'manifest': attrs,
               'selected_extract': str(out / 'AndroidManifest.xml'),
               'holiday_name_matches': [n for n in names if re.search('halloween|thanksgiving|christmas', n, re.I)],
               'limitation': 'base APK only; game assets and encrypted hot-update config are separate'}
    (ROOT / 'apk_inspection.json').write_text(json.dumps(receipt, ensure_ascii=False, indent=2), encoding='utf-8')
    print('APK', json.dumps(receipt, ensure_ascii=False))

modules = json.loads((ROOT / 'code_module_map.json').read_text(encoding='utf-8'))
term = re.compile(r'halloween|christmas|thanksgiving|trickortreat|pumpkin|lordskin', re.I)
matches = []
for key, info in modules.items():
    tokens = info.get('class_names', []) + list(info.get('keys', {})) + info.get('strings_head', [])
    found = sorted({s for s in tokens if isinstance(s, str) and term.search(s)})
    if found:
        matches.append({'hash': key, 'classes': info.get('class_names'), 'decompiled': info.get('decompiled'),
                        'lines': info.get('lines'), 'matches': found[:25]})
(ROOT / 'holiday_module_candidates.json').write_text(json.dumps(matches, ensure_ascii=False, indent=2), encoding='utf-8')
print('TARGET_MODULES', json.dumps(matches[:40], ensure_ascii=False, indent=2))
