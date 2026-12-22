"""校验 Path_*.asset 的 keys 段与 values 段（- key:）一一对应。用法：python path_parallel.py <client 根>"""
import io, re, glob, os, sys
root = sys.argv[1]
bad = 0
for f in sorted(glob.glob(os.path.join(root, 'Assets/Res/Config/DisplayKey/Path_*.asset'))):
    s = io.open(f, encoding='utf-8').read().replace('\r\n', '\n')
    ks = re.search(r'\n    keys:\n((?:    - [^\n]*\n)*)', s)
    keys = [l[6:] for l in ks.group(1).split('\n') if l]
    vals = re.findall(r'\n    - key: ([^\n]*)', s)
    ok = keys == vals
    bad += not ok
    print(os.path.basename(f), len(keys), len(vals), 'PARALLEL' if ok else 'MISMATCH')
sys.exit(1 if bad else 0)
