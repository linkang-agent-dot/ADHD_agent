"""Apply reviewed native captures after static model/image enrichment."""
import json
from pathlib import Path

def attach(records, cache):
    path=cache/'native_appearance_overlays.json'
    if not path.is_file():return
    overlays=json.loads(path.read_text(encoding='utf-8'))
    by_key={r['key']:r for r in records}
    for key,overlay in overlays.items():
        assert key in by_key,key
        assert Path(overlay['preview_image']['path']).is_file()
        by_key[key].update(overlay)
