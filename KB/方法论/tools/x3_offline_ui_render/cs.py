# -*- coding: utf-8 -*-
"""跑桥：cs.py <cs模板> <SPEC字符串或@文件>"""
import sys, json
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, r'C:\ADHD_agent\KB\方法论\tools')
from unity_bridge import Bridge
code = Path(sys.argv[1]).read_text(encoding='utf-8')
spec = sys.argv[2] if len(sys.argv) > 2 else ''
if spec.startswith('@'):
    spec = Path(spec[1:]).read_text(encoding='utf-8').strip()
b = Bridge(timeout=300)
try:
    r = b.call('execute_code', {'action': 'execute', 'code': code.replace('__SPEC__', spec.replace('"', '""')), 'safety_checks': False}, retries=0)
finally:
    b.close()
res = r.get('result', {})
print(res.get('data', {}).get('result') if res.get('success') else json.dumps(r, ensure_ascii=False)[:3000])
