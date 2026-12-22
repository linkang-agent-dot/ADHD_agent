import subprocess, os, json, re
REF='origin/dev_festival'; G=['git','-C','C:/x3-project']
dk=json.load(open('D:/AminaRes/dk.json',encoding='utf-8'))
paths=set()
for d,v in dk.items():
    for f in v['files']:
        if not f.startswith('?'): paths.add(f)
def disp_file(key):
    t=subprocess.run(G+['show',f'{REF}:client/Assets/Editor/Config/DisplayKey/Display_FishingGame.asset'],capture_output=True).stdout.decode()
    m=re.search(r'- key: %s\n\s+type: .*\n\s+desc: .*\n\s+guid: (\w+)'%key,t); g=m.group(1)
    out=subprocess.run(G+['grep','-l','guid: '+g,REF,'--','*.meta'],capture_output=True).stdout.decode().split('\n')[0]
    return out.split(':',1)[1][:-5]
fish={}
for k in ['FishingGame_AminaSternPosterV7','FishingGame_AminaSternIdleV7Video','FishingGame_AminaEnterReel20261113Video','FishingGame_AminaSternReelLoopV7cVideo','FishingGame_AminaCatchHold20261113Video','FishingGame_AminaReturnIdle20261113Video','FishingGame_AminaSternHookBridgeV7cVideo','FishingGame_AminaSternCatchV7dVideo']:
    fish['DK_'+k]=disp_file(k); paths.add(fish['DK_'+k])
extra=['client/Assets/Res/Video/HeroClubVideo/RoleF1020_102004_idle_sbs.mp4','client/Assets/Res/UI/Spirits/MemorialCardUpgrade/Amina/img_memorial_card_101_memory1.png','client/Assets/Res/UI/Spirits/MemorialCardUpgrade/Amina/img_memorial_card_101_memory2.png','client/Assets/Res/UI/Spirits/Club/images/mask/RoleF1020_0_mask.png','client/Assets/Res/UI/Spirits/Club/images/mask/RoleF1020_102090_mask.png']
for e in extra: paths.add(e)
json.dump(fish,open('D:/AminaRes/fish.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
os.makedirs('D:/AminaRes/files',exist_ok=True)
for p in sorted(paths):
    if p.endswith('.prefab'): continue
    dst='D:/AminaRes/files/'+p.split('/')[-1]
    blob=subprocess.run(G+['cat-file','-p',f'{REF}:{p}'],capture_output=True).stdout
    if blob.startswith(b'version https://git-lfs'):
        blob=subprocess.run(['git','-C','C:/x3-project','lfs','smudge',p],input=blob,capture_output=True).stdout
    open(dst,'wb').write(blob); print(len(blob),p)
