import hashlib,json,os,shutil,subprocess
from pathlib import Path
root=Path(__file__).parent;main=Path(r'C:\x3-project')
baseline=json.loads((root/'file-baseline.json').read_text(encoding='utf-8'))
fixture=root/'fixture-export/ProtoGen'
names=['CardGallaryBook.bytes','CardGallaryGroup.bytes','Reward.bytes','AllTableDataMd5.txt']+['i18n/'+p.name for p in (fixture/'i18n').glob('*.bytes')]
for name in names:
    p=main/'server/CenterServer/bin/Debug/net8.0/Assets/Res/Config/ProtoGen'/name
    assert p.exists(),p
    rel=p.relative_to(main).as_posix()
    if rel not in baseline:
        dest=root/'original'/rel;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dest)
        baseline[rel]={'exists':True,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'size':p.stat().st_size}
(root/'file-baseline.json').write_text(json.dumps(baseline,ensure_ascii=False,indent=2),encoding='utf-8')
feed=root/'feed_prestige_fixture_20261120.py'
s=feed.read_text(encoding='utf-8').replace("for s in ['GameServer','MapServer']","for s in ['GameServer','MapServer','CenterServer']")
s=s.replace("'surfaces_including_resource_junction':4","'physical_surfaces':4,'surfaces_including_resource_junction':5")
feed.write_text(s,encoding='utf-8',newline='')
print('Center selected-table backup and four-physical-surface feed ready; Center process untouched.')
