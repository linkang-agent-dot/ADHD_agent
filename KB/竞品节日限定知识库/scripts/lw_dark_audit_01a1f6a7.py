"""Approved LW cover screening plus original material/Shader audit; never alter approved media."""
import argparse,collections,hashlib,json,re,sys,warnings
from pathlib import Path
from datetime import datetime
sys.path.insert(0,'D:/gamelab_cache/tools/python-libs')
import numpy as np
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119';E=Path('E:/CompetitorRender/LWLight_01a1f6a7_20261120');E.mkdir(parents=True,exist_ok=True)
B=Path('D:/gamelab_cache/last_war/city_dlc_20261119');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('mode',choices=['scope','shaders']);ap.add_argument('--ids',nargs='+');args=ap.parse_args()
scope_path=E/'approved_scope.json'
if args.mode=='scope':
    front=read(A/'LW_前半_范围与进度.json');front_ids={r['id'] for r in front['records'] if r.get('done') and r['id'] not in front.get('delegation',{}).get('ids',[])}
    candidates=sorted([*A.glob('LastWar*/manifest.json'),*A.glob('manifest_LW*.json')],key=lambda p:p.stat().st_mtime)
    approved={};sources={}
    for p in candidates:
        d=read(p)
        if d.get('ready_for_gallery') is not True:continue
        for r in d.get('records',[]):
            sid=str(r.get('id',''))
            if sid in front_ids and r.get('ready_for_gallery') is True and isinstance(r.get('cover'),dict):approved[sid]=r;sources[sid]=str(p)
    missing_front=front_ids-approved.keys()
    assert not missing_front,sorted(missing_front)
    for rel in ['LW_后半_01a1f316/leader已批_汇总/manifest.json','LW_前半让渡_01a1f316/leader已批_汇总/manifest.json','LW_Nova重试_01a1f316/leader已批_批01_0827/manifest.json']:
        p=A/rel;d=read(p);assert d['ready_for_gallery'] is True
        for r in d['records']:
            assert r.get('ready_for_gallery') is True
            approved[str(r['id'])]=r;sources[str(r['id'])]=str(p)
    records=[]
    for sid,r in approved.items():
        cover=Path(r['cover']['path']);assert cover.is_file();assert sha(cover)==r['cover']['sha256']
        samples=[]
        with Image.open(cover) as im:
            for index in sorted({0,im.n_frames//4,im.n_frames//2,3*im.n_frames//4,im.n_frames-1}):
                im.seek(index);rgb=np.asarray(im.convert('RGB'));bg=rgb[0,0].astype(int);fg=np.max(np.abs(rgb.astype(int)-bg),axis=2)>12
                yy,xx=np.indices(fg.shape);central=fg&(xx>=rgb.shape[1]*.2)&(xx<rgb.shape[1]*.8)&(yy>=rgb.shape[0]*.2)&(yy<rgb.shape[0]*.85)
                pix=rgb[central] if central.sum()>100 else rgb[fg]
                if not len(pix):continue
                v=pix.max(axis=1).astype(float);mn=pix.min(axis=1).astype(float);lum=pix@np.array([.2126,.7152,.0722]);sat=(v-mn)/np.maximum(v,1)
                samples.append({'frame':index,'pixels':len(pix),'mean_luma':float(lum.mean()),'median_luma':float(np.median(lum)),'mean_saturation':float(sat.mean()),'dark_fraction_luma_lt45':float((lum<45).mean()),'bright_fraction_rgb_ge250':float((pix.min(axis=1)>=250).mean())})
        metrics={k:round(float(np.mean([v[k] for v in samples])),4) for k in ['mean_luma','median_luma','mean_saturation','dark_fraction_luma_lt45','bright_fraction_rgb_ge250']} if samples else {}
        suspect=bool(metrics and (metrics['mean_luma']<85 or metrics['median_luma']<55 or metrics['dark_fraction_luma_lt45']>.45 or (metrics['mean_luma']<110 and metrics['mean_saturation']<.20)))
        records.append({'id':sid,'name':r.get('name'),'manifest':sources[sid],'approved_record':r,'cover_sha256_verified':True,'metrics':metrics,'sample_metrics':samples,'dark_screen_candidate':suspect,'shader_audited':False,'visual_review':'pending','qualified_replacement':False})
    result={'at':datetime.now().astimezone().isoformat(),'scope':'Approved front122 + current approved back/transfer/Nova, deduplicated by exact ID; replacement does not count new appearance.','front_approved_count':len(front_ids),'approved_unique_count':len(records),'machine_dark_count':sum(r['dark_screen_candidate'] for r in records),'thresholds':'Central foreground at 5 decoded cover frames. Candidate if mean luma<85 or median<55 or dark fraction>.45 or mean<110 with saturation<.20. Effects/background can bias this screen; Shader audit and visual review are required.','records':records,'new_A_B_C':[0,0,0]}
    scope_path.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    (A/'LW角色发黑_修复清单_20261120.json').write_text(json.dumps({k:v for k,v in result.items() if k!='records'}|{'source_inventory':str(scope_path),'source_inventory_sha256':sha(scope_path),'records':[{k:v for k,v in r.items() if k not in ('approved_record','sample_metrics')} for r in records]},ensure_ascii=False,indent=2),encoding='utf-8')
    font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',16);selected=sorted([r for r in records if r['dark_screen_candidate'] or r['id']=='16166'],key=lambda r:r['metrics'].get('mean_luma',999))
    for page,start in enumerate(range(0,len(selected),40),1):
        rows=selected[start:start+40];sheet=Image.new('RGB',(1000,240*((len(rows)+4)//5)),(32,35,41));draw=ImageDraw.Draw(sheet)
        for n,r in enumerate(rows):
            with Image.open(r['approved_record']['cover']['path']) as im:im.seek(im.n_frames//2);frame=im.convert('RGB');frame.thumbnail((190,185))
            x=(n%5)*200;y=(n//5)*240;sheet.paste(frame,(x+(200-frame.width)//2,y));draw.text((x+4,y+186),r['id']+' '+str(r['name'])[:12],font=font,fill='white');draw.text((x+4,y+211),'Y='+str(round(r['metrics']['mean_luma'],1))+' S='+str(round(r['metrics']['mean_saturation'],2)),font=font,fill='white')
        sheet.save(E/('机器低亮候选_%02d.png'%page))
    print(json.dumps({'approved':len(records),'dark_candidates':sum(r['dark_screen_candidate'] for r in records),'front':len(front_ids),'ids':[r['id'] for r in selected],'contact_sheets':len(list(E.glob('机器低亮候选_*.png')))},ensure_ascii=False));sys.exit()
import UnityPy
UnityPy.config.FALLBACK_UNITY_VERSION='2019.4.41f1';warnings.filterwarnings('ignore',message='No valid Unity version found.*')
d=read(scope_path);wanted=set(args.ids or [r['id'] for r in d['records']]);mapping=read(B/'city_root_dlc_map.json');byid={r['id']:r for r in mapping['records']};index=mapping['bundle_index'];out=E/'shader_audits';out.mkdir(exist_ok=True)
for row in d['records']:
    sid=row['id']
    if sid not in wanted:continue
    target=out/(sid+'.json')
    if target.exists():print('CACHED',sid,flush=True);continue
    r=byid[sid];todo=[b['id'] for b in r['bundles']];seen=set()
    while todo:
        bid=todo.pop()
        if bid in seen:continue
        seen.add(bid);todo.extend(index[str(bid)]['dependencies'])
    files=[];missing=[]
    for bid in seen:
        name=index[str(bid)]['name'];p=next((p for parent in [B/'original_cdn',B/'half_01a1f316/original_cdn',B/'half_01a1f316/original_cdn_retry1',B/'half_01a1f316/original_cdn_retry2'] if (p:=parent/name).is_file()),None)
        if p:files.append(p)
        else:missing.append(name)
    if missing:target.write_text(json.dumps({'id':sid,'complete':False,'missing':missing},indent=2),encoding='utf-8');print('MISSING',sid,len(missing),flush=True);continue
    env=UnityPy.load(*[str(p) for p in files]);assets={str(o.assets_file.name).casefold():o.assets_file for o in env.objects};mats=[]
    for o in env.objects:
        if o.type.name!='Material':continue
        t=o.read_typetree();ptr=t['m_Shader'];af=o.assets_file
        if not ptr['m_PathID']:continue
        if ptr['m_FileID']:af=assets[af.externals[ptr['m_FileID']-1].path.replace('\\','/').split('/')[-1].casefold()]
        sh=af.objects[ptr['m_PathID']];st=sh.read_typetree();name=st.get('m_ParsedForm',{}).get('m_Name','');character=bool(re.search(r'charact?or|character|skin|pbr',name,re.I))
        mats.append({'name':t['m_Name'],'path_id':str(o.path_id),'cab':str(o.assets_file.name),'shader':name,'character_shader_candidate':character,'shader_path_id':str(sh.path_id),'shader_object_sha256':hashlib.sha256(sh.get_raw_data()).hexdigest()})
    value={'id':sid,'complete':True,'configured_root':r['configured_root'],'source_materials':mats,'character_shaders':sorted({m['shader'] for m in mats if m['character_shader_candidate']}),'source_bundles':[str(p) for p in files],'scope':'Materials from exact root dependency closure; attachment to active body must be visually/source verified. No original bytes changed.'}
    target.write_text(json.dumps(value,ensure_ascii=False,indent=2),encoding='utf-8');print('SHADER',sid,value['character_shaders'],flush=True)
