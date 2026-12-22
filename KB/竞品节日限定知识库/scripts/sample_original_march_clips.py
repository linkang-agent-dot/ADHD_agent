"""Sample original Unity generic Transform clips (streamed+dense+constant channels).
Binary layout checked against Perfare/AssetStudio AnimationClip.cs / ModelConverter.cs.
https://github.com/Perfare/AssetStudio/blob/master/AssetStudio/Classes/AnimationClip.cs
"""
import json,struct,math,bisect
from collect_eight_game_assets import CACHE

def sample_clip(t,avatar):
 c=t['m_MuscleClip']['m_Clip']['data'];stream=c['m_StreamedClip'];dense=c['m_DenseClip'];constant=c['m_ConstantClip']['data']
 data=struct.pack('<'+'I'*len(stream['data']),*stream['data']);curves={};offset=0
 while offset<len(data):
  time,count=struct.unpack_from('<fi',data,offset);offset+=8
  for _ in range(count):
   index,*co=struct.unpack_from('<i4f',data,offset);offset+=20
   if math.isfinite(time) and abs(time)<1e20:curves.setdefault(index,[]).append((time,co))
 dims={1:3,2:4,3:3,4:3};bindings=t['m_ClipBindingConstant']['genericBindings'];assert all(b['typeID']==4 and b['attribute'] in dims for b in bindings)
 n=sum(dims[b['attribute']] for b in bindings);assert n==stream['curveCount']+dense['m_CurveCount']+len(constant),(n,stream['curveCount'],dense['m_CurveCount'],len(constant))
 tos=dict(avatar['m_TOS']);sk=avatar['m_Avatar']['m_AvatarSkeleton']['data'];rest=avatar['m_Avatar']['m_AvatarSkeletonPose']['data']['m_X'];restmap={tos.get(k,str(k)):v for k,v in zip(sk['m_ID'],rest)}
 stop=t['m_MuscleClip']['m_StopTime'];fps=30;frames=[]
 for frame in range(round(stop*fps)+1):
  time=min(frame/fps,stop);v=[]
  for i in range(stream['curveCount']):
   ks=curves[i];ts=[x[0] for x in ks];k=max(0,bisect.bisect_right(ts,time)-1);kt,co=ks[k];dt=time-kt
   v.append(((co[0]*dt+co[1])*dt+co[2])*dt+co[3])
  df=max(0,min(dense['m_FrameCount']-1,round((time-dense['m_BeginTime'])*dense['m_SampleRate'])));dc=dense['m_CurveCount'];v.extend(dense['m_SampleArray'][df*dc:(df+1)*dc]);v.extend(constant)
  pose={};off=0
  for b in bindings:
   path=tos[b['path']];dim=dims[b['attribute']];pose.setdefault(path,{})[{1:'t',2:'q',3:'s',4:'e'}[b['attribute']]]=v[off:off+dim];off+=dim
  frames.append({'time':time,'pose':pose})
 return {'name':t['m_Name'],'fps':fps,'duration':stop,'source_sample_rate':t['m_SampleRate'],'source_start_time':t['m_MuscleClip']['m_StartTime'],'source_loop_time':t['m_MuscleClip']['m_LoopTime'],'rest':restmap,'frames':frames,'original_binding_count':len(bindings),'original_path_ids':[b['path'] for b in bindings]}

def main():
 deps=json.loads((CACHE/'march_original_motion_dependencies.json').read_text(encoding='utf-8'))
 for fid,model,clip in [(53,'WorldTroopSkin_Dva02','Dva02_walk'),(46,'WorldTroopSkin_Jingche','jingche02_walk')]:
  b=next(x for x in deps if x['fileid']==fid);t=next(o['data'] for o in b['objects'] if o['type']=='AnimationClip' and o['data']['m_Name']==clip);a=next(o['data'] for o in b['objects'] if o['type']=='Avatar')
  out=sample_clip(t,a);out['source_bundle']=b['bundle'];out['source_clip_id']=str(next(o['id'] for o in b['objects'] if o['type']=='AnimationClip' and o['data']['m_Name']==clip))
  p=CACHE/'dark_war_survival/march_motion/blender'/model/'original_walk_samples.json';p.write_text(json.dumps(out,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8');print(model,clip,len(out['frames']),'frames',out['original_binding_count'],'bindings',flush=True)
if __name__=='__main__':main()
