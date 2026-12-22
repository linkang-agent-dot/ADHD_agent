from stage import *
import stage
import functools
from pathlib import Path
root=Path.cwd()
fontpath='C:/Windows/Fonts/'
@functools.lru_cache(100)
def font(size,f='msyhbd'):return ImageFont.truetype(fontpath+f+('.ttc' if 'msyh' in f else '.ttf'),size)
iv='#eef1ed';soft='#a6b8ca';gold='#ffca70';sea='#74e0d1';navy='#0b1521'
def txt(d,x,y,s,z=24,c=iv,f='msyhbd',a='lm'):
 d.text((x,y),s,font=font(z,f),fill=c,anchor=a)
def label(d,xy,tag,name,note,col):
 x,y=xy;d.rounded_rectangle((x,y,x+36,y+36),8,fill=col);txt(d,x+18,y+18,tag,23,navy,'arialbd','mm');txt(d,x+52,y+17,name,24);txt(d,x+52,y+55,note,18,soft,'msyh')
def grad(w,h):
 y,x=np.mgrid[-1:1:complex(h),-1:1:complex(w)]
 r=np.exp(-1.35*x*x-.75*(y+.22)**2)
 return Image.fromarray((np.array([17,33,49])+r[:,:,None]*np.array([36,43,49])).astype('uint8'))
def scene(w,h,close=False):
 i=grad(w,h);d=ImageDraw.Draw(i)
 for a in [0,1]:
  for b in [0,1]:
   x=12 if not a else w-13;y=12 if not b else h-13
   d.line([(x,y+10*(1-2*b)),(x,y),(x+10*(1-2*a),y)],fill='#657887')
 if not close:
  y=int(h*.952);d.ellipse((.21*w,y-.018*h,.79*w,y+.018*h),fill='#122233',outline='#314456',width=1)
 return i
ref=Image.open(next(Path('C:/ADHD_agent/KB/产出-数据分析/P2_节日有效ARPC_20261214/homerun/玛琳娜_王牌击球手/01_皮肤立绘').glob('*.png'))).convert('RGBA')
def place(im,ref,box):
 x,y,w,h=box;ref=ref.copy();ref.thumbnail((w,h),Image.Resampling.LANCZOS);im.paste(ref,(x+(w-ref.width)//2,y+(h-ref.height)//2),ref)
def build(keys):
 return [Model(k) for k in keys]
names=['原画参照','X3 原模型','Tripo 轻量版','Meshy 高精版']
def header(i,t,sub,no):
 d=ImageDraw.Draw(i);w=i.width
 txt(d,46,42,'X3    /    MARINA     +     33',21,gold,'arialbd')
 txt(d,46,91,t,36);txt(d,w-49,45,no,20,sea,'consolab','rm');txt(d,w-49,93,sub,21,soft,'msyh','rm')
 d.line((46,136,w-46,136),fill='#354556',width=2)
def board(models,mode):
 i=Image.new('RGB',(1920,1080),navy);d=ImageDraw.Draw(i)
 top,hh=168,758
 title=['正面与轮廓','面部近景','背面与道具','待机测试','素模检查'][mode]
 hint=['同高正交镜头    /    观察头身比、服装与辨识度','同一盏主光    /    按头部各自取景','检查马尾、球棒和衣服背面的补全','统一测试骨架    /    呼吸、重心与转头','关闭贴图    /    观察轮廓与几何粘连'][mode]
 header(i,'玛琳娜   /   '+title,hint,'MODEL STUDY     %02d  /  05'%(mode+1))
 for j in range(4):
  x=46+j*461
  close=mode==1
  i.paste(scene(444,hh,close or j==0),(x,top))
  if j==0:
   rf=ref.crop((275,0,935,1125)) if close else ref
   place(i,rf,(x+2,top+20,440,hh-40))
  tag=['R','A','B','C'][j];note='定稿立绘   /   33 号球服' if j==0 else ('{:,} 三角面   /   '.format(models[j-1].ntri)+models[j-1].cfg['tex'])
  label(d,(x+4,951),tag,names[j],note,[gold,soft,sea,sea][j])
 return i
def render(models,base,mode,angle=0,t=0):
 stage.buf.clear(0,0,0,0)
 for j,a in enumerate(models):
  a.draw((j*444,0,444,758),angle,int(mode==1),t,int(mode==4),mode==3)
 ctx.copy_framebuffer(stage.dest,stage.buf)
 layer=Image.frombytes('RGBA',stage.dest.size,stage.dest.read(components=4,alignment=1)).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
 im=base.copy()
 for j in range(3):
  reg=layer.crop((j*444,0,(j+1)*444,758));im.paste(reg,(507+j*461,168),reg)
 return im
def test(ms):
 target(1332,758)
 for mode,ang in [(0,0),(1,0),(2,180),(3,30),(4,-38)]:
  i=render(ms,board(ms,mode),mode,ang,.23);i.save(['01_正面','02_近景','03_背面','04_待机','05_素模'][mode]+'.png')
  i.resize((992,558)).save(str(mode)+'p.jpg',quality=95)
def movie(ms):
 target(1332,758)
 rate=24
 pipe=subprocess.Popen(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r',str(rate),'-i','-','-vf','scale=out_color_matrix=bt709','-colorspace','bt709','-pix_fmt','yuv420p','-c:v','libx264','-crf','16','-threads','5','-preset','veryfast','-movflags','+faststart','玛琳娜_三版实模对照.mp4'],stdin=subprocess.PIPE)
 for mode,dur in [(0,6),(1,5),(2,4),(3,6),(4,4)]:
  bg=board(ms,mode)
  for frame in range(rate*dur):
   t=frame/(rate*dur-1);u=t*t*(3-2*t)
   a=[100*u,32*math.sin(2*math.pi*t),105+155*u,0,-50+105*u][mode]
   i=render(ms,bg,mode,a,t);d=ImageDraw.Draw(i);d.rectangle((46,1045,46+round(1827*t),1047),fill=gold);pipe.stdin.write(i.tobytes())
  print('phase',mode,flush=True)
 pipe.stdin.close();assert pipe.wait()==0
if __name__=='__main__':
 ms=build(sys.argv[1])
 if 'movie' in sys.argv:movie(ms)
 else:test(ms)


