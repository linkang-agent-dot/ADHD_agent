"""Assemble the portable, self-contained fishing prototype from reviewed assets."""
from pathlib import Path
import json, sys
sys.stdout.reconfigure(encoding='utf-8')
ROOT=Path(__file__).parent
template=(ROOT/'app_source.html').read_text(encoding='utf-8')
assets=json.loads((ROOT/'assets.json').read_text(encoding='utf-8'))
fish=json.loads((ROOT/'fish.json').read_text(encoding='utf-8'))
assert len(fish)==32
# Keep only assets the current app uses; original comparison screen is atomic.
keep={'scene','coinicon','bait','world','daily','wood','koi_card','pig','pigbase','gift','rod','shell','basket','approved'}
assets={k:v for k,v in assets.items() if k in keep or k.startswith('fish')}
html=template.replace('__ASSETS__',json.dumps(assets,ensure_ascii=False)).replace('__FISH__',json.dumps(fish,ensure_ascii=False))
assert '__ASSETS__' not in html and '__FISH__' not in html
(ROOT/'index.html').write_text(html,encoding='utf-8')
print(f'Built index.html: {len(html.encode("utf-8")):,} bytes; {len(assets)} embedded images; {len(fish)} species.')
