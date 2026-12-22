import csv, hashlib, io, json, shutil, subprocess
from pathlib import Path

ROOT = Path(__file__).parent
REPO = 'C:/x3-project'
manifest = json.loads((ROOT/'sources.json').read_text(encoding='utf-8'))
paths = ['client/Assets/Scripts/UI/CardBook/UICardBook.cs',
         'client/Assets/Scripts/UI/Main/UIGiftPack.cs',
         'client/Assets/Scripts/UI/Actv/UIActvMainPanel.cs',
         'client/Assets/Res/UI/Prefab/Player/UIPlayerInfo.prefab']
for branch, entry in manifest.items():
    sha = entry['sha']
    for path in paths:
        raw = subprocess.check_output(['git', '-C', REPO, 'show', sha+':'+path])
        target = ROOT/branch/Path(path).name
        target.write_bytes(raw)
        print(branch, Path(path).name)
    raw = subprocess.check_output(['git','-C',REPO,'show',sha+':gdconfig/tsv/ActvOnline__ActvOnline.tsv'])
    rows = list(csv.reader(io.StringIO(raw.decode('utf-8-sig')), delimiter='\t'))
    header = next(row for row in rows if row and row[0] == 'ID')
    row = next(row for row in rows if row and row[0] == '106113')
    record = dict(zip(header, row))
    (ROOT/branch/'AO106113.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf-8')
    print('AO106113',json.dumps({k:v for k,v in record.items() if k in ['ID','列1','UIOverride','GroupId','ChainPackID']},ensure_ascii=False))

pictures = [
    ('现状_鉴赏家手册_20261120.png', ROOT.parent/'runtime/black-handbook-prefab-v4.png', '2026-11-20 本会话 Unity local3080 QA32693，黑金页签；直接UIData进入手册，非海域藏品入口全链路复现'),
    ('原界面_大收藏家主界面_20261026.png', Path('C:/ADHD_agent/KB/产出-交互原型/X3_节日集卡册界面_20261026/_refs/X3现役集卡册界面.png'), '2026-10-26 Unity 大收藏家主界面；来源目录说明明确标注实机截图；历史证据，非本轮现场')]
out=[]
for name, source, provenance in pictures:
    assert source.is_file(), source
    target=ROOT/name
    shutil.copy2(source,target)
    assert target.read_bytes()==source.read_bytes()
    out.append({'file':name,'source':str(source),'provenance':provenance,'sha256':hashlib.sha256(target.read_bytes()).hexdigest()})
(ROOT/'截图来源.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
print('screenshots', len(out))
