"""Recover relevant evidence pointers from this task's own earlier rollout."""
import json
from pathlib import Path
import re

p = Path('C:/Users/linkang/.codex/sessions/2026/11/20/rollout-2026-11-20T10-13-34-01a1f6bb-04b3-7ba2-9ffb-dc6a147b1498.jsonl')
out = []
shapes = {}
for line in p.read_text(encoding='utf-8').splitlines():
    try:
        row = json.loads(line)
    except ValueError:
        continue
    data = row.get('payload', {})
    shapes.setdefault(row.get('type'), list(data)[:12] if isinstance(data, dict) else type(data).__name__)
    if row.get('type') == 'response_item' and data.get('type') == 'message':
        text = '\n'.join(c.get('text', '') for c in data.get('content', []) if isinstance(c, dict))
        if re.search(r'4812|4818|245|漏绑|UICardBookHandbook', text):
            if data.get('role') == 'assistant':
                out.append(text)
    if row.get('type') == 'response_item' and data.get('type') == 'function_call_output':
        text = data.get('output', '')
        if isinstance(text, str) and re.search(r'4812|4818|245.*次|漏绑', text):
            matches = list(re.finditer(r'4812|4818|245|漏绑|README', text))
            out.extend(text[max(0,m.start()-250):m.end()+700] for m in matches[:8])
result = '\n\n'.join(out)
(Path(__file__).parent / 'prior-investigation-excerpts.txt').write_text(result, encoding='utf-8')
print(result[-18000:])
print(json.dumps(shapes, ensure_ascii=False))
