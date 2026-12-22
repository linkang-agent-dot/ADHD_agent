# -*- coding: utf-8 -*-
"""把子代理交付的资源放进 worktree，生成 .meta（现役同槽位模板 + 新 GUID），并双写 Display/Path DK。
用法：python place_and_register_dk.py <worktree根> <spec.json> [--dry-run]
spec.json: [{"src": 绝对路径, "dst": "client/Assets/...", "dk": "DK_xxx" 或 null, "ns": "UI|Role|Item|Activity|Video" 或 null,
            "meta_tmpl": "client/Assets/...现役同槽位文件.meta"}]
规则：
- dst 已存在 => 报错退出（不覆盖任何已有文件）；.meta 已存在也不覆盖。
- .meta：抄模板，换 guid（uuid4，查全仓 meta 不重复），png 另换 spriteID。
- DK：Display_<ns>.asset 末尾追加；Path_<ns>.asset keys/values 两段同下标按字典序插入（不重排已有条目）。
- dk 名必须 = 'DK_' + 文件名去扩展名。
"""
import io, json, os, re, shutil, subprocess, sys, uuid, bisect

WT, SPEC = sys.argv[1], sys.argv[2]
DRY = '--dry-run' in sys.argv
spec = json.load(io.open(SPEC, encoding='utf-8'))
C = lambda rel: os.path.join(WT, rel)

existing_guids = set(subprocess.run(['git', '-C', WT, 'grep', '-h', '-o', '-E', '^guid: [0-9a-f]{32}', 'HEAD', '--', '*.meta'],
                                    capture_output=True, text=True).stdout.replace('guid: ', '').replace('HEAD:', '').split())
print('existing meta guids (sparse HEAD scope):', len(existing_guids))

def new_guid():
    while True:
        g = uuid.uuid4().hex
        if g not in existing_guids:
            existing_guids.add(g); return g

display_add, path_add, placed = {}, {}, []
for it in spec:
    src, dst = it['src'], it['dst']
    assert os.path.isfile(src), src
    assert not os.path.exists(C(dst)), f'已存在，拒绝覆盖: {dst}'
    assert not os.path.exists(C(dst) + '.meta'), f'meta 已存在: {dst}.meta'
    tmpl = io.open(C(it['meta_tmpl']), encoding='utf-8', newline='').read()
    g = new_guid()
    meta = re.sub(r'(?m)^guid: [0-9a-f]{32}', 'guid: ' + g, tmpl, count=1)
    meta = re.sub(r'(?m)^(\s*spriteID: )[0-9a-f]{32}', lambda m: m.group(1) + uuid.uuid4().hex, meta)
    if it.get('dk'):
        stem = os.path.splitext(os.path.basename(dst))[0]
        assert it.get('dk_free') or it['dk'] in ('DK_' + stem, 'DK_video_' + stem), (it['dk'], stem)  # 展示视频现役惯例 DK_video_<文件名>；礼包件照 honey 先例 DK 与文件名不同(dk_free)
        display_add.setdefault(it['ns'], []).append((it['dk'][3:], g))  # Display key = DK 去 DK_ 前缀
        path_add.setdefault(it['ns'], []).append((it['dk'], 'Assets/' + dst.split('client/Assets/', 1)[1]))
    placed.append((src, dst, meta, g))

def patch_display(ns, entries):
    p = C(f'client/Assets/Editor/Config/DisplayKey/Display_{ns}.asset')
    t = io.open(p, encoding='utf-8', newline='').read()
    for k, g in entries:
        assert f'  - key: {k}\n' not in t, f'Display_{ns} 已有 {k}'
    tm = re.search(r'(?m)^  - key: .*\n    type: (.*)\n', t)
    typ = tm.group(1).strip()
    add = ''.join(f'  - key: {k}\n    type: {typ}\n    desc: XMAS Dec 2026 {k}\n    guid: {g}\n    exportCode: 0\n' for k, g in entries)
    assert t.endswith('\n')
    return p, t + add

def patch_path(ns, entries):
    p = C(f'client/Assets/Res/Config/DisplayKey/Path_{ns}.asset')
    t = io.open(p, encoding='utf-8', newline='').read()
    lines = t.split('\n')
    ki = lines.index('    keys:'); vi = lines.index('    values:')
    keys = [l[6:] for l in lines[ki + 1:vi]]
    assert all(l.startswith('    - ') for l in lines[ki + 1:vi])
    vals = lines[vi + 1:]
    # values 段：每项两行 '    - key: X' / '      objPath: Y'
    vpairs = []
    i = 0
    while i < len(vals) and vals[i].startswith('    - key: '):
        assert vals[i + 1].startswith('      objPath:'), vals[i + 1]
        vpairs.append((vals[i], vals[i + 1])); i += 2
    tail = vals[i:]
    assert [a[len('    - key: '):] for a, _ in vpairs] == keys, f'Path_{ns} 现有 keys/values 不对齐'
    for dk, obj in sorted(entries):
        assert dk not in keys, f'Path_{ns} 已有 {dk}'
        pos = bisect.bisect_left(keys, dk)
        keys.insert(pos, dk); vpairs.insert(pos, (f'    - key: {dk}', f'      objPath: {obj}'))
    out = lines[:ki + 1] + [f'    - {k}' for k in keys] + ['    values:'] + [x for pr in vpairs for x in pr] + tail
    return p, '\n'.join(out)

writes = []
for ns, e in display_add.items():
    writes.append(patch_display(ns, e))
for ns, e in path_add.items():
    writes.append(patch_path(ns, e))

for src, dst, meta, g in placed:
    print(('DRY ' if DRY else '') + f'{dst}  guid={g}')
if DRY:
    print('dry-run; DK add:', {k: len(v) for k, v in path_add.items()}); sys.exit(0)
for src, dst, meta, g in placed:
    os.makedirs(os.path.dirname(C(dst)), exist_ok=True)
    shutil.copyfile(src, C(dst))
    io.open(C(dst) + '.meta', 'w', encoding='utf-8', newline='').write(meta)
for p, t in writes:
    io.open(p, 'w', encoding='utf-8', newline='').write(t)
print('placed', len(placed), 'DK add:', {k: len(v) for k, v in path_add.items()})
