"""DW single-rig original run candidates. Does not write gallery data or claim game-complete rendering."""
import argparse,hashlib,json,math,shutil,struct,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
CACHE=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117')
OUT=CACHE/'dark_war_survival/march_motion/batch_20261119_single_rig'
sys.path.insert(0,r'D:\gamelab_cache\tools\python-libs')
import UnityPy
from collect_eight_game_assets import get
from dw_native_target_graph import states,canon
from sample_original_march_clips import sample_clip

def read_json(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def write_json(p,data):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(canon(data),ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8')
def load_bundle(p):
    raw=Path(p).read_bytes();raw=raw[8:] if raw.startswith(b'UnityRawUnityFS\0') else raw
    env=UnityPy.load(raw);objects={o.path_id:o for o in env.objects};return env,objects
def state_array(raw):
    count=struct.unpack_from('<i',raw,60)[0];assert 0<count<=32
    pos=64;result=[]
    for _ in range(count):
        fid,pid=struct.unpack_from('<iq',raw,pos);pos+=12
        length=struct.unpack_from('<i',raw,pos)[0];pos+=4;assert 0<length<=64
        alias=raw[pos:pos+length].decode('utf-8');pos=(pos+length+3)&~3
        flag=struct.unpack_from('<i',raw,pos)[0];pos+=4
        result.append({'alias':alias,'clip':{'m_FileID':fid,'m_PathID':pid},'raw_trailing_int':flag})
    assert pos==len(raw) and sum(s['alias']=='run' for s in result)==1
    return result
def inventory():
    assert shutil.disk_usage('D:/').free>5*2**30
    models=read_json(CACHE/'march_original_models.json')
    unique={r['model']:r for r in models}
    selected=[r for r in unique.values() if r.get('report',{}).get('rigs')==1]
    source=read_json(CACHE/'march_prefab_original_components.json');bundle=Path(source['local_bundle'])
    env,objects=load_bundle(bundle);externals=[str(x.path) for x in next(iter(objects.values())).assets_file.externals]
    rows=[]
    for model in selected:
        root=int(model['report']['source'].rsplit(':',1)[-1]);queue=[root];seen=set();monos=[];motions=[]
        while queue:
            ident=queue.pop(0)
            if ident in seen or ident not in objects:continue
            seen.add(ident);obj=objects[ident];tree=obj.read_typetree()
            if obj.type.name!='GameObject':continue
            for c in tree.get('m_Component',[]):
                ptr=c.get('component',c);pid=ptr.get('m_PathID')
                if ptr.get('m_FileID')!=0 or pid not in objects:continue
                comp=objects[pid]
                if comp.type.name not in ['Transform','RectTransform','MonoBehaviour','Animator','Animation','ParticleSystem','TrailRenderer','LineRenderer']:continue
                try:t=comp.read_typetree()
                except ValueError as error:
                    item={'game_object':tree['m_Name'],'id':str(pid),'read_error':str(error),'type':comp.type.name}
                    if comp.type.name=='MonoBehaviour':
                        base=comp.read(check_read=False);raw=comp.get_raw_data();item.update(script_id=str(base.m_Script.m_PathID),raw_bytes=len(raw),raw_sha256=hashlib.sha256(raw).hexdigest())
                        if base.m_Script.m_PathID==2741318375804649237:
                            try:
                                item['verified_state_array']=state_array(raw)
                                if pid in [5756160659860828041,1198865197984137536]:assert item['verified_state_array']==states(raw)
                            except (AssertionError,struct.error,UnicodeError) as parse_error:item['state_array_error']=repr(parse_error)
                    monos.append(item);continue
                if comp.type.name in ['Transform','RectTransform']:
                    for child in t.get('m_Children',[]):
                        if child['m_FileID']==0 and child['m_PathID'] in objects:queue.append(objects[child['m_PathID']].read_typetree()['m_GameObject']['m_PathID'])
                if comp.type.name=='MonoBehaviour':monos.append({'game_object':tree['m_Name'],'id':str(pid),'data':t})
                if comp.type.name in ['Animator','Animation','ParticleSystem','TrailRenderer','LineRenderer']:motions.append({'game_object':tree['m_Name'],'type':comp.type.name,'id':str(pid),'data':t})
        row={'key':model['key'],'name':model['name'],'model':model['model'],'root_id':str(root),'report':model['report'],'asset':model['asset'],'monos':monos,'motion_components':motions}
        rows.append(row)
    data={'selected':len(rows),'source_bundle':str(bundle),'source_bundle_sha256':hashlib.sha256(bundle.read_bytes()).hexdigest(),'externals':externals,'rows':rows}
    write_json(OUT/'inventory.json',data)
    print(json.dumps({'selected':len(rows),'models':[r['model'] for r in rows],'first_monos':[{'model':r['model'],'monos':r['monos']} for r in rows[:2]]},ensure_ascii=False)[:6000])
def prepare():
    d=read_json(OUT/'inventory.json');index=CACHE/'dark_war_survival/march_motion/original_index'
    cabmap=read_json(index/'cab_to_bundle.json');meta=read_json(index/'bundles_meta.json')
    old_files={f['bundle']:f['path'] for f in read_json(ROOT/'美术资产/DarkWar_原资源播放链/原资源播放清单.json')['files']}
    listing=read_json(CACHE/'dark_war_survival/march_motion/raw_prefab_directory.json');urls={r['name']:r['url'] for r in listing['items'] if not r['dir']}
    cache={};prepared=[];gaps=[]
    def cab_load(cab):
        if cab not in cache:
            bundle=cabmap[cab];assert isinstance(bundle,str)
            path=Path(old_files.get(bundle,str(CACHE/'dark_war_survival/march_motion/raw_source'/Path(bundle).name)))
            if not path.is_file():
                assert meta[bundle]['size']<=4*2**20,(bundle,meta[bundle]['size'])
                path=get('dark_war_survival','download','march_motion/batch_20261119_single_rig/source/'+Path(bundle).name,parse=False,url=urls[Path(bundle).name],max_bytes=4*2**20)
            env,objects=load_bundle(path);af=next(iter(objects.values())).assets_file
            cache[cab]={'env':env,'objects':objects,'externals':[str(e.path).rsplit('/',1)[-1].lower() for e in af.externals],'bundle':bundle,'path':str(path),'sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
        return cache[cab]
    rootcab=next(v for v in cabmap if cabmap[v]==read_json(CACHE/'march_prefab_original_components.json')['bundle'])
    def resolve(ptr):
        cab=rootcab if ptr['m_FileID']==0 else d['externals'][ptr['m_FileID']-1].rsplit('/',1)[-1].lower()
        source=cab_load(cab);return source,source['objects'][int(ptr['m_PathID'])]
    for row in d['rows']:
        try:
            assert shutil.disk_usage('D:/').free>5*2**30
            statesets=[r['verified_state_array'] for r in row['monos'] if r.get('verified_state_array')]
            assert len(statesets)==1,('single verified SimpleAnimation state array required',len(statesets))
            run=next(s for s in statesets[0] if s['alias']=='run');assert int(run['clip']['m_PathID'])!=0
            clip_source,clip_obj=resolve(run['clip']);assert clip_obj.type.name=='AnimationClip';clip=clip_obj.read_typetree();assert clip['m_SampleRate']==30
            animators=[m for m in row['motion_components'] if m['type']=='Animator' and int(m['data'].get('m_Avatar',{}).get('m_PathID',0))]
            assert len(animators)==1,('single original avatar required',len(animators))
            avatar_source,avatar_obj=resolve(animators[0]['data']['m_Avatar']);assert avatar_obj.type.name=='Avatar'
            samples=sample_clip(clip,avatar_obj.read_typetree());samples.update(source_bundle=clip_source['bundle'],source_clip_id=str(clip_obj.path_id))
            folder=OUT/'models'/row['model'];folder.mkdir(parents=True,exist_ok=True)
            original=CACHE/'dark_war_survival/march_motion/blender'/row['model']/(row['model']+'.glb')
            glb=folder/(row['model']+'.glb')
            if not glb.is_file():
                if original.is_file():shutil.copyfile(original,glb)
                else:
                    p=get('dark_war_survival','download','march_motion/batch_20261119_single_rig/models/'+row['model']+'/'+row['model']+'.glb',parse=False,url=row['asset']['preview'],max_bytes=4*2**20)
                    assert p==glb
            raw=glb.read_bytes();size=struct.unpack_from('<I',raw,12)[0];gltf=json.loads(raw[20:20+size]);assert len(gltf.get('skins',[]))==1
            write_json(folder/'original_walk_samples.json',samples)
            record={'key':row['key'],'name':row['name'],'model':row['model'],'root_id':row['root_id'],'source_prefab_bundle':d['source_bundle'],'source_prefab_sha256':d['source_bundle_sha256'],'run_alias':run,'source_clip_id':str(clip_obj.path_id),'source_clip':samples['name'],'source_clip_bundle':{k:clip_source[k] for k in ['bundle','path','sha256']},'source_avatar_bundle':avatar_source['bundle'],'source_avatar_id':str(avatar_obj.path_id),'source_sample_rate':samples['source_sample_rate'],'source_duration_seconds':samples['duration'],'source_loop_time':samples['source_loop_time'],'source_glb':str(glb),'source_glb_sha256':hashlib.sha256(raw).hexdigest(),'source_report_omitted_renderers':row['report'].get('omitted_renderers',[]),'source_particle_count':sum(m['type']=='ParticleSystem' for m in row['motion_components']),'source_other_animations':[m for m in row['motion_components'] if m['type']=='Animation'],'status':'exact_run_prepared_pending_render_review','complete_game_presentation_accepted':False}
            prepared.append(record);write_json(OUT/'prepared.json',{'records':prepared,'gaps':gaps})
            print('PREPARED',row['name'],row['model'],samples['name'],samples['duration'],flush=True)
        except Exception as error:
            gaps.append({'key':row['key'],'model':row['model'],'reason':str(error)});write_json(OUT/'prepared.json',{'records':prepared,'gaps':gaps});print('GAP',row['model'],repr(error),flush=True)
    print(json.dumps({'prepared':len(prepared),'gaps':gaps},ensure_ascii=False))
def finish_gif(record):
    from PIL import Image,ImageDraw,ImageFont
    folder=OUT/'models'/record['model'];evidence=read_json(folder/'playback_evidence_source_basis.json');count=evidence['frames'];fps=evidence['source_fps']
    paths=[folder/'frames_source_basis'/('%04d.png'%(i+1)) for i in range(count)]
    frames=[Image.open(p).convert('RGB') for p in paths]
    atlas=Image.new('RGB',(8*128,math.ceil(count/8)*128),(23,33,46))
    for i,frame in enumerate(frames):atlas.paste(frame.resize((128,128)),((i%8)*128,(i//8)*128))
    palette=atlas.quantize(colors=256,dither=Image.Dither.NONE);indexed=[im.quantize(palette=palette,dither=Image.Dither.NONE) for im in frames]
    durations=[10*(round((i+1)*100/fps)-round(i*100/fps)) for i in range(count)]
    gif=folder/(record['model']+'_原run候选_source_basis.gif')
    indexed[0].save(gif,save_all=True,append_images=indexed[1:],duration=durations,loop=0,disposal=2,optimize=False)
    expected=[hashlib.sha256(im.convert('RGB').tobytes()).hexdigest() for im in indexed];timeline=[]
    for sha,duration in zip(expected,durations):timeline.extend([sha]*(duration//10))
    actual=[]
    with Image.open(gif) as im:
        gif_frames=im.n_frames
        for i in range(im.n_frames):
            im.seek(i);sha=hashlib.sha256(im.convert('RGB').tobytes()).hexdigest();actual.extend([sha]*(im.info['duration']//10))
    assert actual==timeline and abs(sum(durations)/1000-evidence['duration'])<.006
    contact=folder/'all_frames_source_basis.png';atlas.save(contact)
    result={**record,'status':'candidate_pending_visual_review','source_level':'原行军动作还原 GIF','gif':str(gif),'gif_sha256':hashlib.sha256(gif.read_bytes()).hexdigest(),'gif_frames':gif_frames,'rendered_frames':count,'duration_seconds':sum(durations)/1000,'frame_durations_ms':durations,'decoded_timeline_matches_original_quantized_frames':True,'contact_sheet':str(contact),'evidence':str(folder/'playback_evidence.json'),'first_frame':str(paths[0]),'middle_frame':str(paths[count//2]),'original_shader_restored':False,'complete_game_presentation_accepted':False,'limits':'Original world-export geometry/albedo and exact SimpleAnimation.run skeletal clip. Shared exporter omissions, PS/track/police-light/UV-shader behavior not silently replaced; see per-model omitted renderer and source component evidence. Fixed player-like oblique camera, original game camera not asserted.'}
    result.update(evidence=str(folder/'playback_evidence_source_basis.json'),source_basis_fit=evidence['source_basis_fit'],revision='source_basis',initial_candidate_not_for_gallery=True)
    write_json(folder/'candidate_source_basis.json',result);return result
def batch_sheet(records):
    from PIL import Image,ImageDraw,ImageFont
    font_path=Path(r'C:\Windows\Fonts\msyh.ttc');assert font_path.is_file();font=ImageFont.truetype(str(font_path),19)
    sheet=Image.new('RGB',(1040,math.ceil(len(records)/2)*276),(238,241,235));draw=ImageDraw.Draw(sheet)
    for i,r in enumerate(records):
        x=(i%2)*520;y=(i//2)*276;draw.text((x+10,y+5),r['name']+' / '+r['key'].rsplit('-',1)[-1],font=font,fill=(20,45,46))
        for col,field in enumerate(['first_frame','middle_frame']):
            with Image.open(r[field]) as im:sheet.paste(im.convert('RGB').resize((240,240)),(x+8+col*252,y+32))
    p=ROOT/'美术资产/审查接触表/20261119/DW_单rig候选_source_basis_首中帧.png';p.parent.mkdir(parents=True,exist_ok=True);sheet.save(p);return p
def render_batch(limit):
    prepared=read_json(OUT/'prepared.json');results=[];gaps=[];blender=Path(r'D:\tools\Blender\blender.exe');assert blender.is_file()
    for record in prepared['records'][:limit]:
        if shutil.disk_usage('D:/').free<5*2**30:
            gaps.append({'model':record['model'],'reason':'D below5GiB, stop batch'});break
        folder=OUT/'models'/record['model'];log=folder/'blender_render_source_basis.log'
        try:
            if not (folder/'playback_evidence_source_basis.json').is_file():
                with log.open('w',encoding='utf-8') as output:
                    run=subprocess.run([str(blender),'--background','--factory-startup','-t','4','--python',str(Path(__file__).with_name('dw_single_rig_render_20261119.py')),'--',record['model']],stdout=output,stderr=subprocess.STDOUT,timeout=600)
                assert run.returncode==0,('Blender exit',run.returncode,str(log))
            result=finish_gif(record);results.append(result);sheet=batch_sheet(results)
            write_json(OUT/'candidate_manifest_source_basis.json',{'records':results,'gaps':gaps,'contact_sheet':str(sheet),'complete_game_presentation_accepted':False,'web_data_modified':False})
            print('CANDIDATE_DONE',len(results),record['name'],result['gif_frames'],result['duration_seconds'],flush=True)
        except Exception as error:
            gaps.append({'model':record['model'],'reason':str(error),'log':str(log)});write_json(OUT/'candidate_manifest_source_basis.json',{'records':results,'gaps':gaps,'complete_game_presentation_accepted':False,'web_data_modified':False});print('RENDER_GAP',record['model'],repr(error),flush=True)
    print(json.dumps({'candidates':len(results),'gaps':gaps,'manifest':str(OUT/'candidate_manifest_source_basis.json')},ensure_ascii=False))
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('mode',choices=['inventory','prepare','render']);ap.add_argument('--limit',type=int,default=20);args=ap.parse_args()
    if args.mode=='inventory':inventory()
    elif args.mode=='prepare':prepare()
    else:render_batch(args.limit)
