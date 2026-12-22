import json
import re
from pathlib import Path
root = Path(__file__).parent
b = json.loads((root/'baseline.json').read_text(encoding='utf-8'))
with Path(b['log_path']).open('rb') as f:
    f.seek(b['log_offset'])
    raw = f.read()
(root/'unity-compile-increment.log').write_bytes(raw)
text = raw.decode('utf-8', errors='replace')
errors = [x for x in text.splitlines() if re.search(r'\berror CS\d+',x)]
print(json.dumps({'error_count':len(errors),'errors':errors[:8],'last_lines':text.splitlines()[-6:]},ensure_ascii=False))
