"""Verify/freeze two native tread restoration candidates; keeps the thirteen-file batch unchanged."""
import hashlib,json,math
from pathlib import Path
from PIL import Image,ImageChops,ImageDraw,ImageFont
from dw_single_rig_batch_20261119 import OUT,ROOT,read_json,write_json
prepared={r['model']:r for r in read_json(OUT/'prepared.json')['records']};brief={r['model']:r for r in read_json(OUT/'visible_parts_brief.json')['rows']}
records=[]
for name in ['WorldTroopSkin_Fish','WorldTroopSkin_PiJiuJie']:
    folder=OUT/'track_r2'/name;source=read_json(folder/'source.json');e=read_json(folder/'playback_evidence.json');count=e['frames'];fps=e['source_fps'];track=e['track_restoration']
    assert e['revision']=='track_r2' and track['combined_cycle_frames']==count and source['texture']['wrap_u']==source['texture']['wrap_v']==0
    assert len(source['vertices']) in [194,283] and max(track['uv_closure_error'])<1e-6 and source['vertex_colors'] is None
    paths=[folder/'frames'/('%04d.png'%(i+1)) for i in range(count)];assert all(p.is_file() for p in paths)
    frames=[Image.open(p).convert('RGB') for p in paths];atlas=Image.new('RGB',(1024,math.ceil(count/8)*128),(23,33,46))
    for i,im in enumerate(frames):atlas.paste(im.resize((128,128)),((i%8)*128,(i//8)*128))
    palette=atlas.quantize(colors=256,dither=Image.Dither.NONE);indexed=[im.quantize(palette=palette,dither=Image.Dither.NONE) for im in frames]
    durations=[10*(round((i+1)*100/fps)-round(i*100/fps)) for i in range(count)];gif=folder/(name+'_原履带与run_r2.gif')
    indexed[0].save(gif,save_all=True,append_images=indexed[1:],duration=durations,loop=0,disposal=2,optimize=False)
    wanted=[]
    for im,duration in zip(indexed,durations):wanted.extend([hashlib.sha256(im.convert('RGB').tobytes()).hexdigest()]*(duration//10))
    actual=[]
    with Image.open(gif) as decoded:
        gif_frames=decoded.n_frames
        for i in range(decoded.n_frames):
            decoded.seek(i);actual.extend([hashlib.sha256(decoded.convert('RGB').tobytes()).hexdigest()]*(decoded.info['duration']//10))
    assert actual==wanted and abs(sum(durations)/1000-e['duration'])<.006
    change=ImageChops.difference(frames[0],frames[count//4]).getbbox();assert change
    contact=folder/'all_frames_r2.png';atlas.save(contact)
    source_missing=brief[name]['initial_emitting_and_renderer_enabled_count']
    limits='Original tread Mesh/UV0/texture and rigid source bone indices restored; shader UV and color operations verified in original no-keyword GLES fragment. Body uses exact native run; no original Unity renderer equivalence claimed.'
    if not track['source_skeletal_loop']:limits+=' Native run is1s nonlooping, then holds its exact original endpoint while the native4s tread UV cycle completes; original game host replay behavior remains unverified.'
    if source_missing:limits+=f' {source_missing} initially active+emitting+renderer-enabled native body particle nodes remain unrendered; not a complete-effect acceptance.'
    result={**prepared[name],'revision':'track_r2','status':'candidate_pending_parent_review','source_level':'原行军动作还原 GIF','gif':str(gif),'gif_sha256':hashlib.sha256(gif.read_bytes()).hexdigest(),'gif_frames':gif_frames,'rendered_frames':count,'duration_seconds':sum(durations)/1000,'decoded_timeline_matches_original_quantized_frames':True,'contact_sheet':str(contact),'first_frame':str(paths[0]),'middle_frame':str(paths[count//2]),'evidence':str(folder/'playback_evidence.json'),'track_source':str(folder/'source.json'),'track_source_sha256':hashlib.sha256((folder/'source.json').read_bytes()).hexdigest(),'track_restoration':track,'texture_wrap_verified':source['texture']['original_texture_settings'],'initial_active_body_particle_nodes_not_restored':source_missing,'complete_game_presentation_accepted':False,'limits':limits,'uv_and_body_pixel_change_bbox':list(change)}
    write_json(folder/'candidate_r2.json',result);records.append(result)
frozen=read_json(OUT/'candidate_batch_13_review_20261119.json');checks={}
for row in frozen['records']:
    for path,sha in row['frozen_files_sha256'].items():assert hashlib.sha256(Path(path).read_bytes()).hexdigest()==sha;checks[path]=True
font=ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc',20);sheet=Image.new('RGB',(1040,600),(238,241,235));draw=ImageDraw.Draw(sheet)
for i,row in enumerate(records):
    draw.text((10,i*300+5),row['name']+' r2 原履带/原run · '+str(row['duration_seconds'])+'秒',font=font,fill=(20,45,46))
    for col,key in enumerate(['first_frame','middle_frame']):
        with Image.open(row[key]) as im:sheet.paste(im.convert('RGB').resize((256,256)),(20+col*280,i*300+35))
    draw.text((600,i*300+55),'原履带已补\n原UV速度 '+str(row['track_restoration']['uv_speed_original'])+'\n未还原主体PS '+str(row['initial_active_body_particle_nodes_not_restored']),font=font,fill=(20,45,46))
p=ROOT/'美术资产/审查接触表/20261119/DW_两款原履带_r2_首中帧.png';sheet.save(p)
write_json(OUT/'track_r2/candidate_manifest_r2.json',{'records':records,'contact_sheet':str(p),'frozen_thirteen_unchanged':all(checks.values()),'frozen_files_checked':len(checks),'web_data_modified':False})
print(json.dumps({'r2':[(r['name'],r['gif_frames'],r['duration_seconds']) for r in records],'contact_sheet':str(p),'manifest':str(OUT/'track_r2/candidate_manifest_r2.json'),'frozen_thirteen_unchanged':True},ensure_ascii=False))
