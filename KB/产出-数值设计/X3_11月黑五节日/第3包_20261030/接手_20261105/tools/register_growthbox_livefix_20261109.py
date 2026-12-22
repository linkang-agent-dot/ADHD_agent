from pathlib import Path
import subprocess,sys,json
R=Path(__file__).resolve().parents[1];D=R/'Unity实机_20261109';W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105')
for rel in ['client/Assets/Editor/Config/DisplayKey/Display_Item.asset','client/Assets/Res/Config/DisplayKey/Path_Item.asset']:
 p=D/('growthbox_before_'+Path(rel).name)
 assert not p.exists();p.write_bytes((W/rel).read_bytes())
rel='client/Assets/Res/UI/Spirits/ItemIcons/AllianceRedPacket_icon_Goblet01.png.meta'
p=W/rel
assert not p.exists();p.write_bytes(subprocess.check_output(['git','-C',str(W),'show','HEAD:'+rel]))
cmd=[sys.executable,'-X','utf8','C:/ADHD_agent/KB/方法论/tools/x3_dk_register.py','--repo',str(W),'--ns','Item','--objdir','Assets/Res/UI/Spirits/ItemIcons','--add','DK_icon_item_bf_celeste_growthbox='+str(R/'随机养成箱与船只技能_用户调整/美术/icon_item_bf_celeste_growthbox.png'),'--anchor','DK_icon_item_bf_celeste_growthbox=DK_icon_item_growthbox_select']
r=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT);(D/'随机养成箱DK注册.log').write_bytes(r.stdout)
print(r.stdout.decode('utf-8',errors='replace')[-2000:]);assert r.returncode==0
