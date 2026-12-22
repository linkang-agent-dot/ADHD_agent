"""Read-only SS ARM64 component evidence with original method/call bindings."""
import bisect,hashlib,json,sys
from pathlib import Path
sys.path.insert(0,'D:/gamelab_cache/tools/python-libs');from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
R=Path(__file__).resolve().parent.parent;B=Path('D:/gamelab_cache/State_of_Survival/source_trace_20261117');E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120/原脚本证据');E.mkdir(parents=True,exist_ok=True);methods=json.loads((B/'native/native_methods.json').read_text(encoding='utf-8'));addresses=[m['va'] for m in methods];binary=(B/'libil2cpp.so').read_bytes();selected=[m for m in methods if m['type'] in ('NightElement','RendererSortingLayerModifier','RendererSortingOrderModifier','ParticleVisualEffect','ParticleVisualEffectCorePlayer','SimpleVisualEffect') or m['type']=='VisualEffect' and 'NexgenDragonFramework' in m['source']];dis=Cs(CS_ARCH_ARM64,CS_MODE_ARM);lines=[];calls=[]
def resolve(va):
 i=bisect.bisect_right(addresses,va)-1
 if i>=0 and va<methods[i]['va']+methods[i]['length']:return methods[i]['type']+'::'+methods[i]['signature']
 return hex(va)
seen=set()
for m in selected:
 if m['va'] in seen:continue
 seen.add(m['va']);lines.append('\n'+json.dumps(m,ensure_ascii=False));targets=[]
 for ins in dis.disasm(binary[m['offset']:m['offset']+m['length']],m['va']):
  extra=''
  if ins.mnemonic in ('bl','b') and ins.op_str.startswith('#0x'):
   target_va=int(ins.op_str[1:],16)
   if ins.mnemonic=='bl' or not m['va']<=target_va<m['va']+m['length']:target=resolve(target_va);extra=' ; '+target;targets.append(target)
  lines.append(f'{ins.address:x}: {ins.mnemonic} {ins.op_str}{extra}')
 calls.append({'type':m['type'],'signature':m['signature'],'original_va':m['va'],'length':m['length'],'source_signature_file':m['source'],'direct_calls':targets})
out=E/'Night与排序_原ARM64.txt';out.write_text('\n'.join(lines),encoding='utf-8');(E/'Night与排序_原调用链.json').write_text(json.dumps({'source_library':str(B/'libil2cpp.so'),'source_library_sha256':hashlib.sha256(binary).hexdigest(),'source_method_index':str(B/'native/native_methods.json'),'records':calls,'source_modified':False,'semantic_implementation_not_yet_restored':True},ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'evidence':str(out),'methods':len(calls),'lines':len(lines)},ensure_ascii=False));print(json.dumps([m for m in calls if m['type']=='ParticleVisualEffect' and any(x in m['signature'] for x in ('InitOnce(','ParticleVisualEffect()'))],ensure_ascii=False))
