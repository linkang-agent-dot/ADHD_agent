src=open('rigtest.py',encoding='utf8').read().split(' a=Image.new')[0]
exec(src)
a=Image.new('RGB',(1080,370))
for idx,ang in enumerate([-110,-72,-35,30,65,105]):
 exec(src[src.index('def pose'):src.index('def save')].replace('0,-14*s,7*wave',f'0,{ang}*s,7*wave'))
 a.paste(draw(2.5).crop((30,0,450,650)).resize((180,279)),(180*idx,0))
 txt(ImageDraw.Draw(a),idx*180+15,300,str(ang))
a.save('hands.jpg',quality=95)
