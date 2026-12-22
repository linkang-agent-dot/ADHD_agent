"""Sequential single-GPU render/finalize, native source fps and isolated manifests."""
import ctypes,hashlib,json,math,shutil,struct,subprocess
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import dw_single_rig_batch_20261119 as batch
OUT=batch.OUT/'four_transform';ROOT=batch.ROOT;batch.OUT=OUT
def gpu_idle():
    s=subprocess.check_output(['tasklist','/FI','IMAGENAME eq blender.exe','/FO','CSV','/NH'],text=True)
    return 'blender.exe' not in s.lower()
def free_ram():
    class Memory(ctypes.Structure):_fields_=[('length',ctypes.c_ulong),('load',ctypes.c_ulong)]+[(x,ctypes.c_ulonglong) for x in ['total','available','pageTotal','pageAvailable','virtualTotal','virtualAvailable','extended']]
    m=Memory();m.length=ctypes.sizeof(m);assert ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m));return m.available
def summary(record,audit):
    source=next(r for r in audit['rows'] if r['model']==record['model']);emitting=[]
    for n in source['initial_active_particle_nodes']:
        if any(p.get('emission_enabled') and p.get('playOnAwake') for p in n['particles']):emitting.append({'path':n['path'],'particle_renderer_enabled':any(r['type']=='ParticleSystemRenderer' and r.get('enabled') for r in n['renderers']),'source_particles':n['particles']})
    return {'source_particle_total':source['source_particle_total'],'initial_active_emitting_particle_nodes':emitting,'initial_emitting_and_renderer_enabled_count':sum(r['particle_renderer_enabled'] for r in emitting),'omitted_renderers':source['omissions'],'animated_translation_ranges':source['animated_translation_ranges'],'scope':'Native initial hierarchy/playOnAwake/emission/renderer only; runtime toggles unproven. Generic indicators/shadows and movement host tracks separate from body-dependent omissions.'}
def sheet(records):
    font=ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc',19);im=Image.new('RGB',(1040,math.ceil(len(records)/2)*296),(238,241,235));d=ImageDraw.Draw(im)
    for i,r in enumerate(records):
        x=i%2*520;y=i//2*296;d.text((x+8,y+3),r['name']+' · '+str(r['source_sample_rate'])+'fps / '+str(round(r['source_duration_seconds'],3))+'秒',font=font,fill=(20,45,46))
        for j,k in enumerate(['first_frame','middle_frame']):
            with Image.open(r[k]) as f:im.paste(f.convert('RGB').resize((240,240)),(x+8+j*252,y+29))
        d.text((x+8,y+270),'原初始可见PS待补 '+str(r['source_visibility_summary']['initial_emitting_and_renderer_enabled_count']),font=font,fill=(20,45,46))
    p=ROOT/'美术资产/审查接触表/20261119/DW_四款Transform原run_首中帧.png';im.save(p);return p
def main():
    prepared=batch.read_json(OUT/'prepared.json')['records'];audit=batch.read_json(OUT/'visible_parts_audit.json');previous=batch.read_json(OUT/'candidate_manifest.json') if (OUT/'candidate_manifest.json').is_file() else {};results=previous.get('records',[]);gaps=[]
    for r in prepared:
        if any(x['model']==r['model'] for x in results):continue
        assert shutil.disk_usage('D:/').free>5*2**30,'D below5GiB:stop';folder=OUT/'models'/r['model'];evidence=folder/'playback_evidence_source_basis.json'
        derived=folder/(r['model']+'_native_skin.glb');raw=(derived if derived.is_file() else Path(r['source_glb'])).read_bytes();g=json.loads(raw[20:20+struct.unpack_from('<I',raw,12)[0]])
        if not any('skin' in n for n in g['nodes'] if 'mesh' in n):
            gaps.append({'model':r['model'],'reason':'Original exported GLB contains skin/joint metadata but no mesh node skin assignment or native JOINTS/WEIGHTS; original Mesh bone indices must be investigated before motion rendering.'});print('SOURCE_BINDING_GAP',r['model'],flush=True);continue
        if not evidence.exists():
            assert gpu_idle(),'Other Blender active:stop without GPU contention';assert free_ram()>=3*2**30,'Free RAM below3GiB'
            with (folder/'render.log').open('w',encoding='utf-8') as log:
                run=subprocess.run([r'D:\tools\Blender\blender.exe','--background','--factory-startup','-t','4','--python-exit-code','17','--python',str(Path(__file__).with_name('dw_four_transform_render_20261119.py')),'--',r['model']],stdout=log,stderr=subprocess.STDOUT,timeout=600)
            assert run.returncode==0,('renderfailed',r['model'],run.returncode)
        candidate=batch.finish_gif(r);candidate.update(revision='four_transform_native_rest',initial_candidate_not_for_gallery=False,source_visibility_summary=summary(r,audit),source_visibility_audit=str(OUT/'visible_parts_audit.json'),source_avatar_created=False)
        if derived.is_file():candidate['native_skin_restoration']=batch.read_json(folder/'native_skin_restoration.json')
        candidate['limits']='Exact native world GLB/albedo plus original SimpleAnimation.run at source fps using actual prefab Transform rest. No Avatar fabricated. Original Unity Shader/PS effects not claimed; each actual initial-active emission and omitted renderer item is in source_visibility_summary. Fixed player-like oblique view and full-cycle bounds.'
        files=[Path(candidate[k]) for k in ['gif','evidence','contact_sheet','source_glb']]+[folder/'original_walk_samples.json']+([derived,folder/'native_skin_restoration.json'] if derived.is_file() else []);candidate['frozen_files_sha256']={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
        batch.write_json(folder/'candidate_four_transform.json',candidate);results.append(candidate);p=sheet(results);batch.write_json(OUT/'candidate_manifest.json',{'records':results,'gaps':gaps,'contact_sheet':str(p),'web_data_modified':False,'complete_game_presentation_accepted':False,'blender_currently_idle':gpu_idle()});print('CANDIDATE_DONE',r['name'],candidate['rendered_frames'],candidate['duration_seconds'],'activePS',candidate['source_visibility_summary']['initial_emitting_and_renderer_enabled_count'],flush=True)
    print('BATCH_DONE',len(results),'BLENDER_IDLE',gpu_idle(),'D_GiB',round(shutil.disk_usage('D:/').free/2**30,3),flush=True)
if __name__=='__main__':main()
