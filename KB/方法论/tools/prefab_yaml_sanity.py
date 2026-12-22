# -*- coding: utf-8 -*-
"""Unity prefab/YAML 手工插节点后的结构自检（2026-10-26 远航赛 !4350 机审抓到截断后固化）。
用法: python prefab_yaml_sanity.py <a.prefab> [b.prefab ...]
查两类: ①文档分隔符 '--- !u!' 不在行首(插在半行中间) ②Image 的 m_UseSpriteMesh 后没紧跟 m_PixelsPerUnitMultiplier(行被截掉)
exit 0=干净, 1=有问题
"""
import io, sys
bad = 0
for p in sys.argv[1:]:
    lines = io.open(p, encoding='utf-8', errors='replace').read().split('\n')
    for i, l in enumerate(lines):
        s = l.rstrip('\r')
        if '--- !u!' in s and not s.startswith('--- !u!'):
            print(f'{p}:{i+1}: 分隔符不在行首: {s[:80]}'); bad += 1
        if s == '  m_UseSpriteMesh: 0' and i + 1 < len(lines) and not lines[i+1].startswith('  m_PixelsPerUnitMultiplier'):
            print(f'{p}:{i+2}: Image 缺 m_PixelsPerUnitMultiplier: {lines[i+1][:80]}'); bad += 1
print('问题数', bad)
sys.exit(1 if bad else 0)
