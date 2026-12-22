"""仅复制已批准的原件、注册独立DK；旧原图视频及其GUID保持。"""
import hashlib
import json
import re
import shutil
import subprocess
import sys
import uuid
from pathlib import Path

ROOT = Path(__file__).parent
WT = Path('E:/x3p-wt-fishing-web-restore-20261112')
WEB = Path('C:/ADHD_agent/KB/产出-交互原型/X3_2026黑五钓鱼_20261111/revision-v2')
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def meta_from(target, template):
    if target.exists():
        return
    text = template.read_text(encoding='utf-8-sig')
    text = re.sub(r'(?m)^guid: [0-9a-f]{32}', 'guid: '+uuid.uuid4().hex, text, count=1)
    text = re.sub(r'spriteID: [0-9a-f]{32}', 'spriteID: '+uuid.uuid4().hex, text)
    target.write_text(text, encoding='utf-8')

motions = json.loads((WEB/'motion-approved.json').read_text(encoding='utf-8'))
folder = WT/'client/Assets/Res/Video/VideoRes/FishingGame'
assert folder.is_dir()
template = folder/'AminaSternReelLoopV7.mp4.meta'
jobs = [('hook','DK_FishingGame_AminaSternHookBridgeV7cVideo'),
        ('reel','DK_FishingGame_AminaSternReelLoopV7cVideo'),
        ('lift','DK_FishingGame_AminaSternCatchV7dVideo')]
receipt = []
cmd = [sys.executable, '-X', 'utf8', 'C:/ADHD_agent/KB/方法论/tools/x3_dk_register.py',
       '--repo',str(WT),'--ns','FishingGame','--objdir','Assets/Res/Video/VideoRes/FishingGame']
anchor = 'DK_FishingGame_AminaSternReelLoopV7Video'
for role, key in jobs:
    source = Path(motions[role]['path'])
    assert source.is_file(), source
    target = folder/(key[3:]+source.suffix)
    if not target.exists():
        meta_from(Path(str(target)+'.meta'),template)
        cmd += ['--add',key+'='+str(source),'--anchor',key+'='+anchor]
    anchor = key
    receipt.append({'role':role,'key':key,'source':str(source),'target':str(target),'sha256':sha(source),'approval':motions[role]['approval']})
if '--add' in cmd:
    subprocess.run(cmd,check=True)
display = WT/'client/Assets/Editor/Config/DisplayKey/Display_FishingGame.asset'
text = display.read_text(encoding='utf-8')
for _,key in jobs:
    pattern = r'(?ms)(  - key: '+re.escape(key[3:])+r'\n.*?    exportCode:) 0'
    text,n = re.subn(pattern,r'\g<1> 1',text)
    assert n==1 or ('  - key: '+key[3:] in text and '    exportCode: 1' in text),(key,n)
display.write_text(text,encoding='utf-8')
constants = WT/'client/Assets/Scripts/Config/DisplayKeyConfig.cs'
text=constants.read_text(encoding='utf-8-sig')
marker='    public class DisplayKeyConfig\n    {\n'
assert text.count(marker)==1
added=''.join('        public const string '+key+' = "'+key+'";\n' for _,key in jobs if 'public const string '+key+' =' not in text)
text=text.replace(marker,marker+added,1)
constants.write_text(text,encoding='utf-8')
for item in receipt:
    assert sha(Path(item['target']))==item['sha256']

frame_source=WEB/'reward-extract/reward_empty_frame_final.png'
frame_dir=WT/'client/Assets/Res/UI/Spirits/FishingHarvest20261112'
frame_dir.mkdir(parents=True,exist_ok=True)
frame_key='DK_FishingGame_HarvestEmptyFrame20261112'
frame=frame_dir/(frame_key[3:]+'.png')
sprite_template=WT/'client/Assets/Res/UI/Spirits/FishingPiggy20261111'
templates=list(sprite_template.glob('*.png.meta'))
assert templates,sprite_template
meta_from(Path(str(frame)+'.meta'),templates[0])
if not frame.exists():
    subprocess.run([sys.executable,'-X','utf8','C:/ADHD_agent/KB/方法论/tools/x3_dk_register.py',
                    '--repo',str(WT),'--ns','FishingGame','--objdir','Assets/Res/UI/Spirits/FishingHarvest20261112',
                    '--add',frame_key+'='+str(frame_source),'--anchor',frame_key+'='+jobs[-1][1]],check=True)
assert sha(frame)==sha(frame_source)
folder_meta=Path(str(frame_dir)+'.meta')
if not folder_meta.exists():
    folder_meta.write_text('fileFormatVersion: 2\nguid: '+uuid.uuid4().hex+'\nfolderAsset: yes\nDefaultImporter:\n  externalObjects: {}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n',encoding='utf-8')
receipt.append({'role':'approved_empty_card_frame','key':frame_key,'source':str(frame_source),'target':str(frame),'sha256':sha(frame)})
cs=WT/'client/Assets/Scripts/UI/Actv/UIActvMainPanel.FishingMaster.cs'
meta_from(Path(str(cs)+'.meta'),cs.with_name('UIActvMainPanel.cs.meta'))
(ROOT/'reports/approved-assets.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'copied_originals':len(receipt),'all_source_sha_equal':True},ensure_ascii=False))
