# -*- coding: utf-8 -*-
"""调 Unity 桥离屏渲染。用法：render.py <spec文件>  （spec 第一行 prefab|crop|out|W|H|pad，后跟 A:/T:/P: 行）"""
import sys, json
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, r'C:\ADHD_agent\KB\方法论\tools')
from unity_bridge import Bridge
code = (Path(__file__).parent / 'render_node.cs.txt').read_text(encoding='utf-8')
for spec_file in sys.argv[1:]:
    spec = Path(spec_file).read_text(encoding='utf-8').strip().replace('"', '""')
    b = Bridge(timeout=180)
    try:
        r = b.call('execute_code', {'action': 'execute', 'code': code.replace('__SPEC__', spec), 'safety_checks': False}, retries=0)
    finally:
        b.close()
    res = r.get('result', {})
    print(spec_file, '=>', res.get('data', {}).get('result') if res.get('success') else json.dumps(r, ensure_ascii=False)[:2000])
