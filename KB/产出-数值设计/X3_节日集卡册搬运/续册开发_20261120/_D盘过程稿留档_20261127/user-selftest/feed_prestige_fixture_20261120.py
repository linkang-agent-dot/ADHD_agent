import hashlib
import json
from pathlib import Path
import re
import shutil
root=Path(r'D:\X3PrestigeMerge_Handbook_20261120\user-selftest');main=Path(r'C:\x3-project')
fixture=root/'fixture-export/ProtoGen';languages=fixture/'i18n'
tables={name:fixture/name for name in ['CardGallaryBook.bytes','CardGallaryGroup.bytes','Reward.bytes']}
tables.update({'i18n/'+p.name:p for p in languages.glob('*.bytes')})
baseline=json.loads((root/'file-baseline.json').read_text(encoding='utf-8'))
targets=[main/'client/Assets/Res/Config/ProtoGen']+[main/f'server/{s}/bin/Debug/net8.0/Assets/Res/Config/ProtoGen' for s in ['GameServer','MapServer','CenterServer']]
receipt=[]
for target in targets:
    assert target.exists()
    for name,source in tables.items():
        dest=target/name;rel=dest.relative_to(main).as_posix()
        assert rel in baseline,rel
        assert source.exists() and not source.read_bytes().startswith(b'version https://git-lfs'),source
        dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source,dest)
    manifest=target/'AllTableDataMd5.txt';data=manifest.read_bytes();updates=0
    for name,source in tables.items():
        digest=hashlib.md5(source.read_bytes()).hexdigest().encode()
        pattern=rb'(?m)^'+re.escape(name.encode()).replace(b'/',rb'[/\\]')+rb'(\s*:\s*)[^\r\n]+'
        data,count=re.subn(pattern,lambda m:m.group(0).split(b':',1)[0]+b': '+digest,data)
        assert count==1,(name,target,count);updates+=count
    manifest.write_bytes(data)
    receipt.append({'target':str(target),'manifest_updates':updates,'hashes':{n:hashlib.md5((target/n).read_bytes()).hexdigest() for n in tables}})
# Resource is a junction into the same client config; count it explicitly and verify.
resource=main/'server/Resource/Assets/Res/Config/ProtoGen'
assert resource.resolve()==targets[0].resolve()
for n,s in tables.items():assert resource.joinpath(n).read_bytes()==s.read_bytes()
for server in ['GameServer','MapServer']:
    for source in (main/'server/Resource/Hotfix/Debug').glob(server+'.Hotfix.*'):
        dest=main/f'server/{server}/bin/Debug/net8.0/Hotfix/Debug'/source.name
        assert dest.relative_to(main).as_posix() in baseline,dest
        shutil.copyfile(source,dest)
        assert source.read_bytes()==dest.read_bytes()
for name in tables: assert len({r['hashes'][name] for r in receipt})==1
(root/'fixture-feed-receipt.json').write_text(json.dumps({'test_only':True,'physical_surfaces':4,'surfaces_including_resource_junction':5,'targets':receipt},ensure_ascii=False,indent=2),encoding='utf-8')
print('TEST ONLY configuration/manifest four surfaces aligned; Game/Map Hotfix exact bytes copied.')
