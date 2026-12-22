"""Append only new localization entries using the repository's real wire serializer."""
from pathlib import Path
import sys, json, csv, io, hashlib, re, subprocess, datetime
from google.protobuf import descriptor_pb2, descriptor_pool, message_factory

out = Path(__file__).parent
main = Path(r'C:\x3-project\client')
wt = Path(r'C:\x3p-wt-blackgold-skinpack-20261031')
skin = json.loads((out.parent / '皮肤配置_103603/新增文本_16语.json').read_text(encoding='utf-8-sig'))
pack = json.loads((out / '礼包文本_16语.json').read_text(encoding='utf-8-sig'))
languages = skin['languages']
assert all(len(pack[lang]) == len(pack['keys']) for lang in languages)
sys.path.insert(0, r'C:\x3-project\gdconfig\Tools\table_exporter')
from gen_i18n import serialize_string_string_map_in_order, validate_i18n_structure

# Wire contract read from gen_i18n.py and LocalizationMgr.cs: map<string,string> field 1.
fd = descriptor_pb2.FileDescriptorProto(name='blackgold_locale_probe.proto', package='blackgoldreview', syntax='proto3')
msg = fd.message_type.add(name='Locale')
entry = msg.nested_type.add(name='Entry')
entry.options.map_entry = True
entry.field.add(name='key', number=1, type=9, label=1)
entry.field.add(name='value', number=2, type=9, label=1)
msg.field.add(name='vals', number=1, type=11, label=3, type_name='.blackgoldreview.Locale.Entry')
pool = descriptor_pool.DescriptorPool()
pool.Add(fd)
Locale = message_factory.GetMessageClass(pool.FindMessageTypeByName('blackgoldreview.Locale'))

backup = out / '皮肤与媒体接入前备份/i18n'
backup.mkdir(parents=True, exist_ok=True)
records = []
for lang in languages:
    path = main / f'Assets/Res/Config/ProtoGen/i18n/{lang}.bytes'
    assert path.is_file()
    raw = path.read_bytes()
    old = Locale()
    old.ParseFromString(raw)
    additions = dict(zip(pack['keys'], pack[lang]))
    for row in skin['rows']:
        for key in row[0].split('|'):
            assert len(row) == 3 + len(languages), 'expected key/source/note + 16 locales'
            additions[key] = row[3 + languages.index(lang)]
    for key, value in additions.items():
        assert key not in old.vals or old.vals[key] == value, 'existing translation conflicts: ' + lang + ':' + key
    delta = {k: v for k, v in additions.items() if k not in old.vals}
    saved = backup / path.name
    assert not saved.exists()
    saved.write_bytes(raw)
    after = raw + serialize_string_string_map_in_order(delta.items())
    parsed = Locale()
    parsed.ParseFromString(after)
    assert all(parsed.vals[k] == v for k, v in old.vals.items())
    assert all(parsed.vals[k] == v for k, v in additions.items())
    assert len(parsed.vals) == len(old.vals) + len(delta)
    path.write_bytes(after)
    records.append({'language': lang, 'path': str(path), 'existing_entries_preserved': len(old.vals), 'added_keys': list(delta), 'sha256': hashlib.sha256(after).hexdigest()})

# Keep the production text change in our isolated checkout, never replace the live TSV.
rel = 'gdconfig/tsv/i18n/Text__Text.tsv'
text_path = wt / rel
if not text_path.is_file():
    result = subprocess.run(['git', '-C', str(wt), 'show', 'HEAD:' + rel], check=True, capture_output=True)
    text_path.parent.mkdir(parents=True, exist_ok=True)
    text_path.write_bytes(result.stdout)
raw = text_path.read_text(encoding='utf-8-sig')
rows = list(csv.reader(io.StringIO(raw), delimiter='\t'))
validate_i18n_structure(rows)
assert rows[0][3:19] == languages
existing = {key for row in rows[3:] if row for key in row[0].split('|')}
new_rows = [[key, '黑金皮肤礼包', '', *[pack[lang][i] for lang in languages]] for i, key in enumerate(pack['keys']) if key not in existing]
for row in skin['rows']:
    if not any(key in existing for key in row[0].split('|')):
        assert len(row) == 3 + len(languages)
        new_rows.append([row[0], '哈妮黑金皮肤', '', *row[3:]])
validate_i18n_structure(rows + new_rows)
addition = io.StringIO(newline='')
csv.writer(addition, delimiter='\t', lineterminator='\n').writerows(new_rows)
text_path.write_text(raw.rstrip('\r\n') + '\n' + addition.getvalue(), encoding='utf-8', newline='')

# Update only the checksum lines for our two local configuration rows and 16 locales.
md5_file = main / 'Assets/Res/Config/ProtoGen/AllTableDataMd5.txt'
raw = md5_file.read_bytes()
saved = out / '皮肤与媒体接入前备份/AllTableDataMd5.txt'
assert not saved.exists()
saved.write_bytes(raw)
newline = '\r\n' if b'\r\n' in raw else '\n'
lines = raw.decode('utf-8-sig').splitlines()
targets = ['HeroSkin.bytes', 'Item.bytes'] + ['i18n\\' + lang + '.bytes' for lang in languages]
changes = []
for name in targets:
    matches = [i for i, line in enumerate(lines) if line.split(' : ', 1)[0].replace('/', '\\') == name]
    assert len(matches) == 1, 'checksum line missing/duplicate: ' + name
    value = hashlib.md5((main / 'Assets/Res/Config/ProtoGen' / Path(name.replace('\\', '/'))).read_bytes()).hexdigest()
    i = matches[0]
    prefix = lines[i].split(' : ', 1)[0]
    lines[i] = prefix + ' : ' + value
    changes.append(name)
md5_file.write_bytes((newline.join(lines) + newline).encode('utf-8'))
(out / '本地语言接入记录.json').write_text(json.dumps({'at': datetime.datetime.now().astimezone().isoformat(), 'locales': records, 'checksum_lines_changed': changes, 'production_tsv': str(text_path), 'gsheet_status': 'pending: previously verified 401 invalid_grant; no upload claimed'}, ensure_ascii=False, indent=2), encoding='utf-8')
print('16 local languages: preserved every old entry; added only skin+pack keys. Production TSV prepared in own worktree; GSheet pending.')
