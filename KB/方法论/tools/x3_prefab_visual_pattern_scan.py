# -*- coding: utf-8 -*-
r"""
x3_prefab_visual_pattern_scan.py —— 扫全工程 prefab，找「某类视觉范式」的真实做法。

## 为什么需要它（2026-09-03 女仆俱乐部属性区实战）
要给界面加一块新内容时，最容易犯的错是**自己挑一个"通用框/通用色"**。
本次实战：为属性区连挑了 5 个通用九宫格框 + 3 个纯 CSS 方案，全被否；
最后靠本脚本扫了 1521 个 prefab 才发现——X3 的属性行范式是**根本不套框**
（22 处命中里 19 处无背景），且属性名一律是暗金/褐金（#90734D / #D39348 / #D7A74A / #EFD376），
而我用的 #FFD96A 亮了一档。**"丑"的根因是范式没摸清，不是审美问题。**

⇒ 结论：**做视觉决策前先扫同类场景的既有 prefab**，让工程自己告诉你范式是什么。

## 用法
    # 找「属性名 + 绿色数值」的行（默认判据）
    python x3_prefab_visual_pattern_scan.py

    # 只扫某些 prefab（子串匹配，可多个）
    python x3_prefab_visual_pattern_scan.py --grep UIActv UIHero

    # 换判据：找「红字 + 任意底图」的节点组
    python x3_prefab_visual_pattern_scan.py --a-hue red --b-hue any

    # 换工程根
    python x3_prefab_visual_pattern_scan.py --root D:\other\client\Assets\Res\UI\Prefab

## 输出
每条命中打印：prefab 相对路径 / 容器节点名 / 容器背景（sprite guid + 是否九宫格，或"无背景"）
/ 两类文字的实际颜色与字号。**"无背景"占多数就说明这类信息在本工程里不套框。**

## 原理
纯文本解析 prefab YAML（不开 Unity）：
- 按 `m_Father` 建父子关系，`m_GameObject` 反查 RectTransform ↔ GameObject
- 容器 = 同时拥有「A 类颜色文字」子节点和「B 类颜色文字」子节点的那个 GameObject
- 容器自己若挂 Image（`m_Sprite` 非 0）则记为有背景，并读 `m_Type`（1=Sliced 九宫格）

## ☠ 坑
- 颜色判据是启发式的，不同项目色系需调 `--a-hue/--b-hue` 或直接改 HUE 表
- 只看 prefab 静态值；运行时代码改的颜色（`txt.color = ...`）扫不到，要另外 grep 代码
- 大工程全扫约 1~3 分钟（1521 个 prefab 实测约 40s），用 `--grep` 能大幅收窄
"""
import argparse
import io
import os
import re
import sys

DEFAULT_ROOT = r'C:\x3-project\client\Assets\Res\UI\Prefab'


def _rgb(h):
    return int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16)


def is_gold(h):
    """金 / 褐金：红绿都高、蓝明显低，且 r>=g>b。"""
    try:
        r, g, b = _rgb(h)
    except Exception:
        return False
    return r > 140 and g > 100 and b < 130 and r >= g > b


def is_green(h):
    """加成绿：绿显著高于红蓝。"""
    try:
        r, g, b = _rgb(h)
    except Exception:
        return False
    return g > 110 and g > r + 20 and g > b + 40


def is_red(h):
    try:
        r, g, b = _rgb(h)
    except Exception:
        return False
    return r > 150 and r > g + 60 and r > b + 60


def is_any(h):
    return True


HUE = {'gold': is_gold, 'green': is_green, 'red': is_red, 'any': is_any}


def parse_prefab(path):
    s = io.open(path, encoding='utf-8', errors='replace').read()
    blocks = re.split(r'\n--- ', s)
    byid, gos = {}, {}
    for b in blocks:
        m = re.match(r'!u!(\d+) &(\d+)', b)
        if not m:
            continue
        byid[m.group(2)] = (m.group(1), b)
        if m.group(1) == '1':
            nm = re.search(r'm_Name: (.*)', b)
            gos[m.group(2)] = (nm.group(1).strip() if nm else '?', b)
    return byid, gos


def comp_info(byid, fid):
    """返回 ('text', 颜色hex, 字号) / ('img', sprite_guid, m_Type) / None"""
    _, cb = byid.get(fid, ('', ''))
    if 'm_Text:' in cb:
        col = re.search(r'm_Color:\s*\{r: ([\d.]+), g: ([\d.]+), b: ([\d.]+), a: ([\d.]+)\}', cb)
        fs = re.search(r'm_FontSize: (\d+)', cb)
        hexs = '#%02X%02X%02X' % tuple(round(float(x) * 255) for x in col.groups()[:3]) if col else '?'
        return ('text', hexs, fs.group(1) if fs else '?')
    if 'm_Sprite:' in cb:
        spr = re.search(r'm_Sprite: \{fileID: (-?\d+), guid: (\w+)', cb)
        ty = re.search(r'm_Type: (\d+)', cb)
        if spr and spr.group(1) != '0':
            return ('img', spr.group(2), ty.group(1) if ty else '0')
    return None


def scan(root, greps, a_test, b_test, limit):
    files = []
    for dp, _, fns in os.walk(root):
        for fn in fns:
            if not fn.endswith('.prefab'):
                continue
            if greps and not any(g.lower() in fn.lower() for g in greps):
                continue
            files.append(os.path.join(dp, fn))

    hits, no_bg = [], 0
    for p in files:
        try:
            byid, gos = parse_prefab(p)
        except Exception:
            continue

        child_of, go2rt = {}, {}
        for fid, (cid, cb) in byid.items():
            if cid != '224':
                continue
            go = re.search(r'm_GameObject: \{fileID: (\d+)\}', cb)
            fa = re.search(r'm_Father: \{fileID: (\d+)\}', cb)
            if go:
                go2rt[go.group(1)] = fid
                if fa:
                    child_of.setdefault(fa.group(1), []).append(go.group(1))

        for gofid, (name, gb) in gos.items():
            rt = go2rt.get(gofid)
            if not rt:
                continue
            a_list, b_list = [], []
            for kg in child_of.get(rt, []):
                kn, kb = gos.get(kg, ('?', ''))
                for c in re.findall(r'component: \{fileID: (\d+)\}', kb):
                    ci = comp_info(byid, c)
                    if not ci or ci[0] != 'text':
                        continue
                    if a_test(ci[1]):
                        a_list.append((kn, ci[1], ci[2]))
                    elif b_test(ci[1]):
                        b_list.append((kn, ci[1], ci[2]))
            if not (a_list and b_list):
                continue
            bg = None
            for c in re.findall(r'component: \{fileID: (\d+)\}', gb):
                ci = comp_info(byid, c)
                if ci and ci[0] == 'img':
                    bg = ci
            if bg is None:
                no_bg += 1
            hits.append((os.path.relpath(p, root), name, bg, a_list[:2], b_list[:2]))

    print('扫了 %d 个 prefab，命中 %d 处；其中 **无背景框 %d 处**（占 %.0f%%）'
          % (len(files), len(hits), no_bg, 100.0 * no_bg / len(hits) if hits else 0))
    print('→ 无背景占多数 = 这类信息在本工程里【不套框】，别自己加框\n')
    for rel, name, bg, a_list, b_list in hits[:limit]:
        bgs = ('sprite=%s %s' % (bg[1][:10], '九宫格' if bg[2] == '1' else 'simple')) if bg else '**无背景**'
        print('%-52s %-22s %s' % (rel, name, bgs))
        print('      A: %s' % ' | '.join('%s %s %s号' % t for t in a_list))
        print('      B: %s' % ' | '.join('%s %s %s号' % t for t in b_list))
    if len(hits) > limit:
        print('\n（还有 %d 处未列，用 --limit 放大）' % (len(hits) - limit))
    return 0


def main():
    ap = argparse.ArgumentParser(description='扫 prefab 找视觉范式（同容器内两类颜色文字 + 有无背景框）')
    ap.add_argument('--root', default=DEFAULT_ROOT, help='prefab 根目录')
    ap.add_argument('--grep', nargs='*', default=None, help='只扫文件名含这些子串的 prefab')
    ap.add_argument('--a-hue', default='gold', choices=sorted(HUE), help='A 类文字色（默认 gold=属性名）')
    ap.add_argument('--b-hue', default='green', choices=sorted(HUE), help='B 类文字色（默认 green=加成数值）')
    ap.add_argument('--limit', type=int, default=40, help='最多打印几条')
    a = ap.parse_args()
    if not os.path.isdir(a.root):
        print('根目录不存在: %s' % a.root)
        return 2
    return scan(a.root, a.grep, HUE[a.a_hue], HUE[a.b_hue], a.limit)


if __name__ == '__main__':
    sys.exit(main())
