from pathlib import Path
from PIL import Image,ImageDraw
from render_native_reference import render
R=Path(__file__).parent;bg=Image.open(R/'web-idle-before.png').convert('RGBA');bg=Image.alpha_composite(bg,Image.new('RGBA',bg.size,(0,0,0,round(.74*255))));gallery=Image.new('RGB',(900,574),'#17222d');draw=ImageDraw.Draw(gallery)
for i,(name,progress,purchased)in enumerate([('not-full',29,False),('full',60,False),('purchased',60,True)]):
 panel=render(progress=progress,full=progress>=60,approved_a=True,purchased=purchased);im=Image.alpha_composite(bg,panel);im.save(R/('draft-'+name+'.png'));gallery.paste(im.convert('RGB').resize((300,533)),(i*300,41));draw.text((i*300+5,7),['F6 + APPROVED A: NOT FULL','F6 + APPROVED A: FULL','F6 + APPROVED A: PURCHASED'][i],fill='white')
gallery.save(R/'draft-states-contact.jpg',quality=94);print('Three source-derived static draft states; no live HTML or business rule switched')
