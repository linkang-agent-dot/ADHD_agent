from PIL import Image
import numpy as np, os, glob
D=r'C:\ADHD_agent\KB\产出-数值设计\X3_2027年1月节日\典藏皮肤系统_C059\demo\assets\x3ui'
S=r'C:\x3-project\client\Assets\Res\UI\Spirits'
pairs={
'btn_supreme_set.png':None,
'card_elina_legend.png':'Role/HeroCard/Role_C_47_Skin0*.png',
'hero_bg.png':'BigPictureNoAtlas/img_heros_blue_bg2.*',
'club_bg.png':'BigPictureNoAtlas/img_club_bg_1.*',
'hero_elina_legend.png':'Role/FullLength/Role_F_47_Skin0*.png',
'hero_elina_private.png':'Role/FullLength/Role_F_47_Skin0*.png',
'hero_elina_supreme.png':'Role/FullLength/Role_F_47_Skin0*.png',
'hero_elysia_private.png':'Role/FullLength/Role_F_40_Skin90.png',
'hero_frost_private.png':'Role/FullLength/Role_F_43_Skin90.png',
'sup_panel.png':'HeroSupremeSet/img_hero_supremeset_panel.png',
'sup_track.png':'HeroSupremeSet/*track*.png',
}
def sim(a,b):
    A=Image.open(a).convert('RGBA');B=Image.open(b).convert('RGBA')
    B2=B.resize(A.size)
    x=np.asarray(A).astype(float);y=np.asarray(B2).astype(float)
    return A.size,B.size,round(float(np.abs(x-y).mean()),1)
for f,g in pairs.items():
    a=os.path.join(D,f)
    print('##',f,Image.open(a).size)
    if not g: continue
    for b in glob.glob(os.path.join(S,g)):
        try: print('   ',os.path.relpath(b,S),sim(a,b))
        except Exception as e: print('   ',b,e)
