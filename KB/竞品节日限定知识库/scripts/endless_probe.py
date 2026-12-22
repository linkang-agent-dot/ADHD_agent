"""Offline metadata and package diagnostics for EndlessSea; no gameplay execution."""
import json
import re
import zipfile
from pathlib import Path

BASE=Path('D:/gamelab_cache/endlesssea/probe_20261116')
with zipfile.ZipFile(BASE/'base.apk') as archive:
    metadata=archive.read('assets/bin/Data/Managed/Metadata/global-metadata.dat')
    (BASE/'global-metadata.dat').write_bytes(metadata)
    pkg=json.loads(archive.read('assets/pkg_group.txt'))
    version=json.loads(archive.read('assets/res_version.txt'))
strings=[m.group().decode('ascii') for m in re.finditer(rb'[\x20-\x7e]{5,300}',metadata)]
matches=[s for s in strings if re.search('decrypt|aes|ctr|encrypt|yooasset',s,re.I)]
result={'metadata_magic':metadata[:4].hex(),'metadata_header_version':int.from_bytes(metadata[4:8],'little'),
    'metadata_bytes':len(metadata),'resource_version':version,'firstpkg_bundle_count':len(pkg['firstpkg']),
    'crypto_symbol_candidates':matches,'config_prefix_hex':(BASE/'config_data.bundle').read_bytes()[:32].hex(),
    'limitation':'symbol names and file prefix only; no decryption key or rules inferred'}
(BASE/'initial_probe.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in result.items() if k!='crypto_symbol_candidates'},ensure_ascii=False))
print(json.dumps({'crypto_candidates':len(matches),'sample':matches[:65]},ensure_ascii=False))
