"""Trace local/external PPtrs to original VAT shader + texture for unresolved city Models.
Records original shader program strings; never reconstructs shaders or animates guesses.
"""
import hashlib,json,re,sys
from pathlib import Path
sys.path.insert(0,r'D:\gamelab_cache\tools\python-libs')
import UnityPy
from UnityPy.helpers import CompressionHelper
from collect_eight_game_assets import get,CACHE,ROOT
BASE=CACHE/'Top-Force/city_audit';ART=ROOT/'美术资产'
meta=json.loads((BASE/'bundles_meta.json').read_text(encoding='utf-8'))
cab_to={c.lower():k for k,v in meta.items() for c in v['cabs']}
urls={r['name']:r['url'] for r in json.loads((BASE/'source_entries.json').read_text(encoding='utf-8'))['items'] if not r['dir']}
loaded={};sources={}
def load(bundle):
    if bundle not in loaded:
        assert 0<meta[bundle]['size']<4_000_000,(bundle,meta[bundle]['size'])
        p=get('Top-Force','download','city_audit/source/'+Path(bundle).name,parse=False,url=urls[Path(bundle).name])
        raw=p.read_bytes();e=UnityPy.load(raw[8:] if raw.startswith(b'UnityRawUnityFS\0') else raw)
        loaded[bundle]=e;sources[bundle]={'path':str(p),'sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw)}
    return loaded[bundle]
def resolve(owner,ptr):
    assert ptr['m_PathID']
    if ptr['m_FileID']==0:return owner.assets_file.objects[ptr['m_PathID']],None
    cab=owner.assets_file.externals[ptr['m_FileID']-1].path.rsplit('/',1)[-1].lower()
    bundle=cab_to[cab];e=load(bundle)
    matches=[o for o in e.objects if o.path_id==ptr['m_PathID'] and o.assets_file.name.rsplit('/',1)[-1].lower()==cab]
    assert len(matches)==1,(bundle,ptr,len(matches))
    return matches[0],bundle
batch=ART/'主城皮肤_批次_20261119/TopForce/batch.json'
data=json.loads(batch.read_text(encoding='utf-8'));results=[]
for record in data['records']:
    if record['id'] not in ['1001','1002']:continue
    root=next(r for r in record['root_audits'] if r['field']=='Model')
    bundle=next(k for k in meta if Path(k).name==Path(root['source']['path']).name);e=load(bundle)
    for renderer in [o for o in e.objects if o.type.name=='MeshRenderer']:
        for ptr in renderer.read_typetree()['m_Materials']:
            material,mb=resolve(renderer,ptr);t=material.read_typetree()
            tex=dict(t['m_SavedProperties']['m_TexEnvs']);floats=dict(t['m_SavedProperties']['m_Floats']);colors=dict(t['m_SavedProperties']['m_Colors'])
            if '_AnimTex' not in tex or not tex['_AnimTex']['m_Texture']['m_PathID']:continue
            shader,sb=resolve(material,t['m_Shader']);st=shader.read_typetree()
            animtex,tb=resolve(material,tex['_AnimTex']['m_Texture']);at=animtex.read_typetree()
            code=[]
            if 9 in st.get('platforms',[]):
                platform=st['platforms'].index(9)
                field=lambda k:st[k][platform] if isinstance(st[k][platform],list) else [st[k][platform]]
                compressed=bytes(st['compressedBlob'])
                for off,size,outsize in zip(field('offsets'),field('compressedLengths'),field('decompressedLengths')):
                    blob=CompressionHelper.decompress_lz4(compressed[off:off+size],outsize)
                    for text in re.findall(rb'[\x09\x0a\x0d\x20-\x7e]{20,}',blob):
                        if b'_AnimTex' in text and b'_CurrentAnimTimeScale' in text:code.append(text.decode('ascii'))
            unique=list(dict.fromkeys(code));source_text='\n\n--- ORIGINAL GLES PROGRAM ---\n\n'.join(unique)
            path=BASE/f'vat_{record["id"]}_original_gles.txt';path.write_text(source_text,encoding='utf-8')
            lines=list(dict.fromkeys(l.strip() for l in source_text.splitlines() if any(k in l for k in ['_AnimTex','_Time.','_CurrentAnimTimeScale','_AnimInfo_1','_CurrentAnimStartTime'])))
            positive=bool(unique and '_Time.' in source_text and floats.get('_CurrentAnimTimeScale',0)>0 and floats.get('_AniCount1',0)>0)
            item={'key':record['key'],'id':record['id'],'name':record['name'],'configuration_field':'Model',
                  'original_model_root':root,'material_path_id':str(material.path_id),'material_name':t['m_Name'],
                  'valid_keywords':t['m_ValidKeywords'],
                  'animation_parameters':{k:v for k,v in floats.items() if any(x in k for x in ['Anim','AniCount','PixelCount'])},
                  'anim_info_1':colors.get('_AnimInfo_1'),'shader_name':st.get('m_ParsedForm',{}).get('m_Name'),
                  'shader_source':sources.get(sb),'shader_path_id':str(shader.path_id),
                  'animation_texture':{'name':at['m_Name'],'width':at['m_Width'],'height':at['m_Height'],'format':at['m_TextureFormat'],'source':sources.get(tb),'path_id':str(animtex.path_id)},
                  'original_gles':str(path),'original_gles_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
                  'original_gles_program_count':len(unique),'animation_lines':lines,'original_model_has_vat':positive,
                  'scope':'本配置原Model上的VAT动态正证据；不等于ModelWorld/ModelWorldHigh原地图链已齐、GIF已产或线上实机已验。'}
            results.append(item)
OUT=ART/'主城皮肤_批次_20261119/TopForce/原Model_VAT证据.json'
OUT.write_text(json.dumps({'results':results,'sources':sources},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'output':str(OUT),'rows':[{'id':r['id'],'positive':r['original_model_has_vat'],'shader':r['shader_name'],'texture':r['animation_texture']['name'],'programs':r['original_gles_program_count']} for r in results]},ensure_ascii=False))
