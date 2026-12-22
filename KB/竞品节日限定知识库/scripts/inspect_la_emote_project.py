"""Inspect the small recovered Spine project container without launching an editor."""
import json,zlib
from pathlib import Path
p=Path(r'D:\gamelab_cache\_awm\20261119\la_core_three\emote_zan_source\emo_xiliya_zan.spine')
raw=p.read_bytes()
for mode in [-15,15,31]:
    try:data=zlib.decompress(raw,mode)
    except zlib.error:continue
    assert len(data)<4*2**20
    print(json.dumps({'compression':mode,'bytes':len(data),'prefix':repr(data[:200])},ensure_ascii=False))
    try:
        obj=json.loads(data);print(json.dumps({'json_type':type(obj).__name__,'keys':list(obj)[:20]},ensure_ascii=False))
    except (ValueError,UnicodeError):pass
    break
else:print('No standard deflate/zlib/gzip container; source kept untouched')
