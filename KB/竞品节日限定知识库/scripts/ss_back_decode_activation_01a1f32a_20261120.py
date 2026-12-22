"""Decode original streamed activation data, bind by exact source hierarchy CRC."""
import hashlib,json,math,struct,sys,zlib
from pathlib import Path
sys.path.insert(0,'D:/gamelab_cache/tools/python-libs');import UnityPy
E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120');D=E/'原时钟诊断/29201188';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
profile=next(r for r in read(E/'脚本8/十根原生渲染输入预检.json')['records'] if r['id']=='29201188');env=UnityPy.load(profile['source_path']);objs={o.path_id:o for o in env.objects};trs={i:o.read_typetree() for i,o in objs.items() if o.type.name=='Transform'};ag=objs[6060883978838694653].read_typetree()['m_GameObject']['m_PathID'];parent=next(i for i,t in trs.items() if t['m_GameObject']['m_PathID']==ag);paths={}
def walk(pid,path):
 t=trs[pid];paths[zlib.crc32(path.encode())]=path
 for c in t['m_Children']:
  ct=trs[c['m_PathID']];name=objs[ct['m_GameObject']['m_PathID']].read_typetree()['m_Name'];walk(c['m_PathID'],(path+'/' if path else '')+name)
walk(parent,'');p=D/'-2326614781809706820_clip.json';t=read(p);clip=t['m_MuscleClip']['m_Clip']['data'];sc=clip['m_StreamedClip'];bindings=t['m_ClipBindingConstant']['genericBindings'];assert len(bindings)==sc['curveCount']==4 and clip['m_DenseClip']['m_CurveCount']==0 and not clip['m_ConstantClip']['data'];assert all(b['typeID']==1 and b['attribute']==zlib.crc32(b'm_IsActive') for b in bindings)
raw=struct.pack('<'+'I'*len(sc['data']),*sc['data']);pos=0;frames=[]
while pos<len(raw):
 time,n=struct.unpack_from('<fi',raw,pos);pos+=8;keys=[]
 for _ in range(n):
  idx,*coef=struct.unpack_from('<i4f',raw,pos);pos+=20;assert 0<=idx<4 and coef[:3]==[0,0,0] and coef[3] in (0,1);keys.append({'binding':idx,'path':paths[bindings[idx]['path']],'value':int(coef[3])})
 frames.append({'time':time if math.isfinite(time) and abs(time)<1e30 else ('end_sentinel' if time>0 else 'start_sentinel'),'keys':keys})
assert pos==len(raw)
r={'id':'29201188','source_root':profile['source_path'],'source_root_sha256':sha(Path(profile['source_path'])),'clip_tree':str(p),'clip_tree_sha256':sha(p),'source_clip_loop':t['m_MuscleClip']['m_LoopTime'],'source_clip_stop':t['m_MuscleClip']['m_StopTime'],'bindings':[dict(b,path_string=paths[b['path']]) for b in bindings],'step_keys':frames,'decoder_reference':'https://github.com/Perfare/AssetStudio/blob/master/AssetStudio/Classes/AnimationClip.cs#L423-L512','source_assets_changed':False,'clock_gate_exception_granted':False}
out=D/'原父激活曲线_已解码.json';out.write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'out':str(out),'loop':r['source_clip_loop'],'stop':r['source_clip_stop'],'frames':frames},ensure_ascii=False))
