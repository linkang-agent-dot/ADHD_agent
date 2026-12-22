from pathlib import Path
import json, hashlib, shutil, datetime

main = Path(r'C:\x3-project\client')
wt = Path(r'C:\x3p-wt-blackgold-skinpack-20261031\client')
out = Path(__file__).parent
backup = out / '接入前备份'
backup.mkdir(exist_ok=True)
newfiles = ['Assets/Scripts/UI/Package/UIBlackGoldSkinPack.cs', 'Assets/Scripts/UI/Package/UIBlackGoldSkinPack.cs.meta', 'Assets/GameMainLogicEditor/Tools/BlackGoldSkinPackBuilder.cs', 'Assets/GameMainLogicEditor/Tools/BlackGoldSkinPackBuilder.cs.meta']
for rel in newfiles:
    assert (wt / rel).is_file(), rel
    assert not (main / rel).exists(), 'target exists ' + rel

changes = {}
p = main / 'Assets/Scripts/CSShared/Game/Const/GiftConst.cs'
raw = p.read_bytes()
nl = '\r\n' if b'\r\n' in raw else '\n'
s = raw.decode('utf-8-sig').replace('\r\n', '\n')
a = '        public static readonly Dictionary<int, Type> PackTableUIType = new()'
assert s.count(a) == 1
s = s.replace(a, '        // 黑金皮肤活动绑定单礼包，沿用直购支付与Pack.UIType分流。\n        public const int PACK_TABLE_UI_TYPE_BLACK_GOLD_SKIN = 6;\n' + a)
a = '            { PACK_TABLE_UI_TYPE_PACK_MECHA_Staircase, typeof(UIMechaStaircasePack) },'
assert s.count(a) == 1
s = s.replace(a, a + '\n            { PACK_TABLE_UI_TYPE_BLACK_GOLD_SKIN, typeof(UIBlackGoldSkinPack) },')
changes[p] = (raw, s.replace('\n', nl).encode('utf-8'))

p = main / 'Assets/Scripts/Entity/Player/Activity/ActivityMeta.cs'
raw = p.read_bytes()
s = raw.decode('utf-8-sig').replace('\r\n', '\n')
nl = '\r\n' if b'\r\n' in raw else '\n'
idx = s.index('        public Type GetActivityUIType(long activityId, bool checkActvEndShowTime = false)')
end = s.index('\n        }', idx) + len('\n        }')
method = s[idx:end]
a = '            if (!mTriggerConditions.ContainsKey(cfg.ActvType))\n            {\n                return null;\n            }'
assert method.count(a) == 1
meta = json.loads((out.parent / '代码实现_20261031/代码编译.json').read_text(encoding='utf-8-sig'))
guard = meta['activity_guard_overlay']['guard_text']
method = method.replace(a, '            if (!mTriggerConditions.ContainsKey(cfg.ActvType))\n            {\n' + guard + '                return null;\n            }', 1)
changes[p] = (raw, (s[:idx] + method + s[end:]).replace('\n', nl).encode('utf-8'))

report = {'at': datetime.datetime.now().astimezone().isoformat(), 'branch': 'local/bf-df11-merge-20261027', 'files': []}
for p, (old, new) in changes.items():
    dest = backup / p.name
    assert not dest.exists()
for p, (old, new) in changes.items():
    dest = backup / p.name
    dest.write_bytes(old)
    p.write_bytes(new)
    report['files'].append({'path': str(p), 'before_sha256': hashlib.sha256(old).hexdigest(), 'after_sha256': hashlib.sha256(new).hexdigest(), 'backup': str(dest)})
for rel in newfiles:
    shutil.copyfile(wt / rel, main / rel)
    report['files'].append({'path': str(main / rel), 'copied_from': str(wt / rel), 'after_sha256': hashlib.sha256((main / rel).read_bytes()).hexdigest()})
(out / '接入变更.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
print('Integrated', len(report['files']), 'files; existing changes preserved.')
