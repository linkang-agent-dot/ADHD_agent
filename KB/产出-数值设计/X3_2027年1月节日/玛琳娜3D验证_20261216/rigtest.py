from compare import *
from scipy.spatial.transform import Rotation as Rot
import struct
raw=Path('C_Meshy/C_0_result_0.glb').read_bytes()
off=struct.unpack_from('<I',raw,12)[0]
d=json.loads(raw[20:20+off]);blob=bytearray(raw[28+off:]);nodes=d['nodes']
def read(i,n):
 a=d['accessors'][i];v=d['bufferViews'][a['bufferView']]
 return np.frombuffer(blob,dtype={5121:'u1',5125:'<u4',5126:'<f4'}[a['componentType']],count=n*a['count'],offset=v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,n).copy()
v=read(0,3);n=read(1,3);uv=read(2,2);j=read(4,4);w=read(5,4);f=read(6,1);ib=read(7,16).reshape(-1,4,4).transpose(0,2,1)
J=d['skins'][0]['joints'];pa={k:i for i,no in enumerate(nodes) for k in no.get('children',[])}
rest=np.linalg.inv(ib);names={nodes[k]['name']:i for i,k in enumerate(J)}
def rot(a,b,c):return Rot.from_euler('xyz',[a,b,c],degrees=True).as_matrix()
def step(f):return .5-.5*math.cos(math.pi*max(0,min(1,f)))
def pose(t):
 s=step((t-.8)/1.25)*step((5.15-t)/1.35)
 wave=math.sin((t-2.25)*6.9)*step((t-1.8)/.55)*step((4.2-t)/.58)
 b=math.sin(t*math.pi/3)
 mot={'Spine':rot(1.4*b,-4*s,2.7*s+.8*b),'Head':rot(-1.7*b+2*s,5*s+4*b,-6*s),'neck':rot(0,-b,1.8*s),
 'LeftArm':rot(-4,-4,-14),'LeftForeArm':rot(-9,0,-10),
 'RightArm':rot(-4-15*s,2,13-33*s),'RightForeArm':rot(-10-118*s,10*s,3+14*s+wave*5),
 'RightHand':rot(0,76*s,10*wave)}
 qs=[];mats=[]
 for l,k in enumerate(J):
  par=pa[k];parent=mats[J.index(par)] if par in J else np.diag([.01,.01,.01,1])
  no=nodes[k];r=Rot.from_quat(no.get('rotation',[0,0,0,1])).as_matrix()
  if no['name'] in mot:
   wp=rest[J.index(par),:3,:3]*100
   r=wp.T@mot[no['name']]@wp@r
  q=Rot.from_matrix(r).as_quat();qs.append(q)
  m0=np.eye(4);m0[:3,:3]=r;m0[:3,3]=no.get('translation',[0,0,0]);mats.append(parent@m0)
 return np.array(qs),np.array(mats)@ib
def save():
 def add(data,typ):
  while len(blob)%4:blob.append(0)
  ar=np.ascontiguousarray(data,dtype='<f4')
  d['bufferViews'].append(dict(buffer=0,byteOffset=len(blob),byteLength=ar.nbytes))
  blob.extend(ar.tobytes());a=dict(bufferView=len(d['bufferViews'])-1,componentType=5126,count=len(ar),type=typ)
  if typ=='SCALAR':a.update(min=[0],max=[6])
  d['accessors'].append(a);return len(d['accessors'])-1
 times=np.linspace(0,6,145);allq=np.array([pose(t)[0] for t in times]);k=add(times,'SCALAR');ch=[];sam=[]
 for ix,node in enumerate(J):
  for it in range(1,len(times)):
   if np.dot(allq[it,ix],allq[it-1,ix])<0:allq[it,ix]*=-1
  sam.append(dict(input=k,output=add(allq[:,ix],'VEC4'),interpolation='LINEAR'));ch.append(dict(sampler=ix,target=dict(node=node,path='rotation')))
 d['animations']=[dict(name='Marina_Wave_6s',channels=ch,samplers=sam)];d['buffers']=[dict(byteLength=len(blob))]
 js=json.dumps(d,separators=(',',':')).encode();js+=b' '*(-len(js)%4)
 with open('C_Wave.glb','wb') as fp:
  fp.write(struct.pack('<4sIIII',b'glTF',2,28+len(js)+len(blob),len(js),0x4E4F534A));fp.write(js);fp.write(struct.pack('<II',len(blob),0x004E4942));fp.write(blob)
def draw(t,angle=0):
 m=pose(t)[1];M=np.einsum('ij,ijkn->ikn',w,m[j].astype('f'),optimize=True)
 vp=np.einsum('ijk,ik->ij',M[:,:3,:3],v)+M[:,:3,3];np_=np.einsum('ijk,ik->ij',M[:,:3,:3],n)
 vp=vp[:,[0,2,1]];vp[:,1]*=-1;vp/=1.7
 np_=np_[:,[0,2,1]];np_[:,1]*=-1
 vbo.write(np.column_stack((vp,np_,uv[:,0],1-uv[:,1])).astype('f').tobytes())
 stage.buf.clear(0,0,0,0)
 pr['angle'].value=math.radians(angle);pr['zoom'].value=3.65;pr['center'].value=(-.035,0,.762);pr['ratio'].value=H/W;pr['motion'].value=(0,0,0,0);pr['tilt'].value=0;pr['neck'].value=.82;pr['clay'].value=0
 tx.use();vao.render()
 ctx.copy_framebuffer(stage.dest,stage.buf)
 reg=Image.frombytes('RGBA',(W,H),stage.dest.read(components=4,alignment=1)).transpose(Image.Transpose.FLIP_TOP_BOTTOM);i=bg.copy();i.paste(reg,(0,0),reg)
 return i
if __name__=='__main__':
 W,H=1024,896;target(W,H);bg=scene(W,H,True)
 vbo=ctx.buffer(reserve=len(v)*32);vao=ctx.vertex_array(pr,[(vbo,'3f 3f 2f','pos','nor','uv')],ctx.buffer(f.tobytes()))
 im=Image.open('C_0_0.png').convert('RGB').transpose(Image.Transpose.FLIP_TOP_BOTTOM)
 tx=ctx.texture(im.size,3,im.tobytes(),alignment=1);tx.build_mipmaps()
 a=Image.new('RGB',(1200,350))
 for idx,tm in enumerate((.3,1.6,2.5)):
  a.paste(draw(tm).resize((400,350)),(400*idx,0))
 a.save('waveTest.jpg',quality=96)
 if 'save' in sys.argv:save()

 if 'save' in sys.argv:
  pipe=subprocess.Popen(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1024x896','-r','24','-i','-','-vf','scale=out_color_matrix=bt709','-colorspace','bt709','-pix_fmt','yuv420p','-c:v','libx264','-crf','15','-threads','4','-preset','veryfast','-movflags','+faststart','C_抬手测试.mp4'],stdin=subprocess.PIPE)
  for ix in range(144):
   im=draw(ix/24,7*math.sin(ix*math.pi/72));d0=ImageDraw.Draw(im)
   txt(d0,35,45,'C    /    MARINA     +     33',21,gold,'arialbd')
   txt(d0,35,83,'原生骨架  ·  24 关节',18,iv,'msyh')
   pipe.stdin.write(im.tobytes())
  pipe.stdin.close();assert pipe.wait()==0

