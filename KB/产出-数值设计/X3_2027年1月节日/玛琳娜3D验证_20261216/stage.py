import os,sys,glob,math,time,json,subprocess
sys.path.insert(0,'renderlib')
import moderngl as m,numpy as np
from PIL import Image,ImageDraw,ImageFont
ctx=m.create_standalone_context()
ctx.enable(m.DEPTH_TEST)
pr=ctx.program(vertex_shader="""#version 330
in vec3 pos;in vec3 nor;in vec2 uv;
uniform float angle,zoom,ratio,tilt;
uniform vec3 center;
uniform vec4 motion;
uniform float neck;
out vec3 N;out vec2 U;
mat3 rz(float a){float c=cos(a),s=sin(a);return mat3(c,s,0,-s,c,0,0,0,1);}
mat3 rx(float a){float c=cos(a),s=sin(a);return mat3(1,0,0,0,c,s,0,-s,c);}
mat3 ry(float a){float c=cos(a),s=sin(a);return mat3(c,0,-s,0,1,0,s,0,c);}
void main(){
vec3 p=pos;vec3 n=nor;
float h=smoothstep(neck-.043,neck+.048,p.z);
float b=smoothstep(.48,.70,p.z);
vec3 hinge=vec3(0,0,neck);
mat3 top=rz(motion.w*h)*rx(motion.z*h);
p=top*(p-hinge)+hinge;n=top*n;
vec3 hip=vec3(0,0,.48);
mat3 mid=ry(motion.y*b)*rx(motion.x*b);
p=mid*(p-hip)+hip;n=mid*n;
mat3 V=rx(tilt)*rz(angle);p=V*(p-center);
N=V*n; U=uv;
gl_Position=vec4(p.x*zoom*ratio,p.z*zoom,p.y*.3,1.);
}""",fragment_shader="""#version 330
in vec3 N;in vec2 U;uniform sampler2D albedo;uniform float clay;out vec4 f;
void main(){
vec3 n=normalize(N);vec4 t=texture(albedo,U);
vec3 base=mix(t.rgb,vec3(.72,.76,.81),clay);
float key=max(0.,dot(n,normalize(vec3(-.48,-.83,.64))));
float light=.74+.34*key+.10*max(n.z,0.);
float rim=pow(1.-abs(n.y),3.)*max(0.,dot(n,normalize(vec3(.7,.42,.6))));
vec3 c=base*light+vec3(.28,.31,.36)*rim;
f=vec4(c,1.);
}""")
def cfg(k):
 return json.load(open('cfg.json'))[k]
class Model:
 def __init__(self,k):
  self.k=k
  self.cfg=cfg(k)
  self.items=[]
  files=sorted(glob.glob(k+'_*.npz'))
  meshes=[np.load(f) for f in files]
  allv=np.concatenate([a['v'] for a in meshes])
  lo,hi=allv.min(0),allv.max(0)
  self.ntri=0
  for name,a in zip(files,meshes):
   v=(a['v']-(lo+hi)*.5)/(hi[2]-lo[2]);v[:,2]+=.5
   n=a['n'];ix=a['f']
   self.ntri+=len(ix)//3
   arr=np.column_stack([v[ix],n[ix],a['uv']]).astype('f')
   vao=ctx.vertex_array(pr,[(ctx.buffer(arr.tobytes()),'3f 3f 2f','pos','nor','uv')])
   path='Ponytail_Texture.png' if k=='A' else name[:-4]+'.png'
   im=Image.open(path).convert('RGB').transpose(Image.Transpose.FLIP_TOP_BOTTOM)
   tx=ctx.texture(im.size,3,im.tobytes(),alignment=1);tx.build_mipmaps();tx.anisotropy=4
   self.items.append((vao,tx))
 def draw(self,vp,angle=0,close=0,t=0,clay=0,anim=False):
  x,y,w,h=vp;ctx.viewport=vp
  c=self.cfg
  pr['angle'].value=math.radians(angle+c['a'])
  pr['ratio'].value=h/w;pr['zoom'].value=1.82*(1-close)+c['zoom']*close
  pr['center'].value=tuple(np.array(c['full'])*(1-close)+np.array(c['face'])*close)
  pr['tilt'].value=.025*(1-close)
  pr['neck'].value=c['neck'];pr['clay'].value=clay
  a=t*2*math.pi
  pr['motion'].value=(.022*math.sin(a),.019*math.sin(a*2),.037*math.sin(a*2+.2),c['turn']*math.sin(a)) if anim else (0,0,0,0)
  for vao,tx in self.items:tx.use();vao.render()
def target(w,h,samples=4):
 global buf,dest
 buf=ctx.simple_framebuffer((w,h),samples=samples);dest=ctx.simple_framebuffer((w,h));buf.use()
def grab():
 ctx.copy_framebuffer(dest,buf)
 return Image.frombytes('RGB',dest.size,dest.read(components=3,alignment=1)).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
if __name__=='__main__':
 for k in sys.argv[1:]:
  model=Model(k);target(1200,560);buf.clear(.19,.24,.31)
  for i,angle in enumerate([0,90,180]):model.draw((i*270,0,270,560),angle)
  model.draw((810,0,390,560),0,1)
  grab().save(k+'test.jpg',quality=93);print(k,model.ntri)

