import glob,sys,os,json,math,numpy as np
from PIL import Image
import io,struct
def export(k):
 c=json.load(open('cfg.json'))[k]
 meshes=sorted(glob.glob(k+'_*.npz'));a=[np.load(f) for f in meshes]
 v=np.concatenate([m['v'] for m in a]);lo=v.min(0);hi=v.max(0);height=hi[2]-lo[2];theta=math.radians(c['a']);co,si=math.cos(theta),math.sin(theta)
 mat=np.array([[co,-si,0],[0,0,1],[-si,-co,0]])
 blob=bytearray()
 doc={'asset':{'version':'2.0','generator':'X3 • Marina motion study'},'scene':0,'scenes':[{'nodes':[0,3]}],'bufferViews':[],'accessors':[],'meshes':[{'name':'Marina '+k,'primitives':[]}],'images':[],'textures':[],'materials':[]}
 def view(data):
  while len(blob)%4:blob.append(0)
  doc['bufferViews'].append(dict(buffer=0,byteLength=len(data),byteOffset=len(blob)));blob.extend(data)
  return len(doc['bufferViews'])-1
 def acc(data,typ,code=5126,bounds=False):
  d=np.ascontiguousarray(data,dtype={5126:'<f4',5121:'u1',5125:'<u4'}[code]);dic=dict(bufferView=view(d.tobytes()),componentType=code,count=len(d),type=typ)
  if bounds:dic.update(min=np.atleast_1d(d.min(0)).tolist(),max=np.atleast_1d(d.max(0)).tolist())
  doc['accessors'].append(dic);return len(doc['accessors'])-1
 def smooth(x):
  x=np.clip(x,0,1);return x*x*(3-2*x)
 for i,(path,m) in enumerate(zip(meshes,a)):
  ix=m['f'];uv=m['uv'];idx,inds=np.unique(np.column_stack([ix,uv]),axis=0,return_inverse=True)
  sel=idx[:,0].astype('i');uv=idx[:,1:];uv[:,1]=1-uv[:,1]
  p=(m['v'][sel]-(lo+hi)*.5)/height;p[:,2]+=.5;p[:,:2]-=np.array(c['full'][:2])
  u=smooth((p[:,2]-.48)/.22);h=smooth((p[:,2]-c['neck']+.043)/.091)
  ws=np.column_stack([1-u,u*(1-h),u*h,u*0])
  joints=np.tile([0,1,2,0],(len(sel),1))
  attr=dict(POSITION=acc((p@mat.T)*1.8,'VEC3',bounds=True),NORMAL=acc(m['n'][sel]@mat.T,'VEC3'),TEXCOORD_0=acc(uv,'VEC2'),JOINTS_0=acc(joints,'VEC4',5121),WEIGHTS_0=acc(ws,'VEC4'))
  doc['meshes'][0]['primitives'].append(dict(attributes=attr,material=i,indices=acc(inds.ravel(),'SCALAR',5125)))
  img=Image.open('Ponytail_Texture.png' if k=='A' else path[:-4]+'.png').convert('RGB')
  stream=io.BytesIO();img.save(stream,format='JPEG',quality=96,subsampling=0)
  doc['images'].append(dict(bufferView=view(stream.getvalue()),mimeType='image/jpeg'));doc['textures'].append(dict(source=i))
  doc['materials'].append(dict(doubleSided=True,pbrMetallicRoughness={'baseColorTexture':{'index':i},'metallicFactor':0,'roughnessFactor':.8}))
 z=c['neck'];bind=[]
 for y in (0,.48,z):
  T=np.eye(4);T[1,3]=-y*1.8;bind.append(T.T.flatten())
 doc['skins']=[dict(name='Idle proxy • 3 joints',skeleton=0,joints=[0,1,2],inverseBindMatrices=acc(bind,'MAT4'))]
 doc['nodes']=[dict(name='Root',children=[1]),dict(name='Spine',translation=[0,.48*1.8,0],children=[2]),dict(name='Head',translation=[0,(z-.48)*1.8,0]),dict(name='Marina',mesh=0,skin=0)]
 times=np.linspace(0,6,145);t=times*np.pi/3;key=acc(times,'SCALAR',bounds=True)
 sam=[];ch=[]
 for j in (1,2):
  x=.011*np.sin(t) if j==1 else .0185*np.sin(2*t+.2);y=-.0095*np.sin(2*t) if j==1 else c['turn']*.5*np.sin(t)
  q=np.column_stack((np.cos(y)*np.sin(x),np.sin(y)*np.cos(x),-np.sin(y)*np.sin(x),np.cos(y)*np.cos(x)))
  if j==1:q=q[:,[0,2,1,3]];q[:,1]*=-1
  sam.append(dict(input=key,output=acc(q,'VEC4'),interpolation='LINEAR'));ch.append(dict(sampler=j-1,target=dict(node=j,path='rotation')))
 doc['animations']=[dict(name='Idle_06s',channels=ch,samplers=sam)]
 while len(blob)%4:blob.append(0)
 doc['buffers']=[dict(byteLength=len(blob))]
 js=json.dumps(doc,ensure_ascii=True,separators=(',',':')).encode();js+=b' '*(-len(js)%4)
 fn=k+'_Idle.glb'
 with open(fn,'wb') as f:
  f.write(struct.pack('<4sIIII',b'glTF',2,28+len(js)+len(blob),len(js),0x4E4F534A));f.write(js);f.write(struct.pack('<II',len(blob),0x004E4942));f.write(blob)
 print(fn,os.stat(fn).st_size)
for k in sys.argv[1]:export(k)

