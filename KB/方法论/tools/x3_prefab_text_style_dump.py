# -*- coding: utf-8 -*-
"""离线列出 Unity prefab 里每个 Text 节点的字色 / 字号 / Outline / Shadow（不占 Unity）。

用法: python x3_prefab_text_style_dump.py <prefab> [--filter 子串] [--images]
输出: 节点路径 | 文本 | 字色#RRGGBBAA | 字号 | Outline(色,距,启用) | Shadow(色,距,启用) [| Image sprite guid+色]
用途: 查「米色底上深色描边糊成一团」「浅字压亮底」这类可读性问题时一次扫全页，别逐个点 Inspector。
判组件类型靠 m_Script guid：Outline=e19747de3f5aca642ab2be37e372fb86，Shadow=cfabb0440166ab443bba8876756fdfa9（UGUI 内置）；
TFWText/TFWImage 等自定义类按字段特征认（有 m_FontData = 文本，有 m_Sprite = 图）。
"""
import argparse
import re
import sys

OUTLINE = 'e19747de3f5aca642ab2be37e372fb86'
SHADOW = 'cfabb0440166ab443bba8876756fdfa9'


def parse(path):
    txt = open(path, encoding='utf-8').read()
    docs = re.split(r'^--- !u!(\d+) &(-?\d+).*$', txt, flags=re.M)
    objs = {}
    for i in range(1, len(docs), 3):
        objs[docs[i + 1]] = (docs[i], docs[i + 2])
    return objs


def field(body, name):
    m = re.search(r'^\s*' + name + r':\s*(.*)$', body, flags=re.M)
    return m.group(1).strip() if m else None


def color(body, name='m_Color'):
    m = re.search(name + r':\s*\{r: ([\d.e-]+), g: ([\d.e-]+), b: ([\d.e-]+), a: ([\d.e-]+)\}', body)
    if not m:
        return None
    return '#' + ''.join('%02X' % round(float(x) * 255) for x in m.groups())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('prefab')
    ap.add_argument('--filter', default='')
    ap.add_argument('--images', action='store_true')
    a = ap.parse_args()
    objs = parse(a.prefab)
    go_name, go_comps, tr_go, tr_parent = {}, {}, {}, {}
    for fid, (cls, body) in objs.items():
        if cls == '1':
            go_name[fid] = field(body, 'm_Name')
            go_comps[fid] = re.findall(r'component: \{fileID: (-?\d+)\}', body)
        elif cls in ('4', '224'):
            g = re.search(r'm_GameObject: \{fileID: (-?\d+)\}', body)
            p = re.search(r'm_Father: \{fileID: (-?\d+)\}', body)
            tr_go[fid] = g.group(1) if g else None
            tr_parent[fid] = p.group(1) if p else '0'
    go_tr = {g: t for t, g in tr_go.items()}

    def path_of(go):
        parts = []
        t = go_tr.get(go)
        while t and t != '0' and t in tr_go:
            parts.append(go_name.get(tr_go[t], '?'))
            t = tr_parent.get(t)
        return '/'.join(reversed(parts))

    rows = []
    for go, comps in go_comps.items():
        text = img = None
        effects = []
        for c in comps:
            cls, body = objs.get(c, (None, ''))
            if cls != '114':
                continue
            sg = re.search(r'm_Script: \{fileID: -?\d+, guid: (\w+)', body)
            sg = sg.group(1) if sg else ''
            en = field(body, 'm_Enabled')
            if sg in (OUTLINE, SHADOW):
                effects.append('%s(%s,%s,%s)' % ('Outline' if sg == OUTLINE else 'Shadow', color(body, 'm_EffectColor'),
                                                 (field(body, 'm_EffectDistance') or '').replace(' ', ''), 'on' if en == '1' else 'OFF'))
            elif 'm_FontData' in body:
                t = field(body, 'm_Text') or ''
                fs = re.search(r'm_FontSize: (\d+)', body)
                text = (t[:24], color(body), fs.group(1) if fs else '?', en)
            elif 'm_Sprite' in body and a.images:
                sp = re.search(r'm_Sprite: \{fileID: (-?\d+)(?:, guid: (\w+))?', body)
                img = '%s %s' % ((sp.group(2) if sp else None) or 'none', color(body))
        if text or img:
            p = path_of(go)
            if a.filter and a.filter not in p:
                continue
            row = p
            if text:
                row += ' | %r | %s | %s%s' % (text[0], text[1], text[2], '' if text[3] == '1' else ' | TEXT_OFF')
            if effects:
                row += ' | ' + ' '.join(effects)
            if img:
                row += ' | IMG ' + img
            rows.append(row)
    for r in sorted(rows):
        print(r)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
