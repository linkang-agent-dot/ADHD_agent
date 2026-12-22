"""Offline inventory of nested GoT resources; keyword hits are candidates, not event proof."""
import io
import json
import re
import zipfile
from collections import Counter
from datetime import datetime
from pathlib import Path

BASE=Path('D:/gamelab_cache/game_of_thrones/probe_20261116')
with zipfile.ZipFile(BASE/'base.apk') as apk:
    nested=apk.read('assets/Generated/Resources.zip')
out=BASE/'Resources.zip'
if not out.exists():
    out.write_bytes(nested)
terms=re.compile(rb'halloween|christmas|thanksgiving|holiday|festival|anniversary|pumpkin',re.I)
entries=[]; hits=[]
with zipfile.ZipFile(io.BytesIO(nested)) as archive:
    for info in archive.infolist():
        entries.append({'name':info.filename,'bytes':info.file_size,'crc32':info.CRC})
        if not info.filename.endswith('.pb'):
            continue
        data=archive.read(info)
        found=list(terms.finditer(data))
        if found:
            hits.append({'file':info.filename,'count':len(found),'contexts':[re.sub(rb'[^\x20-\x7e]',b' ',data[max(0,m.start()-45):m.end()+80]).decode('ascii') for m in found[:4]]})
result={'at':datetime.now().astimezone().isoformat(timespec='seconds'),'apk':'26.10.58019 / 345','nested_path':'assets/Generated/Resources.zip','nested_bytes':len(nested),'entries':len(entries),'protobuf_files':sum(x['name'].endswith('.pb') for x in entries),'uncompressed_bytes':sum(x['bytes'] for x in entries),'keyword_hit_files':hits,'limitations':['raw protobuf field meanings not reconstructed','keyword hits are only search candidates','no season schedule or price interpretation']}
(BASE/'resource_inventory.json').write_text(json.dumps({'summary':result,'files':entries},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(result,ensure_ascii=False))
