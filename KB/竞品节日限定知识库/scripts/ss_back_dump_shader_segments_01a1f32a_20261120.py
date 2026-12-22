"""Read every original compressed shader segment; extract embedded GLSL bytes without rewriting source."""
from pathlib import Path
p=Path(__file__).with_name('ss_back_export_timecycle_shader_01a1f32a_20261120.py');s=p.read_text(encoding='utf-8');anchor='text=export_shader(shader.read());';assert s.count(anchor)==1;s=s.replace(anchor,'data=shader.read();text=export_shader(data);');anchor='print(json.dumps(r,ensure_ascii=False))';assert s.count(anchor)==1
extra='''
from UnityPy.helpers import CompressionHelper
import re
segments=[]
for i,platform in enumerate(data.platforms):
 offsets=data.offsets[i];lengths=data.compressedLengths[i];expanded=data.decompressedLengths[i]
 if isinstance(offsets,int):offsets=[offsets];lengths=[lengths];expanded=[expanded]
 for segment,(offset,size,expected) in enumerate(zip(offsets,lengths,expanded)):
  if not size:continue
  raw=CompressionHelper.decompress_lz4(bytes(data.compressedBlob)[offset:offset+size],expected);assert len(raw)==expected;target=out/('platform'+str(platform)+'_segment'+str(segment)+'.bin');target.write_bytes(raw);blocks=[]
  for number,match in enumerate(re.finditer(rb'[\\x09\\x0A\\x0D\\x20-\\x7e]{100,}',raw)):
   if b'void main' not in match.group():continue
   dest=out/('platform'+str(platform)+'_segment'+str(segment)+'_glsl'+str(number)+'.glsl');dest.write_bytes(match.group());blocks.append({'path':str(dest),'start':match.start(),'end':match.end(),'sha256':sha(dest)})
  segments.append({'platform':platform,'segment':segment,'offset':offset,'compressed_bytes':size,'decompressed_bytes':len(raw),'blob':str(target),'blob_sha256':sha(target),'embedded_glsl_blocks':blocks})
(out/'all_segments.json').write_text(json.dumps({'source_shader':r,'segments':segments,'original_shader_bytes_changed':False,'runtime_or_material_changed':False,'note':'UnityPy export ignores current m_PlayerSubPrograms; these are original decompressed bytes/ASCII blocks, not replacement shaders.'},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'segments':[{'platform':x['platform'],'segment':x['segment'],'bytes':x['decompressed_bytes'],'GLSL':len(x['embedded_glsl_blocks'])} for x in segments],'provenance':str(out/'all_segments.json')},ensure_ascii=False))
''';s=s.replace(anchor,extra);exec(compile(s,str(p),'exec'))
