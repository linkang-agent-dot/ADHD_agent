"""Read exact original default callbacks and constructor constants; never touch assets."""
import json,struct,hashlib
from pathlib import Path
B=Path('D:/gamelab_cache/State_of_Survival/source_trace_20261117');E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120/原脚本证据')
blob=(B/'libil2cpp.so').read_bytes();assert blob[:4]==b'\x7fELF' and blob[4:6]==bytes([2,1])
off=struct.unpack_from('<Q',blob,32)[0];size,num=struct.unpack_from('<HH',blob,54);segments=[]
for i in range(num):
 t,flags,f,v,p,filesz,memsz,align=struct.unpack_from('<IIQQQQQQ',blob,off+i*size)
 if t==1:segments.append((v,f,filesz))
va=0x1e36f20;v,f,n=next(s for s in segments if s[0]<=va<s[0]+s[2]);raw=blob[f+va-v:f+va-v+8];proof={'original_library_sha256':hashlib.sha256(blob).hexdigest(),'literal_va':hex(va),'literal_file_offset':f+va-v,'bytes':raw.hex(),'speedFactor_lastNormalizedTime':struct.unpack('<ff',raw),'source_modified':False}
(E/'GameEventReceiver_原构造常量.json').write_text(json.dumps(proof,indent=2),encoding='utf-8');print(json.dumps(proof))
text=(E/'世界事件_原ARM64.txt').read_text(encoding='utf-8');blocks=text.split('\n{');chosen=[]
for i,b in enumerate(blocks):
 if not b.strip():continue
 b=('{' if i else '')+b
 header=b.splitlines()[0]
 try:m=json.loads(header)
 except ValueError:continue
 if m['type']=='GameEventReceiver' and any(k in m['signature'] for k in (' Update(',' UpdateAnimatorSpeed(',' LateUpdate(',' Awake(',' CreateGameAnimator(',' GetSkill(')):
  chosen.append(b)
p=E/'GameEventReceiver_默认回调摘录.txt';p.write_text('\n'.join(chosen),encoding='utf-8');print('\n'.join(chosen))
