"""Extract native GLES shader variants used by LastZ trails and particles."""
import json,hashlib,re
from pathlib import Path
from lz_march_native_20261119 import CACHE,Source,write
from UnityPy.helpers import CompressionHelper
def main():
 sources=[CACHE/'effects_source/trails.json',CACHE/'effects_source/particles/50016.json'];mats={}
 for p in sources:mats.update(json.loads(p.read_text(encoding='utf-8'))['materials'])
 shaders={(m['shader_cab'],m['shader_id']):m['shader_name'] for m in mats.values()};s=Source();result=[]
 for (cab,pid),name in shaders.items():
  shader=s.cab(cab)[0][int(pid)].read();folder=CACHE/'effects_source/shader_programs'/str(pid);folder.mkdir(parents=True,exist_ok=True);programs=[]
  for platform,offsets,lengths,sizes in zip(shader.platforms,shader.offsets,shader.compressedLengths,shader.decompressedLengths):
   if platform!=9:continue
   offsets=offsets if isinstance(offsets,list) else [offsets];lengths=lengths if isinstance(lengths,list) else [lengths];sizes=sizes if isinstance(sizes,list) else [sizes]
   data=b''.join(CompressionHelper.decompress_lz4(bytes(shader.compressedBlob)[o:o+n],sz) for o,n,sz in zip(offsets,lengths,sizes));seen=set()
   for match in re.finditer(rb'#version[^\x00]+',data):
    raw=match.group(0)
    if b'void main' not in raw:continue
    sha=hashlib.sha256(raw).hexdigest()
    if sha in seen:continue
    seen.add(sha);p=folder/f'{len(programs):04d}.glsl';p.write_bytes(raw);programs.append({'path':str(p),'sha256':sha,'bytes':len(raw)})
  result.append({'name':name,'cab':cab,'id':pid,'programs':programs})
 write(CACHE/'effects_source/shader_programs/index.json',result);print(json.dumps([{'name':r['name'],'programs':len(r['programs']),'first':r['programs'][:1]} for r in result]))
if __name__=='__main__':main()
