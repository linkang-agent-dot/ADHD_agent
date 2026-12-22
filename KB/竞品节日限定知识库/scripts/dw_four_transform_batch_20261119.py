"""Four native Transform-rest single-rig roots; isolated from the frozen fifteen."""
import argparse,bisect,hashlib,json,math,shutil,struct,subprocess,sys,zlib
from pathlib import Path
import numpy as np
from dw_single_rig_batch_20261119 import CACHE,ROOT,OUT as PARENT,read_json,write_json,load_bundle
from collect_eight_game_assets import get
OUT=PARENT/'four_transform'
TARGETS={'WorldTroopSkin_Feiting','WorldTroopSkin_FoodCar','WorldTroopSkin_Huochetou','WorldTroopSkin_DiaoYuQianShuiTing'}
def mat(t,q,s):
    x,y,z,w=[q[k] for k in 'xyzw'];r=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]],float)
    m=np.eye(4);m[:3,:3]=r@np.diag([s[k] for k in 'xyz']);m[:3,3]=[t[k] for k in 'xyz'];return m
def sample(t,rest):
    c=t['m_MuscleClip']['m_Clip']['data'];stream=c['m_StreamedClip'];dense=c['m_DenseClip'];constant=c['m_ConstantClip']['data'];raw=struct.pack('<'+'I'*len(stream['data']),*stream['data']);curves={};off=0
    while off<len(raw):
        time,count=struct.unpack_from('<fi',raw,off);off+=8
        for _ in range(count):
            idx,*co=struct.unpack_from('<i4f',raw,off);off+=20
            if math.isfinite(time) and abs(time)<1e20:curves.setdefault(idx,[]).append((time,co))
    assert off==len(raw);dims={1:3,2:4,3:3,4:3};bindings=t['m_ClipBindingConstant']['genericBindings'];assert all(b['typeID']==4 and b['attribute'] in dims for b in bindings)
    assert sum(dims[b['attribute']] for b in bindings)==stream['curveCount']+dense['m_CurveCount']+len(constant)
    hashpaths={zlib.crc32(p.encode()):p for p in rest};assert all(b['path'] in hashpaths for b in bindings)
    stop=t['m_MuscleClip']['m_StopTime'];fps=int(t['m_SampleRate']);assert fps==t['m_SampleRate'] and fps in [24,30];assert abs(stop*fps-round(stop*fps))<.0001;frames=[]
    for frame in range(round(stop*fps)+1):
        time=min(frame/fps,stop);values=[]
        for i in range(stream['curveCount']):
            ks=curves[i];k=max(0,bisect.bisect_right([x[0] for x in ks],time)-1);kt,co=ks[k];dt=time-kt;values.append(((co[0]*dt+co[1])*dt+co[2])*dt+co[3])
        df=max(0,min(dense['m_FrameCount']-1,round((time-dense['m_BeginTime'])*dense['m_SampleRate'])));dc=dense['m_CurveCount'];values.extend(dense['m_SampleArray'][df*dc:(df+1)*dc]);values.extend(constant);pose={};off=0
        for b in bindings:
            dim=dims[b['attribute']];pose.setdefault(hashpaths[b['path']],{})[{1:'t',2:'q',3:'s',4:'e'}[b['attribute']]]=values[off:off+dim];off+=dim
        frames.append({'time':time,'pose':pose})
    return {'name':t['m_Name'],'fps':fps,'duration':stop,'source_sample_rate':fps,'source_start_time':t['m_MuscleClip']['m_StartTime'],'source_loop_time':t['m_MuscleClip']['m_LoopTime'],'rest':rest,'frames':frames,'original_binding_count':len(bindings),'original_path_ids':[b['path'] for b in bindings],'rest_source':'Exact native prefab Transform hierarchy; no Avatar created'}
def prepare():
    assert shutil.disk_usage('D:/').free>5*2**30
    inv=read_json(PARENT/'inventory.json');env,objects=load_bundle(inv['source_bundle']);cabmap=read_json(CACHE/'dark_war_survival/march_motion/original_index/cab_to_bundle.json');rootcab=read_json(CACHE/'march_prefab_original_components.json')['cab'];old={f['bundle']:f['path'] for f in read_json(ROOT/'美术资产/DarkWar_原资源播放链/原资源播放清单.json')['files']};sources={};records=[];fits=[]
    def transform(gid):
        for ref in objects[int(gid)].read_typetree()['m_Component']:
            ptr=ref.get('component',ref)
            if not ptr['m_FileID'] and objects[int(ptr['m_PathID'])].type.name=='Transform':return objects[int(ptr['m_PathID'])].read_typetree()
        raise AssertionError('Transform missing')
    for row in inv['rows']:
        if row['model'] not in TARGETS:continue
        assert shutil.disk_usage('D:/').free>5*2**30
        mono=next(m for m in row['monos'] if m.get('verified_state_array'));run=next(s for s in mono['verified_state_array'] if s['alias']=='run');actor=int(objects[int(mono['id'])].read(check_read=False).m_GameObject.m_PathID);queue=[(actor,'')];rest={};transforms={}
        while queue:
            gid,path=queue.pop(0);t=transform(gid);assert path not in rest
            rest[path]={'t':t['m_LocalPosition'],'q':t['m_LocalRotation'],'s':t['m_LocalScale']};transforms[path]=str(next(objects[int(ref.get('component',ref)['m_PathID'])].path_id for ref in objects[gid].read_typetree()['m_Component'] if not ref.get('component',ref)['m_FileID'] and objects[int(ref.get('component',ref)['m_PathID'])].type.name=='Transform'))
            for child in t['m_Children']:
                assert child['m_FileID']==0;cg=objects[int(child['m_PathID'])].read_typetree()['m_GameObject']['m_PathID'];cn=objects[cg].read_typetree()['m_Name'];queue.append((cg,(path+'/'+cn).lstrip('/')))
        cab=rootcab if not run['clip']['m_FileID'] else inv['externals'][run['clip']['m_FileID']-1].rsplit('/',1)[-1].lower();bundle=cabmap[cab];paths=([Path(old[bundle])] if bundle in old else [])+[PARENT/'source'/Path(bundle).name,CACHE/'dark_war_survival/march_motion/raw_source'/Path(bundle).name];src=next(p for p in paths if p.is_file());ce,co=load_bundle(src);clip=co[int(run['clip']['m_PathID'])].read_typetree();samples=sample(clip,rest);samples.update(source_bundle=bundle,source_clip_id=str(run['clip']['m_PathID']),source_transform_ids=transforms)
        folder=OUT/'models'/row['model'];folder.mkdir(parents=True,exist_ok=True);glb=folder/(row['model']+'.glb')
        if not glb.is_file():
            original=CACHE/'dark_war_survival/march_motion/blender'/row['model']/(row['model']+'.glb')
            if original.is_file():shutil.copyfile(original,glb)
            else:assert get('dark_war_survival','download','march_motion/batch_20261119_single_rig/four_transform/models/'+row['model']+'/'+row['model']+'.glb',parse=False,url=row['asset']['preview'],max_bytes=4*2**20)==glb
        raw=glb.read_bytes();d=json.loads(raw[20:20+struct.unpack_from('<I',raw,12)[0]]);assert len(d['skins'])==1;pathsbyname={}
        for path in rest:pathsbyname.setdefault(path.rsplit('/',1)[-1],[]).append(path)
        jointpaths={j:pathsbyname[d['nodes'][j]['name']] for j in d['skins'][0]['joints']};assert all(len(p)==1 for p in jointpaths.values());bindingpaths=set(p for f in samples['frames'] for p in f['pose']);missing=bindingpaths-set(p[0] for p in jointpaths.values());assert not missing,('Animated Transform outside exported skin',missing)
        chain=[];t=transform(actor)
        while True:
            chain.append({'name':objects[t['m_GameObject']['m_PathID']].read_typetree()['m_Name'],'t':t['m_LocalPosition'],'q':t['m_LocalRotation'],'s':t['m_LocalScale']})
            if not t['m_Father']['m_PathID']:break
            assert not t['m_Father']['m_FileID'];t=objects[int(t['m_Father']['m_PathID'])].read_typetree()
        chain.reverse();actorworld=np.eye(4)
        for tr in chain:actorworld=actorworld@mat(tr['t'],tr['q'],tr['s'])
        parents={c:i for i,n in enumerate(d['nodes']) for c in n.get('children',[])};globals={}
        def world(j):
            if j not in globals:
                n=d['nodes'][j];m=np.array(n['matrix']).reshape((4,4),order='F') if 'matrix' in n else mat(dict(zip('xyz',n.get('translation',[0,0,0]))),dict(zip('xyzw',n.get('rotation',[0,0,0,1]))),dict(zip('xyz',n.get('scale',[1,1,1]))));globals[j]=(world(parents[j]) if j in parents else np.eye(4))@m
            return globals[j]
        S=np.array([[1,0,0,0],[0,0,1,0],[0,1,0,0],[0,0,0,1]],float);T=np.array([[1,0,0,0],[0,0,-1,0],[0,1,0,0],[0,0,0,1]],float);pairs=[]
        for j,paths in jointpaths.items():
            path=paths[0];sw=np.eye(4)
            for p in ['']+['/'.join(path.split('/')[:i]) for i in range(1,len(path.split('/'))+1)]:
                if p in rest:sw=sw@mat(rest[p]['t'],rest[p]['q'],rest[p]['s'])
            # The actor Transform is already in chain; source rest[''] must not be applied twice.
            actor_without_local=actorworld@np.linalg.inv(mat(rest['']['t'],rest['']['q'],rest['']['s']))
            pairs.append({'joint':d['nodes'][j]['name'],'source_path':path,'glb_world':(T@world(j))[:3,3].tolist(),'unity_world_in_zup':(S@actor_without_local@sw)[:3,3].tolist()})
        x=np.array([p['glb_world'] for p in pairs]);y=np.array([p['unity_world_in_zup'] for p in pairs]);xm=x.mean(0);ym=y.mean(0);xc=x-xm;yc=y-ym;u,s,vt=np.linalg.svd(xc.T@yc);r=vt.T@u.T
        if np.linalg.det(r)<0:vt[-1]*=-1;r=vt.T@u.T
        scale=float(np.sum((xc@r.T)*yc)/np.sum(xc*xc));tr=ym-scale*r@xm;err=np.linalg.norm(scale*x@r.T+tr-y,axis=1);extent=np.linalg.norm(y.max(0)-y.min(0));m=np.eye(4);m[:3,:3]=scale*r;m[:3,3]=tr
        fit={'model':row['model'],'matrix':m.tolist(),'basis_verified':bool(err.max()/extent<1e-4),'relative_max_error':float(err.max()/extent),'anchor_count':len(pairs),'pairs':pairs,'source_transform_actor_chain':chain,'method':'Exact actual prefab Transform rest hierarchy and ancestor TRS, no Avatar. Joint similarity fit to standard glTF Y-up to Blender Z-up.'};assert fit['basis_verified'],fit;fits.append(fit)
        write_json(folder/'original_walk_samples.json',samples)
        animators=[a for a in row['motion_components'] if a['type']=='Animator'];rec={'key':row['key'],'name':row['name'],'model':row['model'],'root_id':row['root_id'],'source_prefab_bundle':inv['source_bundle'],'source_prefab_sha256':inv['source_bundle_sha256'],'run_alias':run,'source_clip_id':str(run['clip']['m_PathID']),'source_clip':samples['name'],'source_clip_bundle':{'bundle':bundle,'path':str(src),'sha256':hashlib.sha256(src.read_bytes()).hexdigest()},'source_sample_rate':samples['fps'],'source_duration_seconds':samples['duration'],'source_loop_time':samples['source_loop_time'],'source_glb':str(glb),'source_glb_sha256':hashlib.sha256(raw).hexdigest(),'source_report_omitted_renderers':row['report'].get('omitted_renderers',[]),'source_particle_count':sum(m['type']=='ParticleSystem' for m in row['motion_components']),'source_transform_actor_id':str(actor),'source_avatar_created':False,'source_applyRootMotion':[a['data'].get('m_ApplyRootMotion') for a in animators],'status':'exact_native_transform_run_prepared'};records.append(rec);print('PREPARED',rec['name'],samples['fps'],samples['duration'],'fit',fit['relative_max_error'],flush=True)
        write_json(OUT/'prepared.json',{'records':records});write_json(OUT/'basis_probe/world_basis_fit.json',fits)
    assert len(records)==4
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('mode',choices=['prepare']);a=ap.parse_args();prepare()
