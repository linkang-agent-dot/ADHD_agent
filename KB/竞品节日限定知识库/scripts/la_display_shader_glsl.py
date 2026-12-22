"""Extract original GLES source strings from the compiled Shader's platform blob (not shader reconstruction)."""
import json,re,sys,struct,math
from pathlib import Path
from collections import Counter
SRC=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117\last_asylum\city_presentation')
OUT=Path(r'D:\gamelab_cache\la_display_chain_20261117')
sys.path.insert(0,r'D:\gamelab_cache\tools\python-libs')
import UnityPy
from UnityPy.helpers import CompressionHelper
def main():
    p=json.loads((OUT/'platform_probe_raw.json').read_text(encoding='utf-8'));manifest=json.loads((SRC/'restore_pack/manifest.json').read_text(encoding='utf-8'));files={f['bundle']:f['path'] for f in manifest['files']}
    shaders=[s for s in p['shaders'] if s['name'] in ['Unlit/Texture-Shadow-Outline-GPUInstancing','Custom/Unlit-Shadow-Outline-GPUInstancing','IH/IH_dissolve_RGB','IH/IH_trail']];found=[]
    for item in shaders:
        b=Path(files[item['bundle']]).read_bytes();env=UnityPy.load(b[8:] if b.startswith(b'UnityRawUnityFS\0') else b);o=next(o for o in env.objects if str(o.path_id)==str(item['pathId']));t=o.read_typetree();platform=t['platforms'].index(9);entry=lambda k:t[k][platform][0] if isinstance(t[k][platform],list) else t[k][platform]
        raw=bytes(t['compressedBlob']);off=entry('offsets');size=entry('compressedLengths');outsize=entry('decompressedLengths');blob=CompressionHelper.decompress_lz4(raw[off:off+size],outsize);strings=re.findall(rb'[\x09\x0a\x0d\x20-\x7e]{20,}',blob);codes=[s.decode('ascii') for s in strings if b'#version' in s or b'uniform ' in s or b'texelFetch' in s];text='\n\n--- ORIGINAL COMPILED PROGRAM STRING ---\n\n'.join(codes)
        target=OUT/'original_gles'/('shader_'+str(item['pathId'])+'.glsl.txt');target.parent.mkdir(exist_ok=True);target.write_text(text,encoding='utf-8');uniforms=sorted(set(re.findall(r'uniform\s+[^;\n]+;',text)));texturecalls=[line.strip() for line in text.splitlines() if any(s in line for s in ['_tex_ani','_ani','_Anim','texelFetch','in_TEXCOORD1','in_TEXCOORD2'])]
        found.append({'name':item['name'],'shader_key':[item['cab'],item['pathId']],'path':str(target),'uncompressed_platform_blob_bytes':len(blob),'code_strings':len(codes),'uniforms':uniforms,'animation_lines':list(dict.fromkeys(texturecalls))});print(item['name'],'code_strings',len(codes),'uniforms',uniforms,'ANIM_LINES',list(dict.fromkeys(texturecalls))[:35])
    probes=[]
    for payload in p['gpu_payloads']:
        b=Path(payload['path']).read_bytes();bones,frames,fps,flags=struct.unpack_from('<4e',b);total=round(bones)*round(frames);sample=min(total,2000);exact=0;patterns=Counter()
        for i in range(sample):
            row=struct.unpack_from('<4e',b,8+i*32+24);patterns[tuple(row)]+=1
            if all(abs(row[j])<1e-6 for j in range(3)) and abs(row[3]-1)<1e-6:exact+=1
        probes.append({'assetPath':payload['assetPath'],'sampled_4x4_matrices':sample,'affine_last_row_0001_count':exact,'first_4x4_matrix':[list(struct.unpack_from('<4e',b,8+i*8)) for i in range(4)],'most_common_last_rows':patterns.most_common(4)})
    (OUT/'glsl_and_matrix_evidence.json').write_text(json.dumps({'shaders':found,'matrix_stride_probes':probes},ensure_ascii=False,indent=2),encoding='utf-8');print('MATRICES',probes)
if __name__=='__main__':main()
