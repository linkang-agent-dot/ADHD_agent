import hashlib,json,re,shutil,sys
from pathlib import Path
root=Path(__file__).parent;main=Path(r'C:\x3-project')
sys.path.insert(0,str(root/'fixture-export/python_pb'))
import CardGallaryBook_pb2
source=root/'fixture-export/ProtoGen/CardGallaryBook.bytes'
book=CardGallaryBook_pb2.CCardGallaryBook();book.ParseFromString(source.read_bytes())
assert book.Configs[1081002].PrestigeOpen==1
book.Configs[1081002].PrestigeOpen=0
out=root/'switch-off/CardGallaryBook.bytes';out.parent.mkdir(exist_ok=True);out.write_bytes(book.SerializeToString(deterministic=True))
expected=CardGallaryBook_pb2.CCardGallaryBook();expected.ParseFromString(out.read_bytes());expected.Configs[1081002].PrestigeOpen=1
original=CardGallaryBook_pb2.CCardGallaryBook();original.ParseFromString(source.read_bytes());assert expected==original
digest=hashlib.md5(out.read_bytes()).hexdigest().encode()
receipt=[]
targets=[main/'client/Assets/Res/Config/ProtoGen']+[main/f'server/{s}/bin/Debug/net8.0/Assets/Res/Config/ProtoGen' for s in ['GameServer','MapServer','CenterServer']]
for target in targets:
    shutil.copyfile(out,target/'CardGallaryBook.bytes')
    manifest=target/'AllTableDataMd5.txt';data,count=re.subn(rb'(?m)^CardGallaryBook\.bytes(\s*:\s*)[^\r\n]+',lambda m:b'CardGallaryBook.bytes : '+digest,manifest.read_bytes());assert count==1
    manifest.write_bytes(data);receipt.append({'path':str(target),'md5':hashlib.md5((target/'CardGallaryBook.bytes').read_bytes()).hexdigest()})
assert len({r['md5'] for r in receipt})==1
(root/'switch-off-feed.json').write_text(json.dumps({'private_only':True,'only_semantic_change':'1081002.PrestigeOpen 1->0','surfaces':receipt},ensure_ascii=False,indent=2),encoding='utf-8')
print('Local-only book switch OFF fed; all other book values unchanged; four physical surfaces match.')
