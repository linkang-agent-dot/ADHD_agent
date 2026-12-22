"""Export original compressed Shader GLSL evidence only; never generate replacement Shader code."""
import argparse,json,sys,hashlib,re
from pathlib import Path
sys.path.insert(0,'D:/gamelab_cache/tools/python-libs')
import UnityPy
from UnityPy.helpers import CompressionHelper
ap=argparse.ArgumentParser();ap.add_argument('--bundle',type=Path,required=True);ap.add_argument('--shader',required=True);ap.add_argument('--out',type=Path,required=True);a=ap.parse_args();assert a.bundle.is_file() and a.out.resolve().is_relative_to(Path('D:/CompetitorRender').resolve()) and not a.out.exists()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();env=UnityPy.load(str(a.bundle));matches=[o for o in env.objects if o.type.name=='Shader' and o.read_typetree()['m_ParsedForm']['m_Name']==a.shader];assert len(matches)==1;obj=matches[0];data=obj.read();a.out.mkdir(parents=True);records=[]
for i,platform in enumerate(data.platforms):
 offsets=data.offsets[i];lengths=data.compressedLengths[i];expanded=data.decompressedLengths[i]
 if isinstance(offsets,int):offsets=[offsets];lengths=[lengths];expanded=[expanded]
 for segment,(offset,size,expected) in enumerate(zip(offsets,lengths,expanded)):
  if not size:continue
  raw=CompressionHelper.decompress_lz4(bytes(data.compressedBlob)[offset:offset+size],expected);assert len(raw)==expected;target=a.out/('platform'+str(platform)+'_segment'+str(segment)+'.bin');target.write_bytes(raw);blocks=[]
  for number,match in enumerate(re.finditer(rb'[\x09\x0A\x0D\x20-\x7e]{100,}',raw)):
   if b'void main' not in match.group():continue
   dest=a.out/('platform'+str(platform)+'_segment'+str(segment)+'_glsl'+str(number)+'.glsl');dest.write_bytes(match.group());blocks.append(dict(path=str(dest),start=match.start(),end=match.end(),sha256=sha(dest)))
  records.append(dict(platform=platform,segment=segment,bytes=len(raw),blob=str(target),blob_sha256=sha(target),embedded_glsl_blocks=blocks))
proof=dict(source_bundle=str(a.bundle),source_bundle_sha256=sha(a.bundle),shader=a.shader,shader_path_id=str(obj.path_id),segments=records,source_shader_modified=False,replacement_shader_generated=False);(a.out/'all_segments.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(dict(proof=str(a.out/'all_segments.json'),segments=[dict(platform=r['platform'],bytes=r['bytes'],GLSL=len(r['embedded_glsl_blocks'])) for r in records]),ensure_ascii=False))
