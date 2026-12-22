from compare import *
a=build('CDE')
target(592,752)
img=Image.new('RGB',(1920,1080),navy)
header(img,'玛琳娜   /   减面测试','相同镜头与 2,048 px 色贴图    /    右侧为同模减面','GEOMETRY     C  /  C−')
d=ImageDraw.Draw(img)
for col in range(3):
 x=46+col*615
 base=scene(592,752,True)
 if False:
  place(base,ref.crop((355,0,888,675)),(0,0,592,752))
 else:
  md=a[col];md.cfg.update(face=[0,0,.866],zoom=10.7)
  stage.buf.clear(0,0,0,0);md.draw((0,0,592,752),0,1)
  ctx.copy_framebuffer(stage.dest,stage.buf)
  s=Image.frombytes('RGBA',stage.dest.size,stage.dest.read(components=4,alignment=1)).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
  base.paste(s,(0,0),s)
 img.paste(base,(x,165))
 label(d,(x+8,945),['1','2','3'][col],['原始网格   /   297,422 三角面','常规减面   /   30,039 三角面','保脸减面   /   40,150 三角面'][col],['24 关节   ·   GLB 24.74 MB','24 关节   ·   GLB 11.06 MB','24 关节   ·   GLB 11.35 MB'][col],gold if not col else sea)
img.save('C_三档细节.png');img.resize((1040,585)).save('ep.jpg',quality=95)

