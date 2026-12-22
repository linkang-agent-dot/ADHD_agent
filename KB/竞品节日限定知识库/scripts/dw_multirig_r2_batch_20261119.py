"""Single sequential source-r2 build/render/GIF batch. No frozen-file edits."""
import argparse,hashlib,math,subprocess
from datetime import datetime
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from dw_multirig_batch_20261119 import ROOT,CACHE,DIR,OUT,REPORT,read,write,sha,load
from dw_multirig_source_revision_20261119 import build,guard,REV,frozen_models
MODELS=['WorldTroopSkin_TuZi','WorldTroopSkin_NanGua','WorldTroopSkin_Dog','WorldTroopSkin_ChristmasAct','WorldTroopSkin_ChristmasMoto']

def visibility(model):
    report=read(REPORT);env=load(Path(report['source_bundle']).read_bytes());objects={o.path_id:o for o in env.objects};trees={}
    def tree(pid):
        pid=int(pid)
        if pid not in trees:trees[pid]=objects[pid].read_typetree()
        return trees[pid]
    record=next(r for r in read(OUT/'prepared.json')['records'] if r['model']==model);queue=[(int(record['root_id']),'',True)];nodes=[];seen=set()
    while queue:
        pid,parent,active=queue.pop(0)
        if pid in seen:continue
        seen.add(pid);go=tree(pid);path=(parent+'/'+go['m_Name']).lstrip('/');active=active and bool(go['m_IsActive']);node={'path':path,'active_hierarchy':active,'particles':[],'renderers':[]}
        for ref in go['m_Component']:
            p=ref.get('component',ref)
            if p['m_FileID'] or not p['m_PathID']:continue
            obj=objects[int(p['m_PathID'])];kind=obj.type.name
            if kind not in ['Transform','RectTransform','ParticleSystem','ParticleSystemRenderer','SkinnedMeshRenderer','MeshRenderer']:continue
            data=tree(obj.path_id)
            if kind in ['Transform','RectTransform']:
                if all(abs(data['m_LocalScale'][k])<1e-8 for k in 'xyz'):active=node['active_hierarchy']=False
                for child in data['m_Children']:
                    if not child['m_FileID']:queue.append((tree(child['m_PathID'])['m_GameObject']['m_PathID'],path,active))
            elif kind=='ParticleSystem':node['particles'].append({'id':str(obj.path_id),'playOnAwake':data.get('playOnAwake'),'emission_enabled':data.get('EmissionModule',{}).get('enabled')})
            else:node['renderers'].append({'id':str(obj.path_id),'kind':kind,'enabled':data.get('m_Enabled')})
        if node['particles'] or node['renderers']:nodes.append(node)
    valid=[n for n in nodes if n['active_hierarchy'] and any(p['playOnAwake'] and p['emission_enabled'] for p in n['particles']) and any(r['kind']=='ParticleSystemRenderer' and r['enabled'] for r in n['renderers'])]
    raw=next(r for r in read(CACHE/'march_original_models.json') if r['model']==model)['report'];omissions=raw.get('omitted_renderers',[]);restored=['A_vehicle_nanguayouxing_01_lvdai'] if model=='WorldTroopSkin_NanGua' else []
    def scope(path):
        if '/Model2D/' in path:return 'source Model2D plane: map icon/trail/shadow branch; not the 3D body rig'
        if '/light/' in path:return 'source light/ground-marker branch; separate from body rig'
        if '/Model/' in path:return 'source 3D Model branch; may be body-attached FX and must review by renderer'
        return 'source root/other branch; visual role not inferred'
    pending=[]
    for o in omissions:
        if o['name'] in restored:continue
        rid=str(o['renderer']).rsplit(':',1)[-1];targets=[n for n in nodes if any(r['id']==rid for r in n['renderers'])];pending.append({**o,'source_targets':[{**n,'object_scope':scope(n['path'])} for n in targets]})
    extra=[{**a,'object_scope':scope(a['path'])} for a in record['source_animators'] if a['path']!=record['actor_path']];legacy=[{**a,'object_scope':scope(a['path'])} for a in record['source_other_animations']]
    return {'initial_emitting_and_renderer_enabled_PS_count':len(valid),'initial_emitting_and_renderer_enabled_nodes':valid,'extra_animators_unrestored':extra,'legacy_animations_unrestored':legacy,'original_export_omissions':omissions,'restored_omitted_meshes':restored,'remaining_omissions':pending,'scope':'Original initial active hierarchy + playOnAwake + emission + ParticleRenderer enabled only; not runtime toggles or total PS count; remaining renderers, extra Animator and legacy Animation explicitly separated by source object path.'}

def finish(model):
    assert model not in frozen_models(),'Frozen model: use a new revision'
    folder=REV/model;m=read(folder/'source_r2_manifest.json');e=read(folder/'playback_evidence_source_r2.json');count=e['demonstration_frames'];fps=e['source_fps'];paths=[folder/'frames'/('%04d.png'%(i+1)) for i in range(count)];frames=[]
    for path in paths:
        with Image.open(path) as im:frames.append(im.convert('RGB'))
    atlas=Image.new('RGB',(1024,math.ceil(count/8)*136),(23,33,46));draw=ImageDraw.Draw(atlas)
    for i,im in enumerate(frames):x=i%8*128;y=i//8*136;atlas.paste(im.resize((128,128)),(x,y));draw.text((x+2,y+123),str(i+1),fill='white')
    palette=atlas.quantize(colors=256,dither=Image.Dither.NONE);indexed=[im.quantize(palette=palette,dither=Image.Dither.NONE) for im in frames];durations=[10*(round((i+1)*100/fps)-round(i*100/fps)) for i in range(count)];gif=folder/(model+'_原资源原run_source_r2.gif');indexed[0].save(gif,save_all=True,append_images=indexed[1:],duration=durations,loop=0,disposal=2,optimize=False)
    expected=[]
    for frame,ms in zip(indexed,durations):expected.extend([hashlib.sha256(frame.convert('RGB').tobytes()).hexdigest()]*(ms//10))
    actual=[];actual_durations=[]
    with Image.open(gif) as im:
        n=im.n_frames
        for i in range(n):im.seek(i);ms=im.info['duration'];actual_durations.append(ms);actual.extend([hashlib.sha256(im.convert('RGB').tobytes()).hexdigest()]*(ms//10))
    assert actual==expected,'Decoded full 10ms timeline differs from original quantized frames'
    assert sum(actual_durations)==sum(durations) and abs(sum(actual_durations)-count/fps*1000)<=5.0001 and n>1,'GIF time must match exact centisecond quantization, not impossible millisecond duration'
    contact=folder/'all_frames_source_r2.png';atlas.save(contact);v=visibility(model);r={**m,'status':'source_r2_candidate_pending_parent_visual_review','source_level':'原资源原行军动作动态还原 GIF','gif':str(gif),'gif_sha256':sha(gif),'gif_frames':n,'rendered_frames':count,'original_duration_seconds':m['original_duration_seconds'],'demonstration_duration_seconds':sum(actual_durations)/1000,'source_render_duration_seconds':count/fps,'gif_duration_quantization_error_ms':sum(actual_durations)-count/fps*1000,'source_quantized_frame_durations_ms':durations,'gif_frame_durations_ms':actual_durations,'decoded_10ms_timeline_matches_rendered_original_frames':True,'evidence':str(folder/'playback_evidence_source_r2.json'),'all_frames_contact_sheet':str(contact),'first_frame':str(paths[0]),'middle_frame':str(paths[count//2]),'source_visibility':v,'limits':'Original raw Mesh, exact bone indices/weights/bindposes, original prefab Animator ancestors and absolute original run on every source skin; original GLB materials/textures reused. NanGua source tread+verified original UV shader terms restored. Source particles/other FX Animator/legacy/default idle and native Unity shader equivalence remain unresolved.','complete_game_presentation_accepted':False};write(folder/'candidate_source_r2.json',r);return r

def contact_sheet(records,tag=''):
    font=ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc',18);canvas=Image.new('RGB',(1040,math.ceil(len(records)/2)*302),(238,241,235));draw=ImageDraw.Draw(canvas)
    for i,r in enumerate(records):
        x=i%2*520;y=i//2*302;draw.text((x+10,y+3),r['name']+' / '+r['key'].rsplit('-',1)[-1],fill=(20,45,46),font=font);draw.text((x+10,y+25),f"原动作 {r['original_duration_seconds']:.2f}s / 展示 {r['demonstration_duration_seconds']:.2f}s",fill=(20,45,46),font=font)
        for j,key in enumerate(['first_frame','middle_frame']):
            with Image.open(r[key]) as im:canvas.paste(im.convert('RGB').resize((240,240)),(x+8+j*252,y+54))
    suffix=tag or '5款';path=ROOT/('美术资产/审查接触表/20261119/DW_多rig_source_r2_'+suffix+'_首中帧_20261119.png');path.parent.mkdir(parents=True,exist_ok=True);canvas.save(path);return path

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--models',nargs='*',default=MODELS);parser.add_argument('--finish-only',action='store_true');parser.add_argument('--reuse-staged',action='store_true');parser.add_argument('--batch-tag',default='');args=parser.parse_args();results=[];gaps=[];batch_path=REV/('candidate_batch_source_r2_'+(args.batch_tag+'_staging_' if args.batch_tag else '')+'20261119.json')
    for model in args.models:
        folder=REV/model;folder.mkdir(exist_ok=True,parents=True);log=folder/'blender_source_r2.log'
        try:
            if not args.finish_only:
                guard();running=subprocess.check_output(['powershell','-NoProfile','-Command','@(Get-Process blender -ErrorAction SilentlyContinue).Count'],text=True).strip();assert running=='0',('another Blender',running)
                if args.reuse_staged:
                    staged=next(r for r in read(REV/'next_five_source_mesh_queue_20261119.json')['records'] if r['model']==model)
                    for path,digest in staged['staged_files_sha256'].items():assert sha(path)==digest,path
                else:build(model)
                with log.open('w',encoding='utf-8') as out:run=subprocess.run([r'D:\tools\Blender\blender.exe','--background','--factory-startup','--python-exit-code','1','-t','4','--python',str(Path(__file__).with_name('dw_multirig_render_source_r2_20261119.py')),'--',model],stdout=out,stderr=subprocess.STDOUT,timeout=1500)
                assert run.returncode==0,('Blender render failed',run.returncode,str(log))
            r=finish(model);results.append(r);p=contact_sheet(results,args.batch_tag);write(batch_path,{'created_at':datetime.now().astimezone().isoformat(),'records':results,'gaps':gaps,'contact_sheet':str(p),'web_modified':False,'complete_game_presentation_accepted':False});print('SOURCE_R2_CANDIDATE_DONE',model,r['gif_frames'],r['demonstration_duration_seconds'],flush=True)
        except Exception as error:
            gaps.append({'model':model,'error':repr(error),'log':str(log)});write(batch_path,{'records':results,'gaps':gaps,'web_modified':False});print('SOURCE_R2_GAP',model,repr(error),flush=True);raise

if __name__=='__main__':main()
