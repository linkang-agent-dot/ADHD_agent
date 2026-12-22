"""Stage the three authorized light comparisons from original accepted capture requests and unchanged bundles."""
import argparse,hashlib,json,os,struct,zlib,shutil
from pathlib import Path
from datetime import datetime
R=Path(__file__).resolve().parent.parent;E=Path('E:/CompetitorRender/LWLight_01a1f6a7_20261120');B=Path('D:/gamelab_cache/last_war/city_dlc_20261119');PKG='com.tap4fun.lwlight01a1f6a7';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--attach-apk',type=Path);a=ap.parse_args();ids=['16166','16216','16054'];scope=read(E/'approved_scope.json');records={r['id']:r for r in scope['records']};base=E/'native_inputs';cache=E/'immutable_bundles';cache.mkdir(exist_ok=True)
if a.attach_apk:
    apk=a.attach_apk;assert apk.is_file();result=read(apk.parent/'build-result.json');process=read(apk.parent/'android-process-result.json');assert result=={'result':'Succeeded','errors':0} and process['exitCode']==0
    for sid in ids:
        out=base/sid;assert out.is_dir() and not (out/'LwCityOriginal.apk').exists();os.link(apk,out/'LwCityOriginal.apk');(out/'input.json').write_text(json.dumps({'package':PKG,'revision':'V28-light-same-camera-'+sid,'sha256':sha(apk)},indent=2),encoding='utf-8')
    print(json.dumps({'attached':ids,'apk_sha256':sha(apk)}));raise SystemExit()
assert shutil.disk_usage('D:/').free>=5*2**30
mapping=read(B/'city_root_dlc_map.json');catalog={r['name']:r for r in mapping['bundle_index'].values()};source_dirs=[B/'original_cdn',B/'half_01a1f316/original_cdn',B/'half_01a1f316/original_cdn_retry1',B/'half_01a1f316/original_cdn_retry2'];proof=[]
for sid in ids:
    row=records[sid];old=row['approved_record'];media=Path(old['cover']['path']).parent.parent;assert media.is_dir();evidence=media/'原证据'/sid;request=evidence/'capture_request.json';assert request.is_file(),request
    original=read(request);assert original['skinId']==sid and original['capture'] is True
    out=base/sid;assert not out.exists();(out/'requests').mkdir(parents=True);(out/'original-bundles').mkdir()
    sources=[]
    for bundle in original['bundles']:
        b=catalog[bundle['name']];source=None
        for parent in source_dirs:
            p=parent/b['name']
            if p.is_file() and p.stat().st_size==b['size'] and zlib.crc32(p.read_bytes())==b['crc']:source=p;break
        assert source is not None,('No verified original bundle',sid,b['name'])
        raw=source.read_bytes();assert raw.startswith(b'UnityFS\0');pos=8;version=struct.unpack_from('>I',raw,pos)[0];pos+=4;assert version==7;strings=[]
        for _ in range(2):end=raw.index(0,pos);strings.append(raw[pos:end]);pos=end+1
        size,compressed,uncompressed,flags=struct.unpack_from('>QIII',raw,pos);assert size==len(raw);old_start=(pos+20+15)//16*16;head=b'UnityFS\0'+struct.pack('>I',7)+strings[0]+b'\0'+b'2019.4.41f1\0';new_start=(len(head)+20+15)//16*16
        normalized=head+struct.pack('>QIII',len(raw)+new_start-old_start,compressed,uncompressed,flags);normalized+=b'\0'*(new_start-len(normalized));normalized+=raw[old_start:]
        assert hashlib.sha256(normalized).hexdigest()==bundle['sha256'],('Must match old accepted native bundle byte-for-byte',sid,b['name'])
        canonical=cache/bundle['sha256']
        if canonical.exists():assert sha(canonical)==bundle['sha256']
        else:canonical.write_bytes(normalized)
        os.link(canonical,out/'original-bundles'/bundle['file']);sources.append({'source':str(source),'original_sha256':sha(source),'native_sha256':bundle['sha256'],'old_native_bytes_matched':True})
    camera=old['camera'];cfg=dict(original);cfg.update(fixedComparisonCamera=True,comparisonCameraPosition=camera['position'],comparisonCameraEuler=dict(zip(['x','y','z'],camera['euler'])),comparisonCameraFOV=camera.get('FOV',camera.get('field_of_view',10)))
    for capture,label in [(False,'diagnostic'),(True,'cycle')]:
        q=dict(cfg,capture=capture,runId=sid+'-'+label);(out/'requests'/(sid+'-'+label+'.json')).write_text(json.dumps(q,ensure_ascii=False,indent=2),encoding='utf-8')
    (out/'batch.json').write_text(json.dumps({'runs':[{'id':sid,'name':old['name']}],'configuration_count':1,'appearance_count':1,'mode':'timeline','comparison_only':True,'new_A_B_C':[0,0,0]},ensure_ascii=False,indent=2),encoding='utf-8')
    worker=(R/'scripts/lw_city_half_01a1f316/device_batch_internal.py').read_text(encoding='utf-8-sig');assert 'com.tap4fun.lwcityhalf01a1f316' in worker;worker=worker.replace('com.tap4fun.lwcityhalf01a1f316',PKG);(out/'device_batch.py').write_text(worker,encoding='utf-8');shutil.copyfile(R/'scripts/lw_city_half_01a1f316/png_probe.py',out/'png_probe.py')
    proof.append({'id':sid,'name':old['name'],'old_approved_manifest':row['manifest'],'old_capture_request':str(request),'old_capture_request_sha256':sha(request),'old_record':old,'fixed_camera':camera,'input':str(out),'native_bundles':sources,'changes':['V28 generic native lighting','fixed old accepted camera through general request fields','own package identity'],'source_shaders_materials_textures_changed':False,'new_A_B_C':[0,0,0]})
(E/'sample_stage.json').write_text(json.dumps({'at':datetime.now().astimezone().isoformat(),'ids':ids,'records':proof,'leader_approval_required_before_bulk':True,'website_modified':False},ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'inputs':[r['input'] for r in proof],'bundles':[len(r['native_bundles']) for r in proof]},ensure_ascii=False))
