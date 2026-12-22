#!/usr/bin/env python
# -*- coding: utf-8 -*-
r"""
x3_prefab_rect_dump.py —— 按节点路径查/核对 Unity prefab 里的 RectTransform 尺寸位置锚点 + 字号

## 为什么需要它
调 UI「偏大偏小/位置不对」时，反复要问三种问题，每次手写 YAML 解析很浪费：
  ① 这个节点现在多大、在哪、锚在哪？          → --grep
  ② 同屏那几个按钮各多大（好定基准/层级差）？ → --grep + 看 anchor
  ③ 我改完 installer 跑完，真落盘了吗？        → --expect（不信执行返回值，回头解 prefab）
☠ 特别注意 ②：**比尺寸前必须先比锚点**。同屏 ≠ 同区 —— 实测把 `BtnRandomReward`(150x150)
当右栏基准，查锚点才发现它 `anchorMin=(0.5,0)`、x=-405，是左下角的箱子。本工具默认打印锚点。

## 用法
  # 列出路径含 SetEntry 的所有节点
  python x3_prefab_rect_dump.py --prefab <a.prefab> --grep SetEntry
  # 列出所有右锚点(anchorMin.x=1)且尺寸>=40 的节点，按 y 排 —— 找「同区邻居」
  python x3_prefab_rect_dump.py --prefab <a.prefab> --anchor-x 1 --min-size 40
  # 核对是否真写入了期望值（size 与 pos，逗号分隔；容差 0.01）
  python x3_prefab_rect_dump.py --prefab <a.prefab> \
      --expect "SetEntry=173,188,-110,160" "SetEntry/Icon=202,202,0,23" "SetEntry/Frame=150,150,0,23"
  # 顺便打字号（本地化文本的 m_Text 存 key，认名字不认内容）
  python x3_prefab_rect_dump.py --prefab <a.prefab> --grep SetEntry --font

## 坑（都踩过）
- **pivot 必看**（2026-09-15 加的列）：`pos` 量的是 pivot 那个点，不是中心。把 pivot=(0.5,0) 的节点
  当中心算，会得出「立绘超出屏幕底 598px」这种不存在的结论。算上下边界前先看 pivot 列。
- 比数值**必须转 float 比**。别用 `str.rstrip('0')` 归一化 —— 它会把整数末尾的 0 也削掉
  （`-110`→`-11`、`150`→`15`），会报出一片假不一致。我就这么假失败过一轮。
- 本地化文本节点的 `m_Text` 存的是 key（或空），**按内容 grep 中文找不到**，要按节点名找。
- 竖向碰撞要按**每个子件自己的 y 偏移**算，不是按容器算（--collide 会替你算）。

出处：2026-08-26 周年福箱「套装」入口放大，一轮里手写同一个解析器 4 遍后固化。
配套方法论：`KB\方法论\活动程序开发\X3客户端GUI知识.md` §「这个元素偏小/偏大怎么定尺寸」。
"""
import argparse
import io
import re
import sys

# Windows 控制台 stdout 默认 GBK，打 ✅/❌ 会 UnicodeEncodeError 直接崩
try:
    sys.stdout.reconfigure(encoding='utf-8')
except Exception:
    pass


def parse(prefab):
    raw = io.open(prefab, encoding='utf-8', errors='replace').read()
    go = {}
    for m in re.finditer(r'--- !u!1 &(\d+)\nGameObject:(.*?)(?=\n--- |\Z)', raw, re.S):
        nm = re.search(r'\n  m_Name: (.*)', m.group(2))
        go[m.group(1)] = nm.group(1).strip() if nm else '?'
    rt = {}
    for m in re.finditer(r'--- !u!224 &(\d+)\nRectTransform:(.*?)(?=\n--- |\Z)', raw, re.S):
        tid, body = m.group(1), m.group(2)

        def g1(pat, default=None):
            r = re.search(pat, body)
            return r if r else default
        gobj = g1(r'm_GameObject: \{fileID: (\d+)\}')
        fa = g1(r'm_Father: \{fileID: (\d+)\}')
        sd = g1(r'm_SizeDelta: \{x: ([-\d.eE]+), y: ([-\d.eE]+)\}')
        ap = g1(r'm_AnchoredPosition: \{x: ([-\d.eE]+), y: ([-\d.eE]+)\}')
        amin = g1(r'm_AnchorMin: \{x: ([-\d.eE]+), y: ([-\d.eE]+)\}')
        amax = g1(r'm_AnchorMax: \{x: ([-\d.eE]+), y: ([-\d.eE]+)\}')
        pv = g1(r'm_Pivot: \{x: ([-\d.eE]+), y: ([-\d.eE]+)\}')
        rt[tid] = {
            'go': gobj.group(1) if gobj else None,
            'name': go.get(gobj.group(1), '?') if gobj else '?',
            'father': fa.group(1) if fa else '0',
            'sd': (float(sd.group(1)), float(sd.group(2))) if sd else None,
            'ap': (float(ap.group(1)), float(ap.group(2))) if ap else None,
            'amin': (float(amin.group(1)), float(amin.group(2))) if amin else None,
            'amax': (float(amax.group(1)), float(amax.group(2))) if amax else None,
            'pv': (float(pv.group(1)), float(pv.group(2))) if pv else None,
        }
    # 字号：MonoBehaviour / Text 上的 m_FontSize，挂到 GameObject
    font = {}
    for m in re.finditer(r'--- !u!\d+ &\d+\n(?:MonoBehaviour|Text):(.*?)(?=\n--- |\Z)', raw, re.S):
        body = m.group(1)
        gobj = re.search(r'm_GameObject: \{fileID: (\d+)\}', body)
        fs = re.search(r'm_FontSize: (\d+)', body)
        if gobj and fs:
            font[gobj.group(1)] = fs.group(1)
    return rt, font


def path_of(rt, tid):
    p, seen = [], set()
    while tid in rt and tid not in seen:
        seen.add(tid)
        p.append(rt[tid]['name'])
        tid = rt[tid]['father']
    return '/'.join(reversed(p))


def fmt(v):
    return '-' if v is None else '%gx%g' % v if isinstance(v, tuple) else str(v)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--prefab', required=True)
    ap.add_argument('--grep', default=None, help='只看路径含此子串的节点')
    ap.add_argument('--anchor-x', type=float, default=None,
                    help='只看 anchorMin.x 等于此值的节点（找同区邻居用：1=右锚, 0=左锚, 0.5=居中）')
    ap.add_argument('--min-size', type=float, default=0, help='过滤掉宽或高小于此值的节点')
    ap.add_argument('--font', action='store_true', help='一并打印 m_FontSize')
    ap.add_argument('--expect', nargs='*', default=[],
                    help='核对：节点名=w,h,x,y（可多个）。全中返回 0，有不一致返回 1')
    ap.add_argument('--collide', default=None,
                    help='算竖向占位：容器节点名。按各子件自己的 y 偏移算 min..max')
    a = ap.parse_args()

    rt, font = parse(a.prefab)
    rows = []
    for tid, v in rt.items():
        p = path_of(rt, tid)
        if a.grep and a.grep not in p:
            continue
        if v['sd'] is None or v['ap'] is None:
            continue
        if a.anchor_x is not None and (v['amin'] is None or abs(v['amin'][0] - a.anchor_x) > 1e-6):
            continue
        if max(v['sd']) < a.min_size:
            continue
        rows.append((v['ap'][1], p, v, tid))

    if a.expect:
        want = {}
        for spec in a.expect:
            n, nums = spec.split('=')
            want[n] = [float(x) for x in nums.split(',')]
        # key 可以是叶子名（Frame），也可以是路径后缀（SetEntry/Icon）——重名节点必须用后者限定
        def match(key, p, v):
            return p == key or p.endswith('/' + key) if '/' in key else v['name'] == key
        byname = {}
        for _, p, v, tid in rows:
            for key in want:
                if match(key, p, v):
                    byname.setdefault(key, []).append((p, v))
        bad = 0
        print('%-20s %-22s %-22s %s' % ('节点/路径后缀', '期望 wxh@x,y', 'prefab 实际', '判定'))
        for n, e in want.items():
            hits = byname.get(n, [])
            if len(hits) != 1:
                extra = ('（重名，请用路径后缀限定，如 %s）' % '/'.join(['<父>', n])) if len(hits) > 1 else ''
                print('%-20s %-22s %-22s ❌ 命中 %d 个节点%s'
                      % (n, '%gx%g@%g,%g' % tuple(e), '-', len(hits), extra))
                bad += 1
                continue
            p, v = hits[0]
            got = (v['sd'][0], v['sd'][1], v['ap'][0], v['ap'][1])
            ok = all(abs(got[i] - e[i]) < 0.01 for i in range(4))   # ← 必须 float 比
            if not ok:
                bad += 1
            print('%-20s %-22s %-22s %s' % (n, '%gx%g@%g,%g' % tuple(e),
                                            '%gx%g@%g,%g' % got, '✅' if ok else '❌'))
        print('\n结论：%s' % ('全部一致' if not bad else '%d 处不一致' % bad))
        sys.exit(1 if bad else 0)

    print('%-9s %-11s %-13s %-11s %-7s %-6s %s' % ('anchorMin', 'size', 'pos', 'anchorMax', 'pivot', '字号', '路径'))
    # 排序只认前两个元素(排序键, 路径)——第三个是 dict，元组比较一旦比到它就 TypeError。
    # 2026-09-15 在 UIGetHeroShow.prefab 上撞到：多个节点排序键 + 路径都相同时会继续比 dict。
    for _, p, v, tid in sorted(rows, key=lambda r: (r[0], r[1]), reverse=True):
        fs = font.get(v['go'], '') if a.font else ''
        print('%-9s %-11s %-13s %-11s %-7s %-6s %s'
              % ('%g,%g' % v['amin'] if v['amin'] else '-',
                 '%gx%g' % v['sd'], '%g,%g' % v['ap'],
                 '%g,%g' % v['amax'] if v['amax'] else '-',
                 '%g,%g' % v['pv'] if v.get('pv') else '-', fs, p))

    if a.collide:
        cont = [(p, v) for _, p, v, _ in rows if v['name'] == a.collide]
        kids = [(p, v) for _, p, v, _ in rows if a.collide + '/' in p]
        if cont and kids:
            cy = cont[0][1]['ap'][1]
            print('\n竖向占位（容器 %s 在 y=%g）：' % (a.collide, cy))
            lo_all, hi_all = [], []
            for p, v in kids:
                c = cy + v['ap'][1]
                lo, hi = c - v['sd'][1] / 2, c + v['sd'][1] / 2
                lo_all.append(lo)
                hi_all.append(hi)
                print('   %-10s size=%-6g y偏移=%-6g → %.0f .. %.0f'
                      % (v['name'], v['sd'][1], v['ap'][1], lo, hi))
            print('   合计占位 %.0f .. %.0f（拿它跟同锚点最近的兄弟件比间隙）'
                  % (min(lo_all), max(hi_all)))


if __name__ == '__main__':
    main()
