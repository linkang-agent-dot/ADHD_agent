# -*- coding: utf-8 -*-
"""x3_prefab_conflict_union.py -- Unity prefab(YAML) rebase/merge 冲突「并集」解法（2026-09-14 挖孔主界面实战固化）

场景：我和同事都在同一个 prefab 上**追加节点**（我加 IntroGuide/ToolCol 重排，同事追加 6 个特效嵌套 prefab），
git 三方合并后只剩 3 类冲突：①某父节点 m_Children 列表两边各加了几项 ②文件尾两边各追加了一大段文档。
这两类都不是"二选一"，而是"两边都要"。手改上千行 YAML 必翻车，用这个脚本：

  python x3_prefab_conflict_union.py <带冲突标记的 .prefab> [--upstream-rev <sha>]

做的事：
  1. 每个 <<<<<<< / ======= / >>>>>>> 冲突段 → 两侧行并集（HEAD 侧在前，我侧去掉与 HEAD 重复的行）。
  2. 父子一致性重建：以每个 RectTransform 的 m_Father 为真值，重建各父节点的 m_Children（保序 + 补漏 + 剔除父不匹配）。
     ☠ 关键坑：嵌套 prefab 的 RectTransform 是 `--- !u!224 &id stripped`，**没有 m_Father**，父在 PrefabInstance 的
     m_TransformParent 里；不识别它就会把同事的特效节点从父列表里全删掉（本人第一版就这么翻的）。
  3. 若给 --upstream-rev，被剔除/补回的嵌套节点按上游版本里的兄弟位置插回（渲染顺序尽量不变）。
  4. 收口自检：fileID 无重复；每个 stripped RT 都在其父 children 里。
用完再跑 `x3_prefab_yaml_edit.py` 的 Prefab.check()/dump() 目测树。
"""
import re, sys, subprocess

def docs_of(t):
    ds = [(m.start(), m.group(1), m.group(2), bool(m.group(3))) for m in re.finditer(r'^--- !u!(\d+) &(\d+)( stripped)?', t, re.M)]
    return [(pos, ty, fid, st, (ds[i + 1][0] if i + 1 < len(ds) else len(t))) for i, (pos, ty, fid, st) in enumerate(ds)]

def parents(t):
    """fid -> parent fid，普通 RT 看 m_Father，stripped RT 走 PrefabInstance.m_TransformParent"""
    ds = docs_of(t); pi = {}; res = {}
    for pos, ty, fid, st, end in ds:
        if ty == '1001':
            m = re.search(r'm_TransformParent: \{fileID: (\d+)\}', t[pos:end]); pi[fid] = m.group(1) if m else None
    for pos, ty, fid, st, end in ds:
        if ty != '224': continue
        body = t[pos:end]
        if st:
            m = re.search(r'm_PrefabInstance: \{fileID: (\d+)\}', body)
            if m and pi.get(m.group(1)): res[fid] = pi[m.group(1)]
        else:
            m = re.search(r'm_Father: \{fileID: (\d+)\}', body)
            if m and m.group(1) != '0': res[fid] = m.group(1)
    return res

def children_of(t, fid):
    m = re.search(r'--- !u!224 &' + fid + r'\n(?:(?!--- ).*\n)*?  m_Children:\n((?:  - \{fileID: \d+\}\n)*)', t)
    return re.findall(r'fileID: (\d+)', m.group(1)) if m else None

def set_children(t, fid, lst):
    new = '  m_Children:\n' + ''.join(f'  - {{fileID: {x}}}\n' for x in lst)
    return re.subn(r'(--- !u!224 &' + fid + r'\n(?:(?!--- ).*\n)*?)  m_Children:\n(?:  - \{fileID: \d+\}\n)*', lambda m: m.group(1) + new, t, count=1)[0]

def main():
    if len(sys.argv) < 2 or sys.argv[1].startswith('-'):
        print(__doc__); sys.exit(1)
    path = sys.argv[1]
    up = None
    if '--upstream-rev' in sys.argv:
        rev = sys.argv[sys.argv.index('--upstream-rev') + 1]
        up = subprocess.run(['git', 'show', f'{rev}:{path}'], capture_output=True, text=True, encoding='utf-8').stdout
    s = open(path, encoding='utf-8').read()
    lines = s.split('\n'); out = []; i = 0; n = 0
    while i < len(lines):
        if lines[i].startswith('<<<<<<< '):
            j = i + 1; head = []
            while not lines[j].startswith('======='): head.append(lines[j]); j += 1
            k = j + 1; mine = []
            while not lines[k].startswith('>>>>>>> '): mine.append(lines[k]); k += 1
            out += head + [l for l in mine if l not in head]; i = k + 1; n += 1
            print(f'conflict {n}: head {len(head)} + mine {len(mine)}')
        else:
            out.append(lines[i]); i += 1
    s = '\n'.join(out)
    par = parents(s); kids = {}
    for c, f in par.items(): kids.setdefault(f, []).append(c)
    for f in list(kids):
        cur = children_of(s, f)
        if cur is None: continue
        want = [c for c in cur if par.get(c) == f]
        missing = [c for c in kids[f] if c not in cur]
        for c in missing:
            pos = len(want)
            if up:
                upc = children_of(up, f) or []
                if c in upc:
                    prev = [x for x in upc[:upc.index(c)] if x in want]
                    pos = want.index(prev[-1]) + 1 if prev else 0
            want.insert(pos, c)
        if want != cur:
            print('  children rebuilt on', f, 'dropped', [c for c in cur if c not in want], 'added', missing)
            s = set_children(s, f, want)
    open(path, 'w', encoding='utf-8', newline='').write(s)
    ids = re.findall(r'^--- !u!\d+ &(\d+)', s, re.M)
    bad = [c for c, f in parents(s).items() if c not in (children_of(s, f) or [])]
    print('docs', len(ids), 'dup fileID', len(ids) - len(set(ids)), 'unlinked RT', bad)

if __name__ == '__main__':
    main()
