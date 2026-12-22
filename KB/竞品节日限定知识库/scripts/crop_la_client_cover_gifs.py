"""Create deterministic source-pixel crops for LA covers, preserving the complete source timeline.
Leader 18:12: keep name bar + upper castle preview; preserve fullscreen evidence;
four existing source-render GIFs remain primary. Never writes the shared gallery.
"""
import hashlib,json
from datetime import datetime
from pathlib import Path
from bisect import bisect_right
from PIL import Image,ImageDraw,ImageFont
import numpy as np
ROOT=Path(__file__).resolve().parent.parent;ART=ROOT/'美术资产'
STAGE=ART/'交付暂存/A主城_20261119'
SOURCE=STAGE/'manifest.json';source=json.loads(SOURCE.read_text(encoding='utf-8'))
OUT=STAGE/'LA预览区裁切_1812';OUT.mkdir(exist_ok=True)
PER=STAGE/'逐款JSON_验收与裁切版';PER.mkdir(exist_ok=True)
CONTACT=ART/'审查接触表/20261119/A主城_01a1f32a/LA预览区裁切_12款.png'
BOX=(0,112,480,590)
PRIORITY={'last_asylum-skin-'+i for i in ['1002','1005','1013','1017']}
index=json.loads((ART/'八款游戏皮肤索引.json').read_text(encoding='utf-8'))['records'];bykey={r['key']:r for r in index}
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def pixel_sha(im):return hashlib.sha256(im.convert('RGB').tobytes()).hexdigest()
rows=[];validation=[]
for old in source['records']:
    r=json.loads(json.dumps(old,ensure_ascii=False))
    if r['game']=='P&S':
        r['quality'].update(leader_approved=True,leader_verdict='通过',leader_authority='LEADER_DISPATCH 2026-11-19 18:12：P&S61款通过，1059剔除同意',
                            leader_review_scope='抽查PNS静图_01/05，批次通过')
        rows.append(r);continue
    full=Path(r['media']);assert sha(full)==r['media_sha256']
    output=OUT/(r['id']+'_'+r['name']+'_名称与城堡预览_无损压缩.gif')
    frames=[];durations=[];expected=[];starts=[];elapsed=0
    with Image.open(full) as im:
        assert im.size==(480,1070)
        palette=im.getpalette();assert palette
        lut=np.full(1<<24,-1,dtype=np.int16)
        for color_index in range(len(palette)//3):
            cr,cg,cb=palette[color_index*3:color_index*3+3]
            lut[(cr<<16)|(cg<<8)|cb]=color_index
        for i in range(im.n_frames):
            im.seek(i);piece=im.convert('RGB').crop(BOX)
            rgb=np.asarray(piece,dtype=np.uint32)
            color_keys=(rgb[:,:,0]<<16)|(rgb[:,:,1]<<8)|rgb[:,:,2]
            color_indices=lut[color_keys]
            assert np.all(color_indices>=0),(r['key'],i,'local palette needs explicit mapping')
            quantized=Image.frombytes('P',piece.size,color_indices.astype(np.uint8).tobytes())
            quantized.putpalette(palette)
            assert pixel_sha(quantized)==pixel_sha(piece),(r['key'],i,'palette changed source pixels')
            frames.append(quantized);durations.append(im.info['duration']);expected.append(pixel_sha(piece));starts.append(elapsed);elapsed+=im.info['duration']
    frames[0].save(output,save_all=True,append_images=frames[1:],duration=durations,loop=0,optimize=True,disposal=1)
    total=0;unique=set()
    with Image.open(output) as im:
        count=im.n_frames
        assert im.size==(480,478)
        for i in range(count):
            im.seek(i);at=bisect_right(starts,total)-1
            assert pixel_sha(im)==expected[at],(r['key'],i,'source crop differs')
            duration=im.info['duration'];end=total+duration
            for j in range(at+1,len(starts)):
                if starts[j]>=end:break
                assert expected[j]==expected[at],(r['key'],'merged unequal frames')
            unique.add(pixel_sha(im));total=end
        assert total==elapsed and len(unique)>1
    current=bykey.get(r['key'],{})
    original= {'path':str(full),'sha256':sha(full),'detail_only':True}
    r.update(media=str(output),media_sha256=sha(output),media_type='原客户端真机GIF_名称与预览区裁切',
             dimensions=[480,478],frames=count,duration_seconds=total/1000,
             original_fullscreen_gif=original,
             crop={'source_dimensions':[480,1070],'box_ltrb':list(BOX),'resize':False,
                   'preserved':'原名称条+城堡预览区；移除顶部装扮导航、下方选项卡/皮肤商店/激活按钮',
                   'source_pixels_exact':True,'timeline_unchanged':True},
             source_kind='原真机GIF确定性像素裁切；原整屏GIF/MP4/截图保留详情，不生成或补帧')
    r['quality'].update(leader_subject_approved=True,leader_approved=False,
        leader_authority='LEADER_DISPATCH 2026-11-19 18:12：主体可认通过，要求裁上方预览区后补接触表',
        criteria='名称可读、完整主体与动态位于原预览区；逐帧源像素一致、总时长一致；待leader看裁后接触表',
        gaps=['保留原地形和预览区内说明；约20秒观察段，不宣称原循环零相位'])
    if r['key'] in PRIORITY:
        preview=current.get('preview_image') or {}
        r.update(display_label='真机参考，资源 GIF 为主',is_reference=True,
                 gallery_slot='detail_reference_only',cover_update_policy='keep_existing_resource_gif',
                 replace_existing_cover=False,existing_primary_resource_gif=preview)
    else:
        r.update(display_label='原客户端真机预览',is_reference=False,
                 gallery_slot='cover_candidate',cover_update_policy='use_crop_only_if_no_resource_gif',
                 replace_existing_cover=True,protected_cover_types=['原资源动态还原 GIF'])
    validation.append({'key':r['key'],'input_sha256':sha(full),'output_sha256':sha(output),
                       'source_frames':len(frames),'output_frames':count,'duration_ms':total,
                       'every_frame_source_pixels_match':True,'source_timeline_preserved':True,
                       'preserve_original_gif':full.is_file(),'preserve_original_mp4':Path(r['original_source']['path']).is_file()})
    rows.append(r);print(json.dumps({'id':r['id'],'crop':str(output),'frames':count,'ms':total,'resource_priority':r['key'] in PRIORITY},ensure_ascii=False),flush=True)
la=[r for r in rows if r['game']=='Last Asylum'];assert len(la)==12
font=ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc',20)
small=ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc',17)
sheet=Image.new('RGB',(1440,1200),(23,33,46));draw=ImageDraw.Draw(sheet)
for j,r in enumerate(la):
    x=j%3*480;y=j//3*300
    with Image.open(r['media']) as im:
        for k,frame in enumerate([0,im.n_frames//2]):
            im.seek(frame);piece=im.convert('RGB');piece.thumbnail((234,234),Image.Resampling.LANCZOS)
            sheet.paste(piece,(x+k*240,y+52))
    draw.text((x+6,y+4),r['id']+' '+r['name'],font=font,fill='white')
    draw.text((x+6,y+29),'资源GIF为主·仅详情参考' if r['key'] in PRIORITY else '裁后封面候选 / 首帧+中帧',font=small,fill=(174,202,220))
    draw.rectangle((x,y,x+479,y+299),outline=(73,91,110));r['contact_sheet']=str(CONTACT)
sheet.save(CONTACT)
manifest={'at':datetime.now().astimezone().isoformat(),'session':source['session'],
          'authority':'LEADER_DISPATCH 2026-11-19 18:12 首批验收与LA裁切要求',
          'status':'P&S61款leader通过；LA12裁后执行窗口已核，待leader复看接触表',
          'counts':{'static_leader_approved':61,'native_cropped_gifs':12,'gif_unique_appearances':11,
                    'resource_gif_priority_reference_only':4,'new_appearances':0},
          'source_manifest':str(SOURCE),'source_manifest_sha256':sha(SOURCE),
          'contact_sheet':str(CONTACT),'contact_sheet_sha256':sha(CONTACT),'crop_box':list(BOX),
          'original_fullscreen_preserved':True,'shared_gallery_modified':False,'records':rows}
for r in rows:(PER/(r['key']+'.json')).write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(STAGE/'manifest_验收与LA裁切版.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
proof={'at':manifest['at'],'crop_files':12,'validation':validation,'contact_sheet':str(CONTACT),
       'contact_sheet_sha256':sha(CONTACT),'four_resource_keys_preserved':sorted(PRIORITY),'per_item_json':len(rows)}
(OUT/'validation.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'manifest':str(STAGE/'manifest_验收与LA裁切版.json'),'contact':str(CONTACT),'count':len(la)},ensure_ascii=False))
