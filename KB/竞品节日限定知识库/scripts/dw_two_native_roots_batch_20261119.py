"""One sequential source-render batch with native GIF timing and frozen new outputs."""
import hashlib,json,math,shutil,subprocess
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from dw_single_rig_batch_20261119 import ROOT,OUT,read_json,write_json
from dw_four_transform_finish_20261119 import gpu_idle,free_ram
B=OUT/'two_native_roots_20261119'
def finalize(model):
    folder=B/model;s=read_json(folder/'source.json');e=read_json(folder/'playback_evidence.json');count=e['frames'];fps=e['fps'];paths=[folder/'frames'/('%04d.png'%(i+1)) for i in range(count)];images=[Image.open(p).convert('RGB') for p in paths];atlas=Image.new('RGB',(1024,math.ceil(count/8)*128),(23,33,46))
    for i,im in enumerate(images):atlas.paste(im.resize((128,128)),(i%8*128,i//8*128))
    palette=atlas.quantize(colors=256,dither=Image.Dither.NONE);indexed=[im.quantize(palette=palette,dither=Image.Dither.NONE) for im in images];ds=[10*(round((i+1)*100/fps)-round(i*100/fps)) for i in range(count)];gif=folder/(model+'_原run原生蒙皮.gif');indexed[0].save(gif,save_all=True,append_images=indexed[1:],duration=ds,loop=0,disposal=2,optimize=False);wanted=[]
    for im,dt in zip(indexed,ds):wanted.extend([hashlib.sha256(im.convert('RGB').tobytes()).hexdigest()]*(dt//10))
    actual=[]
    with Image.open(gif) as decoded:
        gif_frames=decoded.n_frames
        for i in range(gif_frames):decoded.seek(i);actual.extend([hashlib.sha256(decoded.convert('RGB').tobytes()).hexdigest()]*(decoded.info['duration']//10))
    assert actual==wanted and abs(sum(ds)/1000-s['source_duration_seconds'])<.006;sheet=folder/'all_frames.png';atlas.save(sheet);files=[gif,folder/'source.json',folder/'playback_evidence.json',folder/'original_deformation.npz',sheet]+[Path(p['material']['texture_png']) for p in s['parts']];r={**s,'source_level':'原行军动作还原 GIF','gif':str(gif),'gif_sha256':hashlib.sha256(gif.read_bytes()).hexdigest(),'gif_frames':gif_frames,'rendered_frames':count,'duration_seconds':sum(ds)/1000,'decoded_timeline_matches_original_quantized_frames':True,'first_frame':str(paths[0]),'middle_frame':str(paths[count//2]),'contact_sheet':str(sheet),'evidence':str(folder/'playback_evidence.json'),'revision':'native_mesh_cpu_skin_r1','frozen_files_sha256':{str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in files},'complete_game_presentation_accepted':False,'status':'candidate_pending_parent_visual_review','limits':'Exact original source meshes/material textures/UV and source native run CPU deformation;Unitycustom shader/light equivalence and runtime speed/endpoint rules are not claimed. Source PS and generic track/shadow omissions listed separately; default sample excluded from skin completion.'};write_json(folder/'candidate.json',r);return r
def contact(records):
    font=ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc',20);im=Image.new('RGB',(1040,320*len(records)),(238,241,235));d=ImageDraw.Draw(im)
    for i,r in enumerate(records):
        y=i*320;d.text((10,y+3),r['name']+' · '+str(r['rendered_frames'])+'帧 / '+str(round(r['source_duration_seconds'],4))+'秒',font=font,fill=(20,45,46))
        for j,k in enumerate(['first_frame','middle_frame']):
            with Image.open(r[k]) as f:im.paste(f.convert('RGB').resize((256,256)),(20+j*280,y+36))
        d.text((600,y+50),'原网格数 '+str(len(r['parts']))+'\n原初始可见PS待补 '+str(r['source_visibility']['initial_active_emitting_renderer_enabled_ps_count'])+'\n'+('默认参考，不计新增皮肤' if r['default_reference_only'] else '原run候选，待主窗口审查'),font=font,fill=(20,45,46))
    p=ROOT/'美术资产/审查接触表/20261119/DW_默认参考与炼狱巨人_原run_首中帧.png';im.save(p);return p
def main():
    records=[]
    for model in ['WorldTroop','WorldTroop_PurpleBoss']:
        folder=B/model;assert shutil.disk_usage('D:/').free>=5*2**30 and free_ram()>=3*2**30 and gpu_idle(),'D/RAM/GPU precondition unmet'
        if not (folder/'playback_evidence.json').exists():
            with (folder/'render.log').open('w',encoding='utf-8') as log:r=subprocess.run([r'D:\tools\Blender\blender.exe','--background','--factory-startup','-t','4','--python-exit-code','17','--python',str(Path(__file__).with_name('dw_two_native_roots_render_20261119.py')),'--',model],stdout=log,stderr=subprocess.STDOUT,timeout=900)
            assert r.returncode==0,('Render failed',model,r.returncode)
        candidate=finalize(model);records.append(candidate);p=contact(records);write_json(B/'candidate_manifest.json',{'records':records,'contact_sheet':str(p),'physical_roots':len(records),'new_skin_candidate_count':sum(r['counts_as_skin_completion'] for r in records),'default_reference_count':sum(r['default_reference_only'] for r in records),'blender_idle_after_root':gpu_idle(),'web_data_modified':False});print('CANDIDATE_DONE',model,candidate['rendered_frames'],candidate['duration_seconds'],'PS',candidate['source_visibility']['initial_active_emitting_renderer_enabled_ps_count'],flush=True)
    print('BATCH_DONE','BLENDER_IDLE',gpu_idle(),'D_GiB',round(shutil.disk_usage('D:/').free/2**30,3),flush=True)
if __name__=='__main__':main()
