"""Stage exact DW multi-rig world/run inputs. Rendering requires explicit render-go mode."""
import argparse,hashlib,json,math,shutil,struct,subprocess,sys,zipfile,zlib
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent.parent
CACHE=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117')
DIR=CACHE/'dark_war_survival/march_motion'
OUT=DIR/'batch_20261119_multirig'
REPORT=Path(r'C:\ADHD_agent\CodexMemory\handoffs\2026-11-18_上夜班_21016f27\sub-agent\explorer_01a46b18\dw_multirig_readonly_inventory.json')
sys.path.insert(0,r'D:\gamelab_cache\tools\python-libs')
import UnityPy
from sample_original_march_clips import sample_clip
from collect_eight_game_assets import get

def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def canon(v):
    if isinstance(v,dict):return {k:canon(x) for k,x in v.items()}
    if isinstance(v,(tuple,list)):return [canon(x) for x in v]
    if isinstance(v,int) and not isinstance(v,bool) and abs(v)>2**53:return str(v)
    if isinstance(v,float) and not math.isfinite(v):return None
    return v
def write(p,d):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(canon(d),ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def guard():assert shutil.disk_usage('D:/').free>=5*2**30,'D below5GiB: stop sources/batch'
def load(raw):return UnityPy.load(raw[8:] if raw.startswith(b'UnityRawUnityFS\0') else raw)
def trs(t,q,s):
    x,y,z,w=q;n=x*x+y*y+z*z+w*w;assert n>1e-12
    k=2/n;xx=x*x*k;yy=y*y*k;zz=z*z*k;xy=x*y*k;xz=x*z*k;yz=y*z*k;wx=w*x*k;wy=w*y*k;wz=w*z*k
    m=np.array([[1-yy-zz,xy-wz,xz+wy,t[0]],[xy+wz,1-xx-zz,yz-wx,t[1]],[xz-wy,yz+wx,1-xx-yy,t[2]],[0,0,0,1]],dtype=float)
    m[:3,:3]=m[:3,:3]@np.diag(s);return m
def original(v):return trs([v['t'][k] for k in 'xyz'],[v['q'][k] for k in 'xyzw'],[v['s'][k] for k in 'xyz'])
def node_matrix(v):return np.array(v['matrix']).reshape(4,4,order='F') if 'matrix' in v else trs(v.get('translation',[0,0,0]),v.get('rotation',[0,0,0,1]),v.get('scale',[1,1,1]))

def stage():
    guard();report=read(REPORT);cabmap=read(DIR/'original_index/cab_to_bundle.json')
    input_apk=Path(r'D:\gamelab_cache\_awm\20261117\darkwar_smoke\input\install_time_pack.apk');assert input_apk.is_file()
    apk=zipfile.ZipFile(input_apk);members={Path(n).name:n for n in apk.namelist() if not n.endswith('/')};loaded={}
    def object_ref(ref):
        cab=ref['cab'];bundle=cabmap[cab];filename=Path(bundle).name
        if cab not in loaded:
            candidates=[DIR/'raw_source'/filename,Path(r'D:\gamelab_cache\dw_native_20261117\bundles')/filename,OUT/'source'/filename]
            p=next((p for p in candidates if p.is_file()),None)
            if p is None:
                guard();member=members[filename];assert apk.getinfo(member).file_size<=4*2**20
                p=OUT/'source'/filename;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(apk.read(member))
                write(p.with_suffix(p.suffix+'.local-source.json'),{'source_apk':str(input_apk),'apk_member':member,'bytes':p.stat().st_size,'sha256':sha(p),'bundle':bundle})
            env=load(p.read_bytes());loaded[cab]=(env,{o.path_id:o for o in env.objects},p,bundle)
        env,objects,p,bundle=loaded[cab];o=objects[int(ref['path_id'])]
        return o,{'bundle':bundle,'path':str(p),'sha256':sha(p),'cab':cab,'path_id':str(o.path_id),'type':o.type.name}
    output=[];gaps=[]
    for model,item in report['records'].items():
        if model=='WorldTroop_PurpleBoss':continue
        try:
            guard();coverage=item['pose_coverage'];assert len(coverage)==1 and not coverage[0].get('error')
            coverage=coverage[0];actor=coverage['actor'];animation=next(a for a in item['source']['animations'] if a['path']==actor)
            run=next(s['clip'] for s in animation['states'] if s['alias']=='run');assert run['path_id']==coverage['run_path_id']
            clip_obj,clip_source=object_ref(run);assert clip_obj.type.name=='AnimationClip';clip=clip_obj.read_typetree()
            avatar_ref=coverage['avatar'];avatar_source=None
            if int(avatar_ref['path_id']):
                avatar_obj,avatar_source=object_ref(avatar_ref);assert avatar_obj.type.name=='Avatar';avatar=avatar_obj.read_typetree()
            else:
                rest={('' if path==actor else path[len(actor)+1:]):v for path,v in item['source']['transform_rest'].items() if path==actor or path.startswith(actor+'/')}
                pairs=[(zlib.crc32(path.encode())&0xffffffff,path) for path in rest];assert len(dict(pairs))==len(pairs)
                assert all(b['path'] in dict(pairs) for b in clip['m_ClipBindingConstant']['genericBindings'])
                avatar={'m_TOS':pairs,'m_Avatar':{'m_AvatarSkeleton':{'data':{'m_ID':[h for h,p in pairs]}},'m_AvatarSkeletonPose':{'data':{'m_X':[rest[p] for h,p in pairs]}}}}
            samples=sample_clip(clip,avatar);samples.update(source_bundle=clip_source['bundle'],source_clip_id=run['path_id'],source_avatar_id=avatar_ref['path_id'] if int(avatar_ref['path_id']) else None,source_avatar_basis=coverage['avatar_basis'])
            folder=OUT/'models'/model;folder.mkdir(parents=True,exist_ok=True);target=folder/(model+'.glb');glb_info=item['glb'];assert glb_info['original_total_bytes']<=4*2**20
            if not target.is_file():
                cached=DIR/'blender'/model/(model+'.glb')
                if cached.is_file():shutil.copyfile(cached,target)
                else:
                    p=get('dark_war_survival','download','march_motion/batch_20261119_multirig/models/'+model+'/'+model+'.glb',parse=False,url=glb_info['url'],max_bytes=4*2**20);assert p==target
            raw=target.read_bytes();jsize=struct.unpack_from('<I',raw,12)[0];gltf=json.loads(raw[20:20+jsize]);assert hashlib.sha256(raw[20:20+jsize]).hexdigest()==glb_info['json_sha256']
            assert len(gltf['skins'])==len(coverage['skins'])
            for skin in coverage['skins']:assert not skin['unknown'] and skin['matched']==skin['joint_count'] and skin['mesh_count']>0
            samples['skin_joint_maps']=coverage['skins'];samples['actor_path']=actor
            write(folder/'original_walk_samples.json',samples)
            write(folder/'source_transform_rest.json',item['source']['transform_rest'])
            record={'key':item['key'],'name':item['name'],'model':model,'root_id':item['source']['root_path_id'],'source_prefab_bundle':report['source_bundle'],'source_prefab_sha256':report['source_bundle_sha256'],'run_alias':{'alias':'run','clip':{'m_FileID':run['file_id'],'m_PathID':run['path_id']}},'source_clip_id':run['path_id'],'source_clip':run['name'],'source_clip_bundle':clip_source,'source_avatar_id':samples['source_avatar_id'],'source_avatar_bundle':avatar_source['bundle'] if avatar_source else None,'source_avatar_basis':coverage['avatar_basis'],'source_avatar_source':avatar_source,'source_sample_rate':samples['source_sample_rate'],'source_duration_seconds':samples['duration'],'source_loop_time':samples['source_loop_time'],'source_glb':str(target),'source_glb_sha256':sha(target),'source_glb_url':glb_info['url'],'actor_path':actor,'skins':coverage['skins'],'source_animations':item['source']['animations'],'source_other_animations':item['source']['legacy'],'source_animators':item['source']['animators'],'source_conversion_notes':item['conversion_notes'],'status':'exact_multirig_run_staged_not_rendered','complete_game_presentation_accepted':False}
            output.append(record);write(OUT/'prepared.json',{'records':output,'gaps':gaps,'render_started':False});print('STAGED',item['name'],len(gltf['skins']),samples['duration'],flush=True)
        except Exception as error:
            gaps.append({'model':model,'error':repr(error)});write(OUT/'prepared.json',{'records':output,'gaps':gaps,'render_started':False});print('STAGE_GAP',model,repr(error),flush=True)
    apk.close();print(json.dumps({'staged':len(output),'gaps':gaps},ensure_ascii=False))

def basis():
    prepared=read(OUT/'prepared.json');out=[]
    S=np.array([[1,0,0,0],[0,0,1,0],[0,1,0,0],[0,0,0,1]],dtype=float)
    T=np.array([[1,0,0,0],[0,0,-1,0],[0,1,0,0],[0,0,0,1]],dtype=float)
    for record in prepared['records']:
        folder=OUT/'models'/record['model'];raw=Path(record['source_glb']).read_bytes();gltf=json.loads(raw[20:20+struct.unpack_from('<I',raw,12)[0]])
        samples=read(folder/'original_walk_samples.json');rest=samples['rest'];world_rest=read(folder/'source_transform_rest.json');actor=record['actor_path']
        parents={j:i for i,n in enumerate(gltf['nodes']) for j in n.get('children',[])};globals={}
        def glb_world(i):
            if i not in globals:globals[i]=(glb_world(parents[i]) if i in parents else np.eye(4))@node_matrix(gltf['nodes'][i])
            return globals[i]
        def chain(path,mapping):
            result=np.eye(4)
            for p in ['']+['/'.join(path.split('/')[:i]) for i in range(1,len(path.split('/'))+1)]:
                if p in mapping:result=result@original(mapping[p])
            return result
        actor_world=chain(actor,world_rest);pairs=[]
        for skin in record['skins']:
            for joint in skin['joint_map']:
                path=joint['original_path'];full=actor+('/'+path if path else '')
                source=chain(full,world_rest) if full in world_rest else actor_world@chain(path,rest)
                a=(T@glb_world(joint['node']))[:3,3];b=(S@source)[:3,3]
                pairs.append({'skin':skin['index'],'node':joint['node'],'joint':joint['name'],'source_path':path,'glb_world':a.tolist(),'unity_world_in_zup':b.tolist()})
        x=np.array([p['glb_world'] for p in pairs]);y=np.array([p['unity_world_in_zup'] for p in pairs]);xm=x.mean(0);ym=y.mean(0);xc=x-xm;yc=y-ym
        u,sv,vt=np.linalg.svd(xc.T@yc);rotation=vt.T@u.T
        if np.linalg.det(rotation)<0:vt[-1]*=-1;rotation=vt.T@u.T
        scale=float(np.sum((xc@rotation.T)*yc)/np.sum(xc*xc));translation=ym-scale*rotation@xm
        errors=np.linalg.norm(scale*x@rotation.T+translation-y,axis=1);extent=float(np.linalg.norm(y.max(0)-y.min(0)));matrix=np.eye(4);matrix[:3,:3]=scale*rotation;matrix[:3,3]=translation
        result={'model':record['model'],'matrix':matrix.tolist(),'anchor_count':len(pairs),'scale':scale,'rms_error':float(np.sqrt(np.mean(errors**2))),'max_error':float(errors.max()),'extent':extent,'relative_max_error':float(errors.max()/extent),'basis_verified':bool(errors.max()/extent<.0001),'pairs':pairs,'method':'Original prefab/Avatar or original hierarchy world rest correspondences across every skin; one rigid/uniform-scale world basis, no eye-selected model rotation.'}
        out.append(result);print('BASIS',record['model'],result['relative_max_error'],result['basis_verified'],flush=True)
    write(OUT/'world_basis_fit.json',out);assert all(r['basis_verified'] for r in out),'Some source world bases do not fit; keep separate from approved inputs'

def finish_gif(record):
    from PIL import Image
    folder=OUT/'models'/record['model'];e=read(folder/'playback_evidence_source_basis.json');count=e['frames'];fps=e['source_fps'];paths=[folder/'frames_source_basis'/('%04d.png'%(i+1)) for i in range(count)]
    frames=[Image.open(p).convert('RGB') for p in paths];atlas=Image.new('RGB',(1024,math.ceil(count/8)*128),(23,33,46))
    for i,frame in enumerate(frames):atlas.paste(frame.resize((128,128)),((i%8)*128,(i//8)*128))
    palette=atlas.quantize(colors=256,dither=Image.Dither.NONE);indexed=[f.quantize(palette=palette,dither=Image.Dither.NONE) for f in frames];durations=[10*(round((i+1)*100/fps)-round(i*100/fps)) for i in range(count)]
    gif=folder/(record['model']+'_原run候选_multirig.gif');indexed[0].save(gif,save_all=True,append_images=indexed[1:],duration=durations,loop=0,disposal=2,optimize=False)
    expected=[]
    for f,ms in zip(indexed,durations):expected.extend([hashlib.sha256(f.convert('RGB').tobytes()).hexdigest()]*(ms//10))
    actual=[];actual_durations=[]
    with Image.open(gif) as im:
        n=im.n_frames
        for i in range(n):im.seek(i);ms=im.info['duration'];actual_durations.append(ms);actual.extend([hashlib.sha256(im.convert('RGB').tobytes()).hexdigest()]*(ms//10))
    assert actual==expected and abs(sum(actual_durations)/1000-e['duration'])<.006 and n>1
    contact=folder/'all_frames_source_basis.png';atlas.save(contact)
    result={**record,'status':'candidate_pending_visual_review','source_level':'原行军动作还原 GIF','gif':str(gif),'gif_sha256':sha(gif),'gif_frames':n,'rendered_frames':count,'duration_seconds':sum(actual_durations)/1000,'frame_durations_ms':actual_durations,'source_quantized_frame_durations_ms':durations,'decoded_timeline_matches_original_quantized_frames':True,'contact_sheet':str(contact),'evidence':str(folder/'playback_evidence_source_basis.json'),'first_frame':str(paths[0]),'middle_frame':str(paths[count//2]),'source_basis_fit':e['source_basis_fit'],'revision':'source_basis','original_shader_restored':False,'complete_game_presentation_accepted':False,'limits':'Original world GLB geometry/albedo, every original skin mapped to the exact original run. Native prefab/Avatar or original hierarchy world basis fit verified. Original particle/extra FX Animator/legacy idle and custom Unity shaders remain separately unresolved.'}
    write(folder/'candidate_source_basis.json',result);return result

def sheet(records):
    from PIL import Image,ImageDraw,ImageFont
    p=Path(r'C:\Windows\Fonts\msyh.ttc');assert p.is_file();font=ImageFont.truetype(str(p),19);canvas=Image.new('RGB',(1040,max(1,math.ceil(len(records)/2))*276),(238,241,235));draw=ImageDraw.Draw(canvas)
    for i,r in enumerate(records):
        x=i%2*520;y=i//2*276;draw.text((x+10,y+5),r['name']+' / '+r['key'].rsplit('-',1)[-1],font=font,fill=(20,45,46))
        for col,key in enumerate(['first_frame','middle_frame']):
            with Image.open(r[key]) as im:canvas.paste(im.convert('RGB').resize((240,240)),(x+8+col*252,y+32))
    out=ROOT/'美术资产/审查接触表/20261119/DW_多rig候选_首中帧_20261119.png';out.parent.mkdir(parents=True,exist_ok=True);canvas.save(out);return out

def render():
    records=read(OUT/'prepared.json')['records'];fits={r['model']:r for r in read(OUT/'world_basis_fit.json')};queue=[r for r in records if fits[r['model']]['basis_verified']];results=[];gaps=[]
    blender=Path(r'D:\tools\Blender\blender.exe');assert blender.is_file()
    for r in queue:
        guard();folder=OUT/'models'/r['model'];log=folder/'blender_multirig.log'
        try:
            if not (folder/'playback_evidence_source_basis.json').is_file():
                with log.open('w',encoding='utf-8') as stream:run=subprocess.run([str(blender),'--background','--factory-startup','-t','4','--python',str(Path(__file__).with_name('dw_multirig_render_20261119.py')),'--',r['model']],stdout=stream,stderr=subprocess.STDOUT,timeout=900)
                assert run.returncode==0,('Blender failed',run.returncode,str(log))
            item=finish_gif(r);results.append(item);contact=sheet(results);write(OUT/'candidate_manifest.json',{'records':results,'gaps':gaps,'contact_sheet':str(contact),'web_data_modified':False,'complete_game_presentation_accepted':False});print('CANDIDATE_DONE',len(results),r['name'],item['gif_frames'],flush=True)
        except Exception as error:
            gaps.append({'model':r['model'],'error':repr(error),'log':str(log)});write(OUT/'candidate_manifest.json',{'records':results,'gaps':gaps,'web_data_modified':False});print('RENDER_GAP',r['model'],repr(error),flush=True)

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('mode',choices=['stage','basis','render-go']);a=ap.parse_args()
    if a.mode=='stage':stage()
    elif a.mode=='basis':basis()
    else:render()
