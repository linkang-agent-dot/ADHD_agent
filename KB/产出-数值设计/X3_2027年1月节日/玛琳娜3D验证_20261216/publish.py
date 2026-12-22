import numpy as np,struct,json,base64,io
from scipy.spatial.transform import Rotation
from pathlib import Path
from PIL import Image
def b64(x):return base64.b64encode(x.tobytes() if hasattr(x,"tobytes") else x).decode()
def pack(p):
 raw=Path(p).read_bytes();off=struct.unpack_from('<I',raw,12)[0];d=json.loads(raw[20:20+off]);blob=raw[28+off:];nodes=d['nodes']
 def read(i):
  a=d['accessors'][i];v=d['bufferViews'][a['bufferView']]
  return np.frombuffer(blob,dtype={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']],count={'VEC2':2,'VEC3':3,'VEC4':4,'SCALAR':1,'MAT4':16}[a['type']]*a['count'],offset=v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(a['count'],-1).copy()
 s=d['skins'][0];J=s['joints'];ib=read(s['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
 m=d['meshes'][0]['primitives'][0];attr=m['attributes'];arr=np.column_stack([read(attr[key]) for key in ('POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0')]).astype('f')
 ix=read(m['indices']).astype('<u4')
 pa={k:i for i,no in enumerate(nodes) for k in no.get('children',[])}
 an=d['animations'][0];tracks={}
 for ch in an['channels']:
  sam=an['samplers'][ch['sampler']];track=read(sam['output']);tracks[ch['target']['node'],ch['target']['path']]=(read(sam['input']).ravel(),track)
 frames=[]
 for t in np.linspace(0,6,145):
  cache={}
  def matrix(k):
   if k in cache:return cache[k]
   def val(name,default):
    if (k,name) in tracks:
     times,track=tracks[k,name];return track[np.argmin(abs(times-t))]
    return nodes[k].get(name,default)
   x=np.eye(4);x[:3,3]=val('translation',[0,0,0]);x[:3,:3]=Rotation.from_quat(val('rotation',[0,0,0,1])).as_matrix()@np.diag(val('scale',[1,1,1]))
   if k in pa:x=matrix(pa[k])@x
   cache[k]=x;return x
  frames.append(np.array([matrix(k) for k in J])@ib)
 mats=np.array(frames).transpose(0,1,3,2).astype('<f4')
 t=d['materials'][0]['pbrMetallicRoughness']['baseColorTexture']['index'];u=d['bufferViews'][d['images'][d['textures'][t]['source']]['bufferView']];o=u.get('byteOffset',0)
 im=Image.open(io.BytesIO(blob[o:o+u['byteLength']])).convert('RGB')
 q=io.BytesIO();im.save(q,format='JPEG',quality=95,subsampling=0)
 return dict(v=b64(arr),f=b64(ix),bones=len(J),t=b64(q.getvalue()),frames=b64(mats),h=float(arr[:,1].max()))
data=[pack(x) for x in ['A_Idle.glb','B_Idle.glb','C_Face_Wave.glb']]
print([(i['bones'],i['h']) for i in data])
Path('Marina.html').write_text(Path('viewer.tpl').read_text(encoding='utf-8-sig').replace('@@DATA@@',json.dumps(data)),encoding='utf8')


