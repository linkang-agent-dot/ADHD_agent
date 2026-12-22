from pathlib import Path
from PIL import Image,ImageDraw
p=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117\dark_war_survival\march_motion\blender\WorldTroopSkin_Jingche');im=Image.new('RGB',(768,550));dr=ImageDraw.Draw(im)
for i,n in enumerate(['xp','xm','yp','ym','zp','zm']):
 pic=Image.open(p/('view_'+n+'.png'));im.paste(pic,(i%3*256,i//3*275));dr.text((i%3*256+8,i//3*275+256),n,fill='white')
im.save(p/'camera_axis_contact.png')
