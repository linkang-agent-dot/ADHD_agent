import hashlib
import json
from pathlib import Path
import re
import shutil
root=Path(r'D:\X3PrestigeRuntime_20261120');main=Path(r'C:\x3-project')
source=Path(r'D:\X3Export\cardbook-prestige-20261120\official-phaseb-v2\ProtoGen\CardGallaryBook.bytes')
digest=hashlib.md5(source.read_bytes()).hexdigest().encode()
receipt=[]
for target in [main/'client/Assets/Res/Config/ProtoGen']+[main/f'server/{s}/bin/Debug/net8.0/Assets/Res/Config/ProtoGen' for s in ['GameServer','MapServer']]:
    shutil.copyfile(source,target/'CardGallaryBook.bytes')
    manifest=target/'AllTableDataMd5.txt';data,count=re.subn(rb'(?m)^CardGallaryBook\.bytes(\s*:\s*)[^\r\n]+',lambda m:b'CardGallaryBook.bytes : '+digest,manifest.read_bytes());assert count==1
    manifest.write_bytes(data);receipt.append({'path':str(target),'book_md5':hashlib.md5((target/'CardGallaryBook.bytes').read_bytes()).hexdigest()})
(root/'switch-off-feed.json').write_text(json.dumps(receipt,indent=2),encoding='utf-8')
print('Test-only Book switch restored OFF; waiting for server real reload. No formal TSV modified.')
