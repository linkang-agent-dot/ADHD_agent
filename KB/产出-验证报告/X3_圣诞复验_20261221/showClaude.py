import json,re
from pathlib import Path
for p in ['ClaudeReviewResult.json','ClaudeRecheck.json']:
 if Path(p).exists() and Path(p).stat().st_size:
  try:
   d=json.loads(Path(p).read_text(encoding='utf-8-sig'));print(d.get('is_error'),d.get('num_turns'));print(re.sub('(?i)https?://\\S+|.*(?:token|password|secret|auth|key-[a-z0-9]{12}).*','***',d.get('result',''))[:1500])
  except Exception as e:print(type(e).__name__)
