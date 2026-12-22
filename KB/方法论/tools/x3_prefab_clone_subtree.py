# -*- coding: utf-8 -*-
"""把一个 prefab 里的 UI 子树（GameObject+RectTransform+组件）原样克隆进另一个 prefab 的指定父节点下，fileID 全部换新。
用法：
  python x3_prefab_clone_subtree.py <src.prefab> <src节点路径> <dst.prefab> <dst父节点路径> <新名字> [--inactive]
节点路径从 prefab 根名开始写，如 ActvTaskTemplate/bg 或 UIChainPack/Root/.../Discount。
限制：子树里不能有嵌套 prefab 实例（遇到直接报错）；子树内部引用会重映射，外部 guid 引用（sprite/字体/脚本）原样保留。
写回保持原换行符；只追加新文档 + 改父节点 m_Children 一处。
"""
import random, re, sys

def load(path):
    b = open(path, 'rb').read()
    nl = '\r\n' if b'\r\n' in b else '\n'
    s = b.decode('utf-8')
    head_end = s.index('--- !u!')
    parts = re.split(r'(?m)^(--- !u!\d+ &-?\d+.*)$', s[head_end:])
    docs = []  # (header, body, cls, fid)
    for i in range(1, len(parts), 2):
        m = re.match(r'--- !u!(\d+) &(-?\d+)', parts[i])
        docs.append([parts[i], parts[i + 1], m.group(1), m.group(2)])
    return s[:head_end], docs, nl

def index(docs):
    byid = {d[3]: d for d in docs}
    name, comps, go_tr, tr_go, children, father = {}, {}, {}, {}, {}, {}
    for h, b, c, f in docs:
        if c == '1':
            m = re.search(r'm_Name: (.*)', b); name[f] = m.group(1).strip() if m else '?'
            comps[f] = re.findall(r'component: \{fileID: (-?\d+)\}', b)
        if c in ('224', '4'):
            m = re.search(r'm_GameObject: \{fileID: (-?\d+)\}', b)
            if not m: continue
            go_tr[m.group(1)] = f; tr_go[f] = m.group(1)
            seg = b.split('m_Children:')[1].split('m_Father')[0] if 'm_Children:' in b else ''
            children[f] = re.findall(r'\{fileID: (-?\d+)\}', seg)
            father[f] = re.search(r'm_Father: \{fileID: (-?\d+)\}', b).group(1)
    return byid, name, comps, go_tr, tr_go, children, father

def find(docs, path):
    byid, name, comps, go_tr, tr_go, children, father = index(docs)
    segs = path.split('/')
    roots = [t for t, fa in father.items() if fa == '0' and name.get(tr_go[t]) == segs[0]]
    if len(roots) != 1: raise SystemExit('root not unique: %s %d' % (segs[0], len(roots)))
    cur = roots[0]
    for sname in segs[1:]:
        hits = [c for c in children[cur] if c in tr_go and name.get(tr_go[c]) == sname]
        if len(hits) != 1: raise SystemExit('path seg %s hits %d (nested prefab or dup?)' % (sname, len(hits)))
        cur = hits[0]
    return cur

def main():
    a = sys.argv[1:]
    src, spath, dst, dpath, newname = a[:5]
    inactive = '--inactive' in a
    _, sdocs, _ = load(src)
    dhead, ddocs, nl = load(dst)
    sb = index(sdocs); byid, name, comps, go_tr, tr_go, children, father = sb
    root_tr = find(sdocs, spath)
    ids = []
    def walk(t):
        if t not in tr_go: raise SystemExit('nested prefab instance inside subtree: ' + t)
        g = tr_go[t]; ids.append(g); ids.extend(comps[g])
        for c in children[t]: walk(c)
    walk(root_tr)
    used = {d[3] for d in ddocs}
    remap = {}
    for i in ids:
        while True:
            n = str(random.randint(10 ** 17, 9 * 10 ** 18))
            if n not in used and n not in remap.values(): break
        remap[i] = n
    parent_tr = find(ddocs, dpath)
    new_docs = []
    for i in ids:
        h, b, c, f = byid[i]
        h2 = h.replace('&' + f, '&' + remap[f], 1)
        def sub(m):
            return '{fileID: ' + remap.get(m.group(1), m.group(1)) + m.group(2)
        b2 = re.sub(r'\{fileID: (-?\d+)(\}|,)', sub, b)
        if f == root_tr:
            b2 = re.sub(r'm_Father: \{fileID: -?\d+\}', 'm_Father: {fileID: %s}' % parent_tr, b2)
        if f == tr_go[root_tr]:
            b2 = re.sub(r'm_Name: .*', 'm_Name: ' + newname, b2, count=1)
            if inactive: b2 = re.sub(r'm_IsActive: \d', 'm_IsActive: 0', b2)
        for k in ('m_CorrespondingSourceObject', 'm_PrefabInstance', 'm_PrefabAsset'):
            b2 = re.sub(k + r': \{fileID: -?\d+(, guid: \w+, type: \d+)?\}', k + ': {fileID: 0}', b2)
        new_docs.append([h2, b2, c, remap[f]])
    # 父节点 m_Children 追加
    pd = next(d for d in ddocs if d[3] == parent_tr)
    body = pd[1]
    if re.search(r'm_Children: \[\]', body):
        body = body.replace('m_Children: []', 'm_Children:' + nl + '  - {fileID: %s}' % remap[root_tr], 1)
    else:
        # ☠ 插在「m_Father 那一行的行首」，不是 'm_Father:' 这几个字前面——否则前导两个空格被挤走，
        # 父节点 RectTransform 的 m_Father 及后面所有键跑出缩进，Unity 读成默认 100x100（2026-11-17 实机撞：领券页列表塌成一条）
        i0 = body.index('m_Children:'); i1 = body.index(nl + '  m_Father:', i0) + len(nl)
        body = body[:i1] + '  - {fileID: %s}' % remap[root_tr] + nl + body[i1:]
    pd[1] = body
    out = dhead + ''.join(h + b for h, b, c, f in ddocs + new_docs)
    if not out.endswith(nl): out += nl
    # 新文档 body 换行符统一
    out = out.replace('\r\n', '\n').replace('\n', nl)
    import re as _re
    assert not _re.search(r'(?m)^m_Father:', out) and not _re.search(r'(?m)^    - \{fileID: -?\d+\}\n  m_Father', out), 'indent broken'
    open(dst, 'wb').write(out.encode('utf-8'))
    print('cloned %d docs, new root transform %s, gameobject %s' % (len(new_docs), remap[root_tr], remap[tr_go[root_tr]]))

if __name__ == '__main__':
    main()
