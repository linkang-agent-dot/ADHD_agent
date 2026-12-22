"""Integrate reviewed media and add ONLY two approved rows to local runtime binaries.

The full remote Item/HeroSkin binaries differ from live WIP. Never replace them.
Production TSV remains owned by MR !4797; these are backed-up local test overlays.
"""
from pathlib import Path
import sys, json, shutil, hashlib, importlib, datetime

out = Path(__file__).parent
case = out.parent
main = Path(r'C:\x3-project\client')
owner = Path(r'E:\x3p-wt-honey-blackgold-skin-20261031')
backup = out / '皮肤与媒体接入前备份'
backup.mkdir(exist_ok=True)
contract = json.loads((case / '皮肤配置_103603/skin_contract.json').read_text(encoding='utf-8-sig'))
records = []
entries = []
for asset in contract['assets']:
    rel = Path(asset['path'])
    src = owner / 'client' / rel
    dst = main / rel
    assert src.is_file() and Path(str(src) + '.meta').is_file()
    assert hashlib.sha256(src.read_bytes()).hexdigest() == asset['sha256']
    assert not dst.exists(), 'existing target, inspect before replacing: ' + str(dst)
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, dst)
    shutil.copyfile(str(src) + '.meta', str(dst) + '.meta')
    entries.append({'type': 'Role', 'key': asset['key'], 'source_key': asset['display_key'], 'path': asset['path'], 'guid': asset['guid']})
    records.append({'path': str(dst), 'from_mr': 4797, 'sha256': asset['sha256']})

for source, rel, kind, key in [
    ('交付_换装加舞蹈/HoneyBlackGold_DressingAndCheer.mp4', 'Assets/Res/Video/BlackGoldSkinPack/HoneyBlackGold_DressingAndCheer.mp4', 'Video', 'video_skin_pack_honey_blackgold'),
    ('交付_换装加舞蹈/HoneyBlackGold_Cover.png', 'Assets/Res/UI/Spirits/BlackGoldSkinPack/HoneyBlackGold_Cover.png', 'Other', 'img_skin_pack_honey_blackgold_cover'),
]:
    src, dst = case / source, main / rel
    assert src.is_file() and not dst.exists()
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, dst)
    entries.append({'type': kind, 'key': 'DK_' + key, 'source_key': key, 'path': rel, 'guid': None})
    records.append({'path': str(dst), 'source': str(src), 'sha256': hashlib.sha256(dst.read_bytes()).hexdigest()})

sys.path.insert(0, str(owner / 'gdconfig/temp_dev/python_pb'))
for name, target in [('HeroSkin', 103603), ('Item', 5303603)]:
    module = importlib.import_module(name + '_pb2')
    cls = getattr(module, 'C' + name)
    dst = main / f'Assets/Res/Config/ProtoGen/{name}.bytes'
    before = dst.read_bytes()
    a, b = cls(), cls()
    a.ParseFromString(before)
    b.ParseFromString((owner / f'gdconfig/temp_dev/ProtoGen/{name}.bytes').read_bytes())
    assert target not in a.Configs
    old_rows = {i: row.SerializeToString() for i, row in a.Configs.items()}
    a.Configs[target].CopyFrom(b.Configs[target])
    a.CfgCount = len(a.Configs)
    if name == 'HeroSkin':
        assert 1036 in a.GroupInfos
        assert target not in a.GroupInfos[1036].Vals
        a.GroupInfos[1036].Vals.append(target)
    assert all(a.Configs[i].SerializeToString() == data for i, data in old_rows.items())
    assert len(a.Configs) == len(old_rows) + 1
    saved = backup / (name + '.bytes')
    assert not saved.exists()
    saved.write_bytes(before)
    after = a.SerializeToString()
    dst.write_bytes(after)
    records.append({'path': str(dst), 'local_runtime_overlay_only': True, 'added_id': target, 'existing_rows_preserved': len(old_rows), 'backup': str(saved), 'before_sha256': hashlib.sha256(before).hexdigest(), 'sha256': hashlib.sha256(after).hexdigest()})

(out / 'DK注册条目.json').write_text(json.dumps(entries, ensure_ascii=False, indent=2), encoding='utf-8')
(out / '皮肤媒体接入记录.json').write_text(json.dumps({'at': datetime.datetime.now().astimezone().isoformat(), 'records': records, 'production_config_source': 'MR !4797; no main TSV writes'}, ensure_ascii=False, indent=2), encoding='utf-8')
print('Integrated 3 reviewed role sprites, video+cover; local config overlay added only 103603/5303603, preserved all existing rows.')
