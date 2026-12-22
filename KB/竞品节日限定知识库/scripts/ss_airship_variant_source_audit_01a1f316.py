"""Read original prefab/PPtrs and captured frames; no new rendering or source edits."""
import json,hashlib,sys,zipfile,io
from pathlib import Path
from datetime import datetime
from PIL import Image,ImageDraw,ImageFont,ImageChops
import numpy as np
sys.path.insert(0,'D:/gamelab_cache/tools/python-libs')
import UnityPy
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316'
OUT=Path('D:/CompetitorRender/SSCity_01a1f316_20261120/飞艇同源核对_1657');OUT.mkdir(exist_ok=True)
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
def write(p,j):p.write_text(json.dumps(j,ensure_ascii=False,indent=2),encoding='utf-8')
records={x['id']:x for x in read(Path(read(A/'当前待审索引.json')['manifest']))['records']}
records.update({x['id']:x for x in read(A/'leader已批_汇总/manifest.json')['records']})
ids='29200149 29200150 29200151 29200153 29200154 29200155 29200156 29200148 29200152 29200157'.split()
requested=ids[1:8];font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',25);small=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',19)
results=[];sprite_images={};clean_images={}
def visible_pixels(im):
    arr=np.asarray(im.convert('RGBA'),dtype=np.uint16);return np.concatenate((arr[:,:,:3]*arr[:,:,3:4],arr[:,:,3:4]),axis=2)
for sid in ids:
    row=records[sid];dest=OUT/sid;dest.mkdir(exist_ok=True);inp=Path(row['source_native_input']);closure_path=Path(row['source_original_object_closure']);closure=read(closure_path)
    expected=row['host_provenance']['original_PPtr_closure_sha256'];assert sha(closure_path)==expected
    cl=next(x for x in closure['records'] if str(x['id'])==sid);bundle=inp/'original-bundles'/f"{cl['root_bundle_id']}.unity3d";assert bundle.is_file()
    env=UnityPy.load(*[str(inp/'original-bundles'/f'{bid}.unity3d') for bid in cl['logical_bundle_ids']]);rootfile=next(f for f in env.assets if any(o.type.name=='GameObject' and o.read_typetree()['m_Name']==row['source_world_key'] for o in f.objects.values()))
    objects=rootfile.objects;trees={pid:o.read_typetree() for pid,o in objects.items() if o.type.name in ['GameObject','Transform','SpriteRenderer','ParticleSystem','ParticleSystemRenderer','Animator','MonoBehaviour']}
    gos={pid:t for pid,t in trees.items() if objects[pid].type.name=='GameObject'};trs={pid:t for pid,t in trees.items() if objects[pid].type.name=='Transform'};go_to_tr={t['m_GameObject']['m_PathID']:pid for pid,t in trs.items()}
    def path_for_go(gid):
        chain=[];pid=go_to_tr[gid]
        while pid:
            t=trs[pid];g=gos[t['m_GameObject']['m_PathID']];chain.append({'name':g['m_Name'],'activeSelf':g['m_IsActive']});assert t['m_Father']['m_FileID']==0;pid=t['m_Father']['m_PathID']
        chain.reverse();return chain
    def ptr(p):
        if not p['m_PathID']:return None
        if p['m_FileID']==0:
            obj=objects[p['m_PathID']];t=trees[p['m_PathID']];gid=t['m_GameObject']['m_PathID'] if obj.type.name!='GameObject' else p['m_PathID'];return '/'.join(x['name'] for x in path_for_go(gid)[1:])+'|'+obj.type.name
        return rootfile.externals[p['m_FileID']-1].path.rsplit('/',1)[-1].lower()+':'+str(p['m_PathID'])
    sprites=[];portrait=[];body_refs=[]
    for pid,o in objects.items():
        if o.type.name!='SpriteRenderer':continue
        t=trees[pid];gid=t['m_GameObject']['m_PathID'];chain=path_for_go(gid);path='/'.join(x['name'] for x in chain[1:]);isportrait='sp_tiles_stronghold_kingdom_2021twoyear_airship_' in gos[gid]['m_Name']
        entry={'path':path,'GO_name':gos[gid]['m_Name'],'component_path_id':str(pid),'sprite_PPtr':t['m_Sprite'],'resolved_sprite_ref':ptr(t['m_Sprite']),'material_refs':[ptr(p) for p in t['m_Materials']],'color':t['m_Color'],'renderer_enabled':t['m_Enabled'],'hierarchy':chain,'sorting_layer':t['m_SortingLayerID'],'sorting_order':t['m_SortingOrder']}
        sprites.append(entry)
        if isportrait:
            sprite=o.read().m_Sprite.read();im=sprite.image.convert('RGBA');im.save(dest/'原角色贴花.png');vp=visible_pixels(im);entry.update(sprite_name=sprite.m_Name,sprite_image=str(dest/'原角色贴花.png'),sprite_image_sha256=sha(dest/'原角色贴花.png'),visible_pixel_sha256=hashlib.sha256(vp.tobytes()).hexdigest(),sprite_dimensions=list(im.size),effective_original_active=all(x['activeSelf'] for x in chain));portrait.append(entry);sprite_images[sid]=im
        else:body_refs.append({k:entry[k] for k in ['path','resolved_sprite_ref','material_refs','color','renderer_enabled','sorting_layer','sorting_order']})
    assert len(portrait)==(0 if sid=='29200148' else 1)
    if portrait:assert portrait[0]['effective_original_active'] and portrait[0]['renderer_enabled']
    # Select an existing frame around native2s. Preserve source PNG bytes; do not render or repaint.
    zp=Path(row['original_frames']['path']);fps=row['source_fps'];frame_info={}
    if zp.is_file():
        assert sha(zp)==row['original_frames']['sha256']
        with zipfile.ZipFile(zp) as z:
            names=sorted(n for n in z.namelist() if n.lower().endswith('.png') and Path(n).name.startswith('frame_'));n=min(round(2*fps),len(names)-1);data=z.read(names[n]);source=dest/'原生帧.png';source.write_bytes(data);im=Image.open(io.BytesIO(data)).convert('RGB')
        frame_info={'kind':'unchanged original captured PNG','archive':str(zp),'archive_sha256':sha(zp),'entry':names[n],'frame_index':n,'native_time_seconds':n/fps,'source_frame':str(source),'source_frame_sha256':sha(source)}
    else:
        assert sid=='29200149','Only approved baseline may have frame ZIP intentionally cleaned'
        p=Path(row['cover']['path']);assert sha(p)==row['cover']['sha256']
        with Image.open(p) as gif:
            elapsed=0;chosen=0
            for n in range(gif.n_frames):
                gif.seek(n)
                if elapsed>=2000:chosen=n;break
                elapsed+=gif.info.get('duration',0)
            gif.seek(chosen);im=gif.convert('RGB')
        source=dest/'原已批GIF解码帧.png';im.save(source);frame_info={'kind':'decoded approved baseline GIF; its raw ZIP was explicitly cleaned','source_gif':str(p),'source_gif_sha256':sha(p),'frame_index':chosen,'cover_time_ms':elapsed,'source_frame':str(source),'source_frame_sha256':sha(source)}
    arr=np.asarray(im,dtype=np.int16);bg=np.array([85,97,111],dtype=np.int16);mask=np.max(np.abs(arr-bg),axis=2)>8;ys,xs=np.nonzero(mask);assert len(xs)
    box=(max(0,int(xs.min())-8),max(0,int(ys.min())-8),min(im.width,int(xs.max())+9),min(im.height,int(ys.max())+9));clean=Image.new('RGB',(768,768),(85,97,111));crop=im.crop(box);crop.thumbnail((736,736),Image.Resampling.LANCZOS);clean.paste(crop,((768-crop.width)//2,(768-crop.height)//2));clean.save(dest/'封面_原帧完整主体.png');clean_images[sid]=clean
    result={'id':sid,'name':row['name'],'resource_key':row['source_world_key'],'configuration':row['configuration_evidence'],'root_bundle_id':cl['root_bundle_id'],'root_bundle':str(bundle),'root_bundle_sha256':sha(bundle),'root_CAB':rootfile.name,'logical_dependencies':cl['logical_bundle_ids'],'original_clips':cl['original_clips'],'original_PPtr_closure':str(closure_path),'original_PPtr_closure_sha256':sha(closure_path),'root_object_type_counts':dict(__import__('collections').Counter(o.type.name for o in objects.values())),'common_body_renderer_fingerprint':digest(sorted(body_refs,key=lambda x:x['path'])),'common_body_renderer_refs':sorted(body_refs,key=lambda x:x['path']),'portrait':portrait,'all_root_sprite_renderers':sprites,'selected_frame':frame_info,'crop_only_blank_background':list(box),'clean_cover':{'path':str(dest/'封面_原帧完整主体.png'),'sha256':sha(dest/'封面_原帧完整主体.png'),'bytes':(dest/'封面_原帧完整主体.png').stat().st_size},'source_changed':False,'new_capture_jobs':0,'ready_for_gallery':False}
    write(dest/'原源与封面证据.json',result);results.append(result)
    print(json.dumps({'id':sid,'root_bundle':cl['root_bundle_id'],'body_fp':result['common_body_renderer_fingerprint'],'portrait':portrait[0]['sprite_name'] if portrait else None,'portrait_visible_sha':portrait[0]['visible_pixel_sha256'] if portrait else None,'source_frame_kind':frame_info['kind']},ensure_ascii=False),flush=True)
base=results[0];base_im=sprite_images['29200149'];base_pixels=visible_pixels(base_im)
for result in results:
    sid=result['id'];dest=OUT/sid;canvas=Image.new('RGB',(1440,880),(239,239,239));d=ImageDraw.Draw(canvas);d.text((20,12),sid+' '+result['name'],font=font,fill=(15,15,15));canvas.paste(clean_images[sid],(12,65));d.text((25,840),'左：实际录制帧，完整主体；右：原资源角色贴花放大对照',font=small,fill=(30,30,30))
    d.text((825,62),'基准29200149：贝卡原贴花',font=font,fill=(20,20,20));ref=base_im.resize((422,310),Image.Resampling.NEAREST);canvas.paste(ref,(880,115),ref)
    d.text((825,455),sid+'：本款原贴花',font=font,fill=(20,20,20))
    if sid in sprite_images:
        im=sprite_images[sid];shown=im.resize((422,310),Image.Resampling.NEAREST);canvas.paste(shown,(880,510),shown);pixels=visible_pixels(im);diff=int(np.count_nonzero(np.any(pixels!=base_pixels,axis=2))) if pixels.shape==base_pixels.shape else None;result['difference_vs149']={'same_body_sprite_material_refs':result['common_body_renderer_fingerprint']==base['common_body_renderer_fingerprint'],'same_prefab_bundle':result['root_bundle_sha256']==base['root_bundle_sha256'],'same_portrait_visible_pixels':result['portrait'][0]['visible_pixel_sha256']==base['portrait'][0]['visible_pixel_sha256'],'different_visible_portrait_pixels':diff,'description':'共同艇体；原生启用的角色贴花内容不同，非仅名称/期数变化'}
    else:
        d.text((850,560),'通用版无角色贴花节点',font=font,fill=(20,20,20));result['difference_vs149']={'same_body_sprite_material_refs':result['common_body_renderer_fingerprint']==base['common_body_renderer_fingerprint'],'same_prefab_bundle':False,'portrait_node_absent':True,'description':'共同艇体通用版；没有149的原角色贴花节点'}
    d.text((815,835),'原贴花逐像素放大，无AI补绘/改色',font=small,fill=(30,30,30));path=dest/'差异封面_实际帧与原贴花对照.png';canvas.save(path);result['difference_cover']={'path':str(path),'sha256':sha(path),'bytes':path.stat().st_size};write(dest/'原源与封面证据.json',result)
report={'at':datetime.now().astimezone().isoformat(),'baseline_approved_id':'29200149','requested_ids':requested,'additional_source_only_ids':['29200152','29200157'],'records':results,'conclusion':'Separate original world prefabs/root bundles; shared hull sprite/material refs. Enabled per-character sprite pixels differ;148 has no portrait node. Do not equate shared hull with identical appearance.','new_A_B_C':[0,0,0],'new_AWM_jobs':0,'source_or_GIF_modified':False,'ready_for_gallery':False,'gallery_alias_changes':False,'body_comparison_scope':'SpriteRenderer asset/material/color/enable/sorting refs only; not a claim all PS/controller fields are identical'}
write(OUT/'原源差异总表.json',report)
