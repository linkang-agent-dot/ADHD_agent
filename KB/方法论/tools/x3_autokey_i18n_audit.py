#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""X3 自动 key 的 i18n 完整性体检 —— 查「配置表里有字、游戏里显示空白」。

什么时候用：
  游戏内某处文字空白（任务名 / 礼包名 / 活动名 / 邮件标题…），
  或配完一批新配置后想确认「会不会有哪条在游戏里是空的」。

为什么需要它：
  X3 的配置表文本字段客户端**不读单元格**，读的是自动 key
  （`TXT_<Sheet>_<Field>_<ID>`，拼接逻辑在 CfgProtoTextEx.cs）。
  key 不在 tsv/i18n/Text__Text.tsv 里 → CheckAndConvertCfgTxtToEmpty 返空串
  → **界面显示空白，其它字段（分值/价格）照常显示**。
  ⇒ 「配置表 TaskDesc 填了中文」≠「游戏里有字」，是两张表，必须对账。
  机制细节见 memory reference_x3_autotext_empty_debug。

实例（2026-09-15 结案）：通行证基金「积分来源」列表最后一行任务名空白、只剩分值 2。
  根因 = ActvScoreTask 2210/2211 缺 TXT_ActvScoreTask_TaskDesc_{id}。
  全表 166 条只有这 2 条缺，且分属相邻两期活动（820002/820003），
  第二颗雷当时还没爆——**体检一次全捞出来，比等玩家反馈划算**。

用法：
    # 扫全部内置规则（最常用）
    python x3_autokey_i18n_audit.py                      # 默认 C:/x3-project
    （2026-09-23 默认仓已切 C:/x3-project；表路径 gdconfig/tsv/；禁用老仓 C:/x3/gdconfig 传进来会被拒 exit2）

    # 只扫某几类
    python x3_autokey_i18n_audit.py --repo C:/x3-project --rules ActvScoreTask,Pack

    # 自定义一条规则：表文件:ID列(0起):key模板
    python x3_autokey_i18n_audit.py --repo C:/x3-project \\
        --custom "ActvScore__ActvScoreTask.tsv:0:TXT_ActvScoreTask_TaskDesc_{id}"

☠ 两个必须注意的解析坑（都已在本工具内处理）：
  1. i18n 表有**真换行的多行单元格**，必须按「以 TXT_/Text_/LC_/lc_ 开头才算新行」做逻辑行重组，
     否则泄漏/缺失会被截断隐形（见 x3-translation-automatic 陷阱 7）。
  2. 同文 key 会被合并成 `TXT_A|TXT_B|TXT_C` 存一行，判存在必须用**子串包含**而非整串相等。
"""
import argparse
import csv
import io
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import x3_repo_root as RR  # noqa: E402  共用仓根判定（拒老仓、gdconfig 自动回退仓根）

if sys.stdout.encoding and sys.stdout.encoding.lower() not in ('utf-8', 'utf8'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

# 内置规则： 名字 -> (表相对路径, ID列(0起), key模板, 描述列(0起,用于打印;None=不打印))
RULES = {
    'ActvScoreTask': ('tsv/ActvScore__ActvScoreTask.tsv', 0, 'TXT_ActvScoreTask_TaskDesc_{id}', 1),
    'ActvOnlineName': ('tsv/ActvOnline__ActvOnline.tsv', 0, 'TXT_ActvOnline_ActvName_{id}', 1),
    'ActvOnlineDesc': ('tsv/ActvOnline__ActvOnline.tsv', 0, 'TXT_ActvOnline_ActvDesc_{id}', 1),
    'Pack': ('tsv/Pack__Pack.tsv', 0, 'TXT_Pack_Name_{id}', 1),
    'Item': ('tsv/Item__Item.tsv', 0, 'TXT_Item_Name_{id}', 1),
}


def load_i18n_keys(path):
    """返回 i18n 全文（用于子串判存在）。按逻辑行重组只为统计行数与排错。"""
    raw = io.open(path, encoding='utf-8', newline='').read()
    logical = 0
    for ln in raw.split('\n'):
        if ln.startswith(('TXT_', 'Text_', 'LC_', 'lc_')):
            logical += 1
    return raw, logical


def data_rows(path, id_col):
    """只取 ID 列为纯数字的数据行（跳过 CSV 多行单元格拼出的表头）。"""
    with io.open(path, encoding='utf-8', newline='') as f:
        for r in csv.reader(f, delimiter='\t'):
            if r and len(r) > id_col and r[id_col].strip().isdigit():
                yield r


def audit(repo, name, rel, id_col, tmpl, desc_col, i18n_text, show):
    p = os.path.join(repo, rel)
    if not os.path.exists(p):
        print('  [跳过] %s 不存在' % rel)
        return 0
    total = miss = 0
    rows = []
    for r in data_rows(p, id_col):
        total += 1
        key = tmpl.format(id=r[id_col].strip())
        if key not in i18n_text:          # 子串判存在，兼容 A|B|C 合并行
            miss += 1
            desc = r[desc_col] if (desc_col is not None and len(r) > desc_col) else ''
            rows.append((r[id_col].strip(), desc))
    flag = '🔴' if miss else '✅'
    print('  %s %-16s 共 %-6d 条, 缺 key %d' % (flag, name, total, miss))
    for i, (rid, desc) in enumerate(rows[:show]):
        print('        id=%-10s %s' % (rid, desc[:46]))
    if len(rows) > show:
        print('        ... 另有 %d 条' % (len(rows) - show))
    return miss


def main():
    ap = argparse.ArgumentParser(description='X3 自动 key i18n 完整性体检')
    ap.add_argument('--repo', default=RR.DEFAULT_REPO, help='x3-project 仓根/worktree（只读，默认 %(default)s）')
    ap.add_argument('--rules', help='只跑这几条内置规则，逗号分隔；默认全跑。可选: ' + ','.join(RULES))
    ap.add_argument('--custom', action='append', default=[],
                    help='自定义规则 "表相对路径:ID列:key模板"，可重复')
    ap.add_argument('--show', type=int, default=20, help='每条规则最多列几条缺失明细')
    a = ap.parse_args()

    a.repo = RR.gdconfig_dir(a.repo)   # 拒老仓；下游 rel 仍是 tsv/...，相对 gdconfig 目录
    i18n_path = os.path.join(a.repo, 'tsv/i18n/Text__Text.tsv')
    if not os.path.exists(i18n_path):
        raise SystemExit('找不到 i18n 表: %s' % i18n_path)
    i18n_text, logical = load_i18n_keys(i18n_path)
    print('i18n 表 %s（%d 个逻辑 key 行）\n' % (i18n_path, logical))

    picked = list(RULES) if not a.rules else [x.strip() for x in a.rules.split(',')]
    total_miss = 0
    for name in picked:
        if name not in RULES:
            print('  [警告] 未知规则 %s，跳过' % name)
            continue
        rel, idc, tmpl, dsc = RULES[name]
        total_miss += audit(a.repo, name, rel, idc, tmpl, dsc, i18n_text, a.show)

    for c in a.custom:
        rel, idc, tmpl = c.split(':', 2)
        total_miss += audit(a.repo, 'custom', rel, int(idc), tmpl, None, i18n_text, a.show)

    print()
    if total_miss:
        print('结论：%d 条自动 key 缺失 —— 这是【待判定候选】，不等于 %d 个 bug。'
              % (total_miss, total_miss))
        print('  ⚠ 缺 key 只在【该字段真会被界面显示】时才是 bug。常见的合理缺失：')
        print('    · 策划有意留空的描述（ActvDesc 很多活动不配）')
        print('    · 未上线/占位的 Pack、已下线活动的残留行')
        print('  ⇒ 逐条判定：先确认「这个 ID 有没有在用（被谁引用/活动开没开）」，')
        print('    再确认「这个字段在界面上露不露脸」。两条都成立才补。')
        print('  修法：补进 tsv/i18n/Text__Text.tsv，16 语全填（列位 [3]cn..[18]th），')
        print('        术语抄现役同类 key，补完跑 i18n_leak_audit.py --prefix 验。')
    else:
        print('结论：所选范围内自动 key 齐全。')
    return 1 if total_miss else 0


if __name__ == '__main__':
    sys.exit(main())
