"""Stage a separate diagnostic player; preserve raw originals and verify normalized payloads."""
import json,shutil,struct,hashlib,sys,warnings
from pathlib import Path
sys.path.insert(0,r'D:\gamelab_cache\tools\python-libs');import UnityPy
UnityPy.config.FALLBACK_UNITY_VERSION='2019.4.41f1';warnings.filterwarnings('ignore',message='No valid Unity version found.*')
ROOT=Path(__file__).resolve().parent.parent;BASE=Path(r'D:\gamelab_cache\last_war\city_dlc_20261119');PROJECT=Path(r'D:\CompetitorRender\LWCity_20261119');SOURCE=ROOT/'scripts/lw_city_original_preview'
assert shutil.disk_usage(BASE).free>=5*2**30
for folder in ['Assets/OriginalPreview','Assets/Editor','Assets/StreamingAssets/lw-original','Packages','ProjectSettings','outputs']:(PROJECT/folder).mkdir(parents=True,exist_ok=True)
for src,dest in [('LwCityPlayer.cs','Assets/OriginalPreview/LwCityPlayer.cs'),('LwNativePipelineAsset.cs','Assets/OriginalPreview/LwNativePipelineAsset.cs'),('LwCityBuild.cs','Assets/Editor/LwCityBuild.cs')]:shutil.copyfile(SOURCE/src,PROJECT/dest)
modules=['assetbundle','director','jsonserialize','particlesystem','physics','audio','animation','imgui','imageconversion','unitywebrequest','unitywebrequestassetbundle','unitywebrequesttexture']
(PROJECT/'Packages/manifest.json').write_text(json.dumps({'dependencies':{'com.unity.modules.'+m:'1.0.0' for m in modules}},indent=2),encoding='utf-8');(PROJECT/'ProjectSettings/ProjectVersion.txt').write_text('m_EditorVersion: 2022.3.61f1c1\n',encoding='utf-8')
mapping=json.loads((BASE/'city_root_dlc_map.json').read_text(encoding='utf-8'));r=next(r for r in mapping['records'] if r['id']=='10007');index=mapping['bundle_index'];todo=[b['id'] for b in r['bundles']];ids=set()
while todo:
    bid=todo.pop()
    if bid in ids:continue
    ids.add(bid);todo.extend(index[str(bid)]['dependencies'])
spec=[];proof=[]
def sha(raw):return hashlib.sha256(raw).hexdigest()
def normalize(raw):
    magic=b'UnityFS\0';assert raw.startswith(magic);pos=len(magic);version=struct.unpack_from('>I',raw,pos)[0];pos+=4;strings=[]
    for i in range(2):end=raw.index(0,pos);strings.append(raw[pos:end]);pos=end+1
    assert version in [6,7],('Unreviewed bundle format',version)
    old_size,compressed,uncompressed,flags=struct.unpack_from('>QIII',raw,pos);assert old_size==len(raw)
    old_data_start=(pos+20+15)//16*16
    head=magic+struct.pack('>I',version)+strings[0]+b'\0'+b'2019.4.41f1\0'
    new_data_start=(len(head)+20+15)//16*16;delta=new_data_start-old_data_start
    new=head+struct.pack('>QIII',len(raw)+delta,compressed,uncompressed,flags)
    new+=b'\0'*(new_data_start-len(new));new+=raw[old_data_start:]
    assert new[new_data_start:]==raw[old_data_start:]
    return new,{'original_version_strings':[x.decode() for x in strings],'header_bytes_delta':delta,'compressed_payload_unchanged':True}
for bid in sorted(ids):
    b=index[str(bid)];p=BASE/'original_cdn'/b['name'];raw=p.read_bytes();normalized,change=normalize(raw);dest=PROJECT/'Assets/StreamingAssets/lw-original'/b['name'];dest.write_bytes(normalized)
    # Object payload bytes must survive the header-only adaptation.
    before=UnityPy.load(raw);after=UnityPy.load(normalized);old={o.path_id:sha(o.get_raw_data()) for o in before.objects};new={o.path_id:sha(o.get_raw_data()) for o in after.objects};assert old==new
    spec.append({'name':b['name'],'file':b['name'],'sha256':sha(normalized),'originalSha256':sha(raw)});proof.append({'source':str(p),'source_sha256':sha(raw),'runtime_copy':str(dest),'runtime_sha256':sha(normalized),'objects_verified':len(old),**change})
config={'bundles':spec,'rootBundle':r['bundles'][0]['name'],'rootPath':r['manifest_paths'][0],'skinId':'10007','capture':False,'fps':12,'resolution':640,'seconds':15}
(PROJECT/'Assets/StreamingAssets/lw-original/config.json').write_text(json.dumps(config,ensure_ascii=False,indent=2),encoding='utf-8')
(PROJECT/'outputs/source-adaptation.json').write_text(json.dumps({'config':config,'proof':proof,'diagnostic_only':True,'original_color_space':1,'original_color_space_name':'Linear'},ensure_ascii=False,indent=2),encoding='utf-8')
(PROJECT/'Assets/link.xml').write_text('<linker><assembly fullname="Assembly-CSharp" preserve="all"/><assembly fullname="UnityEngine.ParticleSystemModule" preserve="all"/><assembly fullname="UnityEngine.AnimationModule" preserve="all"/></linker>',encoding='utf-8')
template=(ROOT/'scripts/run_local_android_original.ps1').read_text(encoding='utf-8')
template=template.replace(r'D:\CompetitorRender\LA_20261117',str(PROJECT)).replace('AndroidOriginalBuild.Build','LwCityBuild.Build').replace('CompetitorOriginalPreview.apk','LwCityOriginal.apk')
template='\n'.join(line for line in template.splitlines() if not line.startswith('$env:ORIGINAL_PREVIEW_APP_') and not line.startswith('$env:ORIGINAL_PREVIEW_SOURCE_MANIFEST'))+'\n'
(ROOT/'scripts/run_local_lw_city_probe.ps1').write_text(template,encoding='utf-8-sig')
(PROJECT/'outputs/android-prepared.json').write_text(json.dumps({'runtime_version':'lw_probe_v1','project':str(PROJECT),'source_root':r['configured_root'],'bundles':len(spec),'diagnostic_only':True},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'project':str(PROJECT),'root':r['configured_root'],'bundles':len(spec),'bytes':sum(Path(x['runtime_copy']).stat().st_size for x in proof),'original_object_payloads_verified':True,'rendering_started':False},ensure_ascii=False))
