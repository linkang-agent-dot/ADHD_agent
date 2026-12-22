"""List node name -> sprite path (+ rect size) in a Unity prefab. usage: prefab_sprites.py <prefab> <assets_root> [name_regex]"""
import os
import re
import sys

prefab, root = sys.argv[1], sys.argv[2]
rx = re.compile(sys.argv[3]) if len(sys.argv) > 3 else None
text = open(prefab, encoding="utf-8").read()
docs = re.split(r"\n--- !u!", text)
names, sizes, sprites = {}, {}, {}
for d in docs:
    m = re.match(r"(\d+) &(\d+)", d)
    if not m:
        continue
    cls, fid = m.groups()
    if cls == "1":
        n = re.search(r"m_Name: (.*)", d)
        names[fid] = n.group(1).strip() if n else "?"
        continue
    g = re.search(r"m_GameObject: \{fileID: (\d+)\}", d)
    if not g:
        continue
    if cls == "224":
        s = re.search(r"m_SizeDelta: \{x: ([^,]+), y: ([^}]+)\}", d)
        sizes[g.group(1)] = s.groups() if s else None
    sp = re.search(r"m_Sprite: \{fileID: \d+, guid: (\w+)", d)
    if sp:
        sprites.setdefault(g.group(1), []).append(sp.group(1))

guids = {g for v in sprites.values() for g in v}
paths = {}
for dp, _, fs in os.walk(root):
    for f in fs:
        if f.endswith(".png.meta") or f.endswith(".psd.meta"):
            p = os.path.join(dp, f)
            with open(p, encoding="utf-8", errors="ignore") as fh:
                head = fh.read(200)
            m = re.search(r"guid: (\w+)", head)
            if m and m.group(1) in guids:
                paths[m.group(1)] = p[:-5].replace(root, "Assets/Res").replace("\\", "/")
for go, gl in sprites.items():
    nm = names.get(go, "?")
    if rx and not rx.search(nm):
        continue
    for g in gl:
        print(f"{nm}\tsize={sizes.get(go)}\t{paths.get(g, g)}")
