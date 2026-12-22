"""Encode and verify original-action diagnostic GIFs without inventing motion."""
import hashlib,json,math
from pathlib import Path
from PIL import Image,ImageChops,ImageDraw,ImageFont
from collect_eight_game_assets import CACHE,ROOT

BASE=CACHE/'dark_war_survival/march_motion/blender'
OUT=CACHE/'dark_war_survival/march_motion/diagnostic_gifs'
KB=ROOT/'美术资产/行军动作还原'
SAMPLES=[('WorldTroopSkin_Dva02','dark_war_survival-skin-40001'),('WorldTroopSkin_Jingche','dark_war_survival-skin-40002')]

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    OUT.mkdir(exist_ok=True);KB.mkdir(parents=True,exist_ok=True)
    registry=json.loads((ROOT/'美术资产/八款游戏皮肤索引.json').read_text(encoding='utf-8'))['records']
    raw_models=json.loads((CACHE/'march_original_models.json').read_text(encoding='utf-8'))
    raw_motion=json.loads((CACHE/'march_original_motion_dependencies.json').read_text(encoding='utf-8'))
    raw_prefab=json.loads((CACHE/'march_prefab_original_components.json').read_text(encoding='utf-8'))
    records=[]
    for model,key in SAMPLES:
        folder=BASE/model;ev=json.loads((folder/'playback_evidence.json').read_text(encoding='utf-8'))
        source=json.loads((folder/'original_walk_samples.json').read_text(encoding='utf-8'))
        framing=json.loads((folder/'pivot_fixed_visible_framing.json').read_text(encoding='utf-8'))
        assert source['source_loop_time'] is True
        assert framing['content_inside_canvas'] and framing['source_files_sha256']==ev['source_files_sha256']
        for filename,expected in ev['source_files_sha256'].items():assert sha(folder/filename)==expected
        files=[folder/'frames'/f'{i:04}.png' for i in range(1,ev['frames']+1)]
        assert all(p.is_file() for p in files)
        images=[Image.open(p).convert('RGB') for p in files]
        assert all(im.size==(512,512) for im in images)
        assert len({hashlib.sha256(im.tobytes()).hexdigest() for im in images})>1
        # One palette for the entire loop prevents per-frame quantization flicker.
        palette_samples=Image.new('RGB',(128*6,128*math.ceil(len(images)/6)))
        for n,im in enumerate(images):palette_samples.paste(im.resize((128,128)),(n%6*128,n//6*128))
        palette=palette_samples.quantize(colors=256,method=Image.Quantize.MEDIANCUT)
        frames=[im.quantize(palette=palette,dither=Image.Dither.NONE) for im in images]
        # GIF centiseconds approximate 30fps as 30/40/30ms while preserving full clip time.
        duration=[(round((i+1)*100/source['fps'])-round(i*100/source['fps']))*10 for i in range(len(frames))]
        target=OUT/(model+'_原始walk_诊断.gif')
        frames[0].save(target,save_all=True,append_images=frames[1:],duration=duration,loop=0,disposal=2,optimize=False,background=frames[0].getpixel((0,0)))
        with Image.open(target) as test:
            decoded=[];times=[]
            for i in range(test.n_frames):
                test.seek(i);decoded.append(sha_pixels(test.convert('RGB')));times.append(test.info.get('duration',0))
            encoded_count=test.n_frames
            assert 1<encoded_count<=len(frames),(model,encoded_count,len(frames))
            assert len(set(decoded))>1
            assert abs(sum(times)-source['duration']*1000)<10
            assert test.info.get('loop')==0
        # Pillow may coalesce identical consecutive hold frames even with optimize=False.
        # Validate every 10ms of the decoded playback, not a false one-to-one frame count.
        expected_timeline=[sha_pixels(im.convert('RGB')) for im,ms in zip(frames,duration) for _ in range(ms//10)]
        decoded_timeline=[value for value,ms in zip(decoded,times) for _ in range(ms//10)]
        assert expected_timeline==decoded_timeline,(model,'GIF changed the original frame timeline')
        sheet=Image.new('RGB',(256*6,280*math.ceil(len(images)/6)),(243,242,235));draw=ImageDraw.Draw(sheet)
        for n,im in enumerate(images):
            x=n%6*256;y=n//6*280;sheet.paste(im.resize((256,256)),(x,y));draw.text((x+6,y+258),f'frame {n+1:02d} / t={n/30:.3f}s',fill=(25,55,45))
        contact=OUT/(model+'_全帧检查.png');sheet.save(contact)
        r=next(r for r in registry if r['key']==key);original=next(r for r in raw_models if r['key']==key)
        motion=next(b for b in raw_motion if b['bundle']==source['source_bundle'])
        original_clip=next(o for o in motion['objects'] if o['type']=='AnimationClip' and o['data']['m_Name']==source['name'])
        assert isinstance(source['source_clip_id'],str) and source['source_clip_id']==str(original_clip['id'])
        endpoint_rotations=[]
        for path,pose in source['frames'][0]['pose'].items():
            q=pose.get('q');end=source['frames'][-1]['pose'][path].get('q')
            if q is None or end is None:continue
            dot=abs(sum(a*b for a,b in zip(q,end)))/(sum(a*a for a in q)*sum(b*b for b in end))**.5
            degrees=math.degrees(2*math.acos(min(1,dot)))
            if degrees>1:endpoint_rotations.append({'bone':path.rsplit('/',1)[-1],'degrees':degrees})
        record={'key':key,'name':r['name'],'game':r['game'],'version':r['version'],'config_source_rows':r['source_rows'],'resource_keys':r['resource_keys'],
                'model':model,'source_model_prefab':original['report']['source'],'source_prefab_root_path_id':original['report']['source'].rsplit(':',1)[-1],'source_prefab_bundle_sha256':sha(Path(raw_prefab['local_bundle'])),'source_clip':source['name'],'source_clip_id':source['source_clip_id'],'source_clip_bundle':source['source_bundle'],'source_clip_bundle_sha256':sha(Path(motion['path'])),
                'gif_path':str(target),'gif_sha256':sha(target),'gif_bytes':target.stat().st_size,'gif_frames':encoded_count,'rendered_frames':len(frames),'gif_duration_ms':sum(times),'source_duration_seconds':source['duration'],'source_loop_time':source['source_loop_time'],'decoded_timeline_matches_source':True,
                'contact_sheet':str(contact),'animated_glb':str(folder/(model+'_original_walk.glb')),'evidence':str(folder/'playback_evidence.json'),'visible_bounds':framing['bbox'],
                'animated_joints':ev['animated_joints'],'mesh_vertex_delta_midframe':ev['mesh_vertex_delta_midframe'],'loop_endpoint_vertex_delta':ev['loop_endpoint_vertex_delta'],'source_pose_endpoint_rotations_over_one_degree':endpoint_rotations,
                'original_texture_images':ev['original_texture_images'],'diagnostic_only':True,'complete_in_game_presentation':False,
                'limits':['游戏实际相机与摆放未验证','原专用Shader未还原','配套粒子/车辙/烟雾/灯光特效未还原','运行时实际选择该walk片段的链路尚未实机验证','本输出用于核原模型骨骼动作，不计入完整游戏展示验收']+(['源片段旋翼首尾相位不闭合，保持原曲线，须与游戏运行时核对'] if endpoint_rotations else [])}
        records.append(record)
        print(json.dumps({k:record[k] for k in ['name','gif_path','gif_frames','gif_duration_ms','loop_endpoint_vertex_delta','visible_bounds']},ensure_ascii=False),flush=True)
    result={'purpose':'原始行军模型动作诊断；不能替代游戏内完整展示','records':records}
    (OUT/'diagnostic_motion_manifest.json').write_text(json.dumps(result,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8')
    (KB/'动作资源与验证.json').write_text(json.dumps(result,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8')

def sha_pixels(image):return hashlib.sha256(image.tobytes()).hexdigest()

if __name__=='__main__':main()
