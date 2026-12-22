# P2 → X3 特效搬运依赖闭包：从起点资源出发，按 guid 递归，X3（origin/dev_festival）已有同 guid 的跳过，缺的列出 P2 源路径 → X3 目标路径
import json, os, re, subprocess, sys
P2 = 'E:/P2/client/client'
X3 = 'C:/x3-project'
START = sys.argv[1:]  # P2 相对 Assets 路径


def git_guid_index(repo, ref, prefix):
    out = subprocess.run(['git', '-C', repo, 'grep', '-h', '-n', '-o', '^guid: [0-9a-f]*', ref, '--', prefix + '*.meta'], capture_output=True, text=True, encoding='utf-8', errors='replace').stdout
    return out


def x3_has(g):
    r = subprocess.run(['git', '-C', X3, 'grep', '-l', 'guid: ' + g, 'origin/dev_festival', '--', '*.meta'], capture_output=True, text=True, encoding='utf-8', errors='replace').stdout
    return bool(r.strip())


def p2_path(g):
    r = subprocess.run(['git', '-C', P2, 'grep', '-l', 'guid: ' + g, 'HEAD', '--', '*.meta'], capture_output=True, text=True, encoding='utf-8', errors='replace').stdout.strip().split('\n')
    r = [x.split(':', 1)[-1] for x in r if x]
    return r[0][:-5] if r else None   # 去 .meta


def map_path(p):
    q = p.replace('Assets/P2/Res/', 'Assets/Res/')
    q = q.replace('Assets/Res/Effect/Prefab/CityBuilding/', 'Assets/Res/Effect/')
    q = q.replace('Assets/Res/Effect/Prefab/CitySpecialEffect/', 'Assets/Res/Effect/')
    return 'client/' + q


TEXT_EXT = ('.prefab', '.mat', '.asset', '.controller', '.anim')
todo = list(START)
seen, missing, notfound = set(), {}, []
while todo:
    p = todo.pop()
    if p in seen:
        continue
    seen.add(p)
    full = os.path.join(P2, p)
    if not p.lower().endswith(TEXT_EXT) or not os.path.exists(full):
        continue
    txt = open(full, encoding='utf-8', errors='replace').read()
    for g in set(re.findall(r'guid: ([0-9a-f]{32})', txt)):
        if g in missing or x3_has(g):
            continue
        sp = p2_path(g)
        if sp is None:
            notfound.append((g, p))
            continue
        missing[g] = (sp, map_path(sp))
        todo.append(sp)
json.dump({'missing': missing, 'notfound': notfound}, open(os.path.join(os.path.dirname(__file__), 'p2_fx_closure.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('missing', len(missing), 'notfound(builtin/script?)', len(notfound))
for g, (s, d) in sorted(missing.items(), key=lambda x: x[1][1]):
    print(g[:8], d)
for g, p in notfound[:10]:
    print('NOTFOUND', g, 'ref by', p[-60:])
