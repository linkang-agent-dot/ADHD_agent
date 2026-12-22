"""Authorized sequential LastZ15 run render; freeze5+5+5, no webpage writes."""
import ctypes,hashlib,json,math,shutil,subprocess,time
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from lastz_native_cpu_prepare_20261119 import OUT,ROOT,read,write
def idle():return 'blender.exe' not in subprocess.check_output(['tasklist','/FI','IMAGENAME eq blender.exe','/FO','CSV','/NH'],text=True).lower()
def ram():
    class M(ctypes.Structure):_fields_=[('length',ctypes.c_ulong),('load',ctypes.c_ulong)]+[(s,ctypes.c_ulonglong) for s in ['total','available','pageTotal','pageAvailable','virtualTotal','virtualAvailable','extended']]
    m=M();m.length=ctypes.sizeof(m);assert ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m));return m.available
def finish(row):
    folder=OUT/row['model'];target=folder/'native_r1';s=read(folder/'source.json');e=read(target/'playback_evidence.json');n=e['frames'];fps=e['fps'];paths=[target/'frames'/('%04d.png'%(i+1)) for i in range(n)];frames=[Image.open(p).convert('RGB') for p in paths];atlas=Image.new('RGB',(1024,math.ceil(n/8)*128),(23,33,46))
    for i,im in enumerate(frames):atlas.paste(im.resize((128,128)),(i%8*128,i//8*128))
    pal=atlas.quantize(colors=256,dither=Image.Dither.NONE);ims=[f.quantize(palette=pal,dither=Image.Dither.NONE) for f in frames];ds=[10*(round((i+1)*100/fps)-round(i*100/fps)) for i in range(n)];gif=target/(row['model']+'_原run原资源还原.gif');ims[0].save(gif,save_all=True,append_images=ims[1:],duration=ds,loop=0,disposal=2,optimize=False);expected=[]
    for im,dt in zip(ims,ds):expected.extend([hashlib.sha256(im.convert('RGB').tobytes()).hexdigest()]*(dt//10))
    actual=[]
    with Image.open(gif) as decoded:
        gif_frames=decoded.n_frames
        for i in range(gif_frames):decoded.seek(i);actual.extend([hashlib.sha256(decoded.convert('RGB').tobytes()).hexdigest()]*(decoded.info['duration']//10))
    assert actual==expected and abs(sum(ds)/1000-s['source_duration_seconds'])<.006;contact=target/'all_frames.png';atlas.save(contact);files=[gif,contact,target/'playback_evidence.json',folder/'source.json',Path(s['arrays']),Path(s['original_run_samples'])];r={**s,'source_level':'原行军动作还原 GIF','revision':'lastz_native_r1','status':'body_original_run_candidate_pending_parent_visual_review','gif':str(gif),'gif_sha256':hashlib.sha256(gif.read_bytes()).hexdigest(),'gif_frames':gif_frames,'rendered_frames':n,'duration_seconds':sum(ds)/1000,'decoded_timeline_matches_original_quantized_frames':True,'contact_sheet':str(contact),'evidence':str(target/'playback_evidence.json'),'first_frame':str(paths[0]),'middle_frame':str(paths[n//2]),'rest_diagnostic_pending_visual':row['rest_diagnostic_pending_visual'],'complete_game_presentation_accepted':False,'source_initial_active_PS_pending':e['source_initial_active_PS_pending'],'source_initial_enabled_trail_pending':e['source_initial_enabled_trail_pending'],'material_features_pending':e['original_material_features_pending'],'frozen_files_sha256':{str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in files},'limits':'Exact original world Mesh/Avatar/runtime-run/weights/bindpose and original textures/UV/material values;source rest untouched. Original world PS/trails/runtime shader globals not invented;PS0 alone does not mean complete effects. Raw type4/type_gain1/para_gain retained,no purchase inference. Original runtime speed/endpoint behavior unverified.'};write(target/'candidate.json',r);return r
def batch_contact(records,batch):
    font=ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc',18);sheet=Image.new('RGB',(1040,math.ceil(len(records)/2)*308),(238,241,235));d=ImageDraw.Draw(sheet)
    for i,r in enumerate(records):
        x=i%2*520;y=i//2*308;d.text((x+8,y+3),r['id']+' '+r['name']+' / '+r['model'],font=font,fill=(20,45,46))
        for j,k in enumerate(['first_frame','middle_frame']):
            with Image.open(r[k]) as im:sheet.paste(im.convert('RGB').resize((240,240)),(x+8+j*252,y+30))
        d.text((x+8,y+273),str(r['rendered_frames'])+'帧 '+str(round(r['source_duration_seconds'],3))+'秒 · PS待补'+str(r['source_initial_active_PS_pending'])+' /轮迹'+str(r['source_initial_enabled_trail_pending']),font=font,fill=(20,45,46))
    path=ROOT/'美术资产/审查接触表/20261119'/('LastZ_常规战车_第'+str(batch)+'批5款_首中帧.png');sheet.save(path);return path
def main():
    if (OUT/'candidate_batch_3_frozen.json').is_file():
        print('ALL15_ALREADY_FROZEN;reuse manifests and verification scripts;no media changes',flush=True);return
    cpu=read(OUT/'cpu_delivery_manifest.json');by={r['model']:r for r in cpu['records']};all_results=[];batch_results=[];batch=1
    for model in cpu['recommended_render_order']:
        row=by[model];folder=OUT/model;target=folder/'native_r1';target.mkdir(exist_ok=True)
        for p in [row['source_json'],read(row['source_json'])['arrays']]:assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==cpu['verified_input_files_sha256'][p]
        if not (target/'playback_evidence.json').is_file():
            while True:
                assert shutil.disk_usage('D:/').free>=5*2**30,'D below5GiB stop batch'
                if ram()>=3*2**30 and idle():break
                print('WAIT_RESOURCE',model,'RAM_GiB',round(ram()/2**30,2),'GPU_idle',idle(),flush=True);time.sleep(15)
            with (target/'render.log').open('w',encoding='utf-8') as log:r=subprocess.run([r'D:\tools\Blender\blender.exe','--background','--factory-startup','-t','4','--python-exit-code','17','--python',str(Path(__file__).with_name('lastz_native_render_20261119.py')),'--',model],stdout=log,stderr=subprocess.STDOUT,timeout=900)
            assert r.returncode==0,('Render failure',model,r.returncode)
        candidate=finish(row);all_results.append(candidate);batch_results.append(candidate);write(OUT/'candidate_manifest_native_r1.json',{'records':all_results,'completed':len(all_results),'Blender_idle_after_root':idle(),'web_modified':False});print('LASTZ_CANDIDATE_DONE',len(all_results),model,candidate['rendered_frames'],flush=True)
        if len(batch_results)==5:
            path=batch_contact(batch_results,batch);frozen=OUT/('candidate_batch_'+str(batch)+'_frozen.json');write(frozen,{'records':batch_results,'contact_sheet':str(path),'batch':batch,'web_modified':False,'visual_review_owner':'root','complete_game_presentation_accepted':False});print('LASTZ_BATCH_FROZEN',batch,str(frozen),str(path),flush=True);batch+=1;batch_results=[]
    print('LASTZ_ALL_DONE',len(all_results),'BLENDER_IDLE',idle(),'D_GiB',round(shutil.disk_usage('D:/').free/2**30,3),flush=True)
if __name__=='__main__':main()
