"""Recover verbatim original GLES text from decompressed shader blocks, no guessed UV formula."""
import hashlib,json,re,sys
from pathlib import Path
from dw_single_rig_batch_20261119 import OUT,read_json,write_json,load_bundle
from UnityPy.helpers import CompressionHelper
source=read_json(OUT/'track_r2/WorldTroopSkin_Fish/source.json')['shader'];env,objects=load_bundle(source['source']['path']);shader=objects[int(source['id'])].read()
folder=OUT/'track_r2/shader_programs';folder.mkdir(exist_ok=True);rows=[];blocks=[]
for platform,offsets,lengths,sizes in zip(shader.platforms,shader.offsets,shader.compressedLengths,shader.decompressedLengths):
    offsets=offsets if isinstance(offsets,list) else [offsets];lengths=lengths if isinstance(lengths,list) else [lengths];sizes=sizes if isinstance(sizes,list) else [sizes]
    data=b''.join(CompressionHelper.decompress_lz4(bytes(shader.compressedBlob)[o:o+n],s) for o,n,s in zip(offsets,lengths,sizes))
    blocks.append({'platform':platform,'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest(),'chunks':len(offsets)})
    seen=set()
    for match in re.finditer(rb'#version[^\x00]+',data):
        raw=match.group(0)
        if b'void main' not in raw:continue
        try:text=raw.decode('utf-8')
        except UnicodeError:continue
        sha=hashlib.sha256(raw).hexdigest()
        if sha in seen:continue
        seen.add(sha);p=folder/('platform'+str(platform)+'_'+str(len(rows)).zfill(3)+'.glsl');p.write_bytes(raw)
        rows.append({'path':str(p),'sha256':sha,'platform':platform,'has_main_uv':'_Main_UV' in text,'has_time':'_Time' in text,'bytes':len(raw)})
write_json(folder/'manifest.json',{'original_shader':source,'blocks':blocks,'programs':rows,'scope':'Verbatim UTF8 GLSL spans beginning #version and containing void main; original block SHA retained. No full shader reconstruction claim.'})
print(json.dumps({'blocks':blocks,'programs':len(rows),'with_main_uv':sum(r['has_main_uv'] for r in rows),'first':rows[:2]},ensure_ascii=False))
