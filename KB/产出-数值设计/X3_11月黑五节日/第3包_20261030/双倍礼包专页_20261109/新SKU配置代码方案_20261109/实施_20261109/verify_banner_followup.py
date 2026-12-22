from pathlib import Path
import csv, json, sys, hashlib, shutil

root = Path(r'C:\x3p-wt-bf-coupon-3740-df-20261109')
impl = Path(__file__).parent
key = 'TXT_ActvOnline_ActvDesc_103741'
with (root / 'gdconfig/tsv/i18n/Text__Text.tsv').open(encoding='utf-8-sig', newline='') as stream:
    rows = list(csv.reader(stream, delimiter='\t'))
row = next(r for r in rows if r and r[0] == key)
langs = {lang: row[i] for i, lang in enumerate(rows[0]) if lang and i >= 3}
assert len(langs) == 16 and all(langs.values())
sys.path.insert(0, str(root / 'gdconfig/temp_dev/python_pb'))
import CustomMessage_pb2, ActvOnline_pb2
ao = ActvOnline_pb2.CActvOnline()
generated = root / 'gdconfig/temp_dev/ProtoGen'
ao.ParseFromString((generated / 'ActvOnline.bytes').read_bytes())
assert 103741 in ao.Configs
ao_unchanged = (root / 'client/Assets/Res/Config/ProtoGen/ActvOnline.bytes').read_bytes() == (generated / 'ActvOnline.bytes').read_bytes()
assert ao_unchanged
for lang, value in langs.items():
    msg = CustomMessage_pb2.CDictStringStringInnerMessage()
    msg.ParseFromString((generated / 'i18n' / f'{lang}.bytes').read_bytes())
    assert msg.Vals[key] == value, (lang, 'key/value mismatch')
source = root / 'client/Assets/Scripts/UI/Actv/UIActvGiftCouponShop.cs'
assert 'mDesc.text = "TXT_GiftCoupon_ShopDesc_3740"' not in source.read_text(encoding='utf-8')
log = (impl / 'config/export_banner.log').read_text(encoding='utf-8')
assert 'EXIT_CODE=0' in log and 'InputPath: ' + str(root / 'gdconfig/tsv') in log
assert 'generate localization bytes success' in log
files = json.loads((impl / 'config/file_manifest.json').read_text(encoding='utf-8'))
copied = []
for entry in files:
    path = entry['path']
    prefix = 'client/Assets/Res/Config/ProtoGen/'
    if path.startswith(prefix) and not path.endswith('.meta'):
        src, dst = generated / path[len(prefix):], root / path
        assert src.exists(), src
        if dst.read_bytes() != src.read_bytes():
            shutil.copyfile(src, dst)
            copied.append(path)
assert len(copied) == 17, len(copied)
for name, field in [('client_delivery_manifest.json', 'files'), ('gui-evidence.json', 'targets')]:
    path = impl / name
    manifest = json.loads(path.read_text(encoding='utf-8'))
    assert isinstance(manifest[field], dict)
    for p in manifest[field]:
        file = Path(p) if Path(p).is_absolute() else root / p
        manifest[field][p] = hashlib.sha256(file.read_bytes()).hexdigest()
    manifest['banner_followup'] = 'AO103741.ActvDesc -> TXT_ActvOnline_ActvDesc_103741; native UIHelper binding, no local override; runtime pending'
    path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding='utf-8')
receipt = json.loads((impl / 'build/client_compile_receipt.json').read_text(encoding='utf-8'))
assert receipt['exit_code'] == 0 and receipt['compiler_exit_code'] == 0
result = dict(ao=103741, field='ActvDesc', text_key=key, cn=row[3], languages=list(langs), decoded_language_packages=16, copied_files=copied, export_exit_code=0, client_compile_exit_code=0, runtime='pending shared Unity', ao_binary_unchanged=ao_unchanged, binding='CActvOnlineCfg.ActvDesc computed localized key -> UIHelper.SetActivityBaseInfo -> mDesc')
(impl / 'config/banner_validation.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps(result, ensure_ascii=False))
