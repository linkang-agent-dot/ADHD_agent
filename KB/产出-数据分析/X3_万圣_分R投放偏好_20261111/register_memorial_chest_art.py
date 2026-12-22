"""将用户定稿256图与同族导入设置接入专用DK，仅修改道具180200的图标格。"""
from pathlib import Path
import csv
import io
import re
import shutil
import subprocess
import uuid
from PIL import Image

ROOT = Path(r'C:\x3p-wt-memorial-chest-art-20261111')
HERE = Path(__file__).resolve().parent
SOURCE = HERE / '美术/纪念卡自选宝箱_20261111/FINAL_用户定稿/icon_item_memorial_card_choice_chest_256.png'
DK = 'DK_icon_memorial_card_choice_chest'
OBJECT_DIR = 'Assets/Res/UI/Spirits/ItemIcons'
assert subprocess.check_output(['git','-C',str(ROOT),'branch','--show-current'],text=True).strip() == 'feature/memorial-card-choice-chest-art-dev-20261111'
im = Image.open(SOURCE)
assert im.size == (256,256) and im.mode == 'RGBA' and im.getextrema()[3][0] == 0
destination = ROOT / 'client' / OBJECT_DIR / (DK[3:] + '.png')
assert not destination.exists() and not Path(str(destination)+'.meta').exists()
template = (ROOT / 'client' / OBJECT_DIR / 'icon_Chest_4.png.meta').read_text(encoding='utf-8')
assert 'textureType: 8' in template and 'spriteMode: 1' in template
meta = re.sub(r'^guid: [0-9a-f]{32}', 'guid: '+uuid.uuid4().hex, template, count=1, flags=re.M)
meta = re.sub(r'spriteID: [0-9a-f]{32}', 'spriteID: '+uuid.uuid4().hex, meta, count=1)
shutil.copyfile(SOURCE,destination)
Path(str(destination)+'.meta').write_text(meta,encoding='utf-8',newline='\n')
subprocess.run(['python',r'C:\ADHD_agent\KB\方法论\tools\x3_dk_register.py','--repo',str(ROOT),'--ns','Chest&Key','--objdir',OBJECT_DIR,'--add',DK+'='+str(destination),'--anchor',DK+'=DK_icon_key_4'],check=True)
table = ROOT / 'gdconfig/tsv/Item__Item.tsv'
raw = table.read_bytes()
rows = list(csv.reader(io.StringIO(raw.decode('utf-8-sig')),delimiter='\t'))
header = next(row for row in rows if row and row[0]=='ID')
column = header.index('DK_Icon')
lines = raw.splitlines(keepends=True)
changed = 0
for index,line in enumerate(lines):
    body = line.rstrip(b'\r\n')
    fields = body.split(b'\t')
    if fields[0] == b'180200':
        assert fields[column] == b'DK_icon_Chest_4'
        fields[column] = DK.encode('ascii')
        lines[index] = b'\t'.join(fields) + line[len(body):]
        changed += 1
assert changed == 1
table.write_bytes(b''.join(lines))
print('REGISTERED',DK,'Item180200 only')
