"""Import accepted ed art into the assigned WT with official dual DK writer."""
from pathlib import Path
import subprocess,sys,json,shutil,hashlib,uuid
R=Path(__file__).resolve().parents[1];D=R/'界面接手实现_20261106';W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105');F=R.parent/'老虎机美术_20261105'/'_FINAL_可落库'
S=Path('D:/KB_录屏过程稿/产出-数值设计/X3_11月黑五节日/第3包_20261030/老虎机美术_20261105/symbols')
TOOL=Path('C:/ADHD_agent/KB/方法论/tools/x3_dk_register.py')
assert subprocess.check_output(['git','-C',str(W),'branch','--show-current']).decode().strip()=='feature/bf-slot-v1-df-20261105'
video_meta='client/Assets/Res/Video/VideoRes/HeroSkin/celeste_skin04_entrance_sbs.mp4.meta'
dest=W/video_meta
if not dest.exists():
 src=Path('C:/x3-project')/video_meta;assert src.is_file();dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(src.read_bytes())
jobs=[]
for key,file,anchor in [('icon_global_bf_celeste_slotcoin','01_icon_global_bf_celeste_slotcoin.png','icon_global_luckycoin'),('icon_global_bf_celeste_medal','02_icon_global_bf_celeste_medal.png','icon_global_bf_medal'),('icon_item_bf_celeste_medalbox','03_icon_item_bf_celeste_medalbox.png','icon_item_growthbox_select'),('icon_global_bf_celeste_winecoupon','04_icon_global_bf_celeste_winecoupon.png','icon_global_luckycoin')]:
 jobs.append(('Item','Assets/Res/UI/Spirits/ItemIcons',key,F/file,anchor,'user approved'))
jobs.append(('Activity','Assets/Res/UI/Spirits/ActivityImg_Download','img_Activity_slot_bg_celeste',F/'05_img_Activity_slot_bg_celeste.png','img_Activity_halloween_marble_bg','user approved'))
jobs.append(('Video','Assets/Res/Video/VideoRes/HeroSkin','video_celeste_skin03_entrance_sbs',F/'07_celeste_skin03_entrance_sbs.mp4','video_celeste_skin04_entrance_sbs','user approved entrance; no loop variant'))
for suffix in ['medalbox','medal','moonsigil']:
 jobs.append(('Activity','Assets/Res/UI/Spirits/SlotMachine','img_Activity_slot_symbol_celeste_'+suffix,S/('symbol_celeste_'+suffix+'.png'),'img_Activity_slot_machine','recommended A preview; user final A/B not recorded'))
receipt=[]
for ns,objdir,key,src,anchor,status in jobs:
 assert src.is_file(),src
 directory=W/'client'/objdir;directory.mkdir(parents=True,exist_ok=True)
 if not any(directory.glob(src.suffix+'.meta')) and not any(directory.glob('*'+src.suffix+'.meta')):
  main=Path('C:/x3-project/client')/objdir;assert main.is_dir(),('meta template directory missing',main)
  for candidate in main.glob('*'+src.suffix+'.meta'):
   relative='client/'+objdir+'/'+candidate.name
   frozen=subprocess.run(['git','-C',str(W),'show','HEAD:'+relative],capture_output=True)
   if frozen.returncode==0:
    (directory/candidate.name).write_bytes(frozen.stdout);break
  else:raise AssertionError(('no tracked same-directory importer template',objdir))
 existing=(W/'client/Assets/Res/Config/DisplayKey'/('Path_'+ns+'.asset')).read_text(encoding='utf-8')
 if ('- key: DK_'+key+'\n') in existing:
  target=directory/(key+src.suffix);assert target.is_file() and target.read_bytes()==src.read_bytes();receipt.append({'key':'DK_'+key,'status':'previous partial attempt already registered identical source'});continue
 cmd=[sys.executable,'-X','utf8',str(TOOL),'--repo',str(W),'--ns',ns,'--objdir',objdir,'--add','DK_'+key+'='+str(src),'--anchor','DK_'+key+'=DK_'+anchor]
 p=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT);(D/('register_'+key+'.log')).write_bytes(p.stdout)
 receipt.append({'key':'DK_'+key,'source':str(src),'source_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'status':status,'exit':p.returncode,'command':cmd})
 (D/'素材注册回执.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
 print(key,'exit',p.returncode,flush=True)
 if p.returncode:print(p.stdout.decode('utf-8',errors='replace')[-2500:]);raise SystemExit(p.returncode)
meta=W/'client/Assets/Scripts/UI/SlotMachine/UISlotMachine.V5.cs.meta'
assert not meta.exists();meta.write_text('fileFormatVersion: 2\nguid: '+uuid.uuid4().hex+'\n',encoding='utf-8')
