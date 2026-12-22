#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
html_chart_tooltip_extract.py — 把 HTML 报告图表里的明细数据抠出来成 CSV

用途：我们自己产的分析报告（demo.tap4fun.com 上那批）正文只给聚合表，
      逐条明细（每个 SKU / 每个玩家 / 每个礼包）藏在 <svg> 里每个点的
      data-tip / title 属性上。要拿明细做二次分析，抓这些 tooltip 就行，
      不用回数仓重跑 SQL。

用法：
  python html_chart_tooltip_extract.py <url或本地html> -o out.csv
  python html_chart_tooltip_extract.py x.html --filter 客单 --sort 3 --top 30
  python html_chart_tooltip_extract.py x.html --raw          # 只看原始 tooltip 长啥样

tooltip 约定格式（我们的报告生成器统一用 ' · ' 分隔）：
  名称 · 1,445人 · 客单$53 · $77k
自动按 ' · ' 拆列，并把 1,445 / $53 / $77k / $1.2M 解析成数字。

☠ 两个坑（血泪）：
  1. tooltip 里的数字是**两位有效数字四舍五入**（$157k、$44k）。
     可以排序、可以看结构，但并列名次是估算，别当精确值往外报。
  2. 解析 k/M 后缀时 `if suffix in 'kM'` 是错的——空字符串 '' 是任何字符串
     的子串，会让所有不带后缀的数字被 ×1000。必须写 `suffix in ('k','K')`。
     （本脚本已修；抄这段逻辑去别处时注意。）

校验姿势：抠完先把总和跟报告正文的聚合表对一次（例：总流水 $5.99M vs
报告「44个主力款=23.0%」反推的 ~$6.0M），对得上才用。
"""
import argparse, csv, re, sys, urllib.request
from collections import Counter

NUM = re.compile(r'^\$?([\d,]+(?:\.\d+)?)([kKM]?)$')


def parse_num(s):
    """'$77k'->77000  '1,445人'->1445  '$53'->53  返回 None 表示不是数字"""
    t = s.strip().rstrip('人').replace('客单', '').strip()
    m = NUM.match(t)
    if not m:
        return None
    v = float(m.group(1).replace(',', ''))
    suf = m.group(2)
    if suf in ('k', 'K'):
        v *= 1000
    elif suf == 'M':
        v *= 1_000_000
    return v


def load(src):
    if src.startswith(('http://', 'https://')):
        with urllib.request.urlopen(src) as r:
            return r.read().decode('utf-8', 'replace')
    return open(src, encoding='utf-8').read()


def extract(html, attrs=('data-tip', 'title'), keep=None):
    tips = []
    for a in attrs:
        tips += re.findall(a + r'="(.*?)"', html, re.S)
    if keep:
        tips = [t for t in tips if keep in t]
    return tips


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('src', help='URL 或本地 html')
    ap.add_argument('-o', '--out', help='输出 csv（utf-8-sig，Excel 可直接开）')
    ap.add_argument('--filter', help='只保留含该关键词的 tooltip（如 客单）')
    ap.add_argument('--attr', default='data-tip,title', help='要抓的属性名，逗号分隔')
    ap.add_argument('--sep', default='·', help='tooltip 内的字段分隔符')
    ap.add_argument('--sort', type=int, help='按第几列降序排（0起，需为数字列）')
    ap.add_argument('--top', type=int, help='只打印前 N 行')
    ap.add_argument('--raw', action='store_true', help='只打印原始 tooltip 不解析')
    a = ap.parse_args()

    html = load(a.src)
    tips = extract(html, tuple(a.attr.split(',')), a.filter)
    if not tips:
        sys.exit('没抓到 tooltip：确认属性名（--attr）或先用 --raw 看页面结构')
    if a.raw:
        for t in tips[:50]:
            print(t)
        print(f'... 共 {len(tips)} 条')
        return

    split = [[p.strip() for p in t.split(a.sep)] for t in tips]
    # ☠ 名称里可能自带分隔符（'阿米娜皮肤海上女王 · 阿米娜+晋升'），
    #   那几条会比别人多出一列。按「最常见列数」定宽，多出来的前置字段
    #   合并回名称列——数值列永远贴在尾部对齐。左对齐补空会把流水错列，
    #   实测让总和少 10%（$5.41M vs 真值 $5.99M），且不报错。
    width = Counter(len(r) for r in split).most_common(1)[0][0]
    rows = []
    for parts in split:
        if len(parts) > width:
            parts = [a.sep.join(parts[:len(parts) - width + 1])] + parts[len(parts) - width + 1:]
        elif len(parts) < width:
            parts = parts + [''] * (width - len(parts))
        rows.append([parse_num(p) if parse_num(p) is not None else p for p in parts])
    if a.sort is not None:
        rows.sort(key=lambda r: -(r[a.sort] if isinstance(r[a.sort], float) else 0))

    # 数字列求和，方便跟报告正文的聚合表对账
    for c in range(width):
        vals = [r[c] for r in rows if isinstance(r[c], float)]
        if len(vals) > len(rows) * 0.8:
            print(f'[对账] 第{c}列 合计 {sum(vals):,.0f} / 共 {len(rows)} 条', file=sys.stderr)

    for r in (rows[:a.top] if a.top else rows[:30]):
        print(' | '.join(f'{x:,.0f}' if isinstance(x, float) else str(x) for x in r))

    if a.out:
        with open(a.out, 'w', newline='', encoding='utf-8-sig') as f:
            w = csv.writer(f)
            w.writerow([f'col{i}' for i in range(width)])
            w.writerows(rows)
        print(f'\n-> {a.out}（{len(rows)} 行）', file=sys.stderr)


if __name__ == '__main__':
    main()
