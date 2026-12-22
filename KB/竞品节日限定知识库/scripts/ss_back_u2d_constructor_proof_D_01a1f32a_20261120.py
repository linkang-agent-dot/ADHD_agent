"""Snapshot original U2D constructors and exact ELF constants with no runtime changes."""
import json,hashlib,struct,sys,bisect
from pathlib import Path
sys.path.insert(0,'D:/gamelab_cache/tools/python-libs')
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
D=Path('D:/CompetitorRender/SSBack_01a1f32a_20261120/U2D14');D.mkdir(exist_ok=True);out=D/'原构造与常量证据.json';assert not out.exists();B=Path('D:/gamelab_cache/State_of_Survival/source_trace_20261117');E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120');rd=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();methods=rd(B/'native/native_methods.json');addresses=[m['va'] for m in methods];dis=Cs(CS_ARCH_ARM64,CS_MODE_ARM);rows=[];constants=[]
def resolve(va):
 i=bisect.bisect_right(addresses,va)-1
 return methods[i]['type']+'::'+methods[i]['signature'] if i>=0 and va<methods[i]['va']+methods[i]['length'] else hex(va)
with (B/'libil2cpp.so').open('rb') as f:
 h=struct.unpack('<16sHHIQQQIHHHHHH',f.read(64));assert h[0][:4]==b'\x7fELF';f.seek(h[5]);segments=[struct.unpack('<IIQQQQQQ',f.read(h[9])) for _ in range(h[10])]
 for m in methods:
  if m['type'] not in ['U2DWidgetMesh','U2DSpriteMesh','U2DTextMesh','U2DAlphaGroup'] or (m['type']+'()') not in m['signature']:continue
  f.seek(m['offset']);raw=f.read(m['length']);lines=[]
  for ins in dis.disasm(raw,m['va']):
   extra=''
   if ins.mnemonic in ['bl','b'] and ins.op_str.startswith('#0x'):extra=' ; '+resolve(int(ins.op_str[1:],16))
   lines.append(f'{ins.address:x}: {ins.mnemonic} {ins.op_str}{extra}')
  rows.append(dict(method=m,original_code_sha256=hashlib.sha256(raw).hexdigest(),disassembly=lines))
 for base,delta,count,meaning in [(0x1e36000,0x648,8,'TextAnchor4/HorizontalWrap1'),(0x1e8b000,0x460,16,'OutlineColor/ShadowColor=(0,0,0,1)'),(0x1e36000,0xf20,8,'ShadowOffset=(1,-1)')]:
  va=base+delta;segment=next(s for s in segments if s[0]==1 and s[3]<=va<s[3]+s[5]);f.seek(segment[2]+va-segment[3]);raw=f.read(count);constants.append(dict(va=va,bytes=raw.hex(),floats=struct.unpack('<'+'f'*(count//4),raw),ints=struct.unpack('<'+'i'*(count//4),raw),meaning=meaning))
proof=dict(source_library=str(B/'libil2cpp.so'),source_prior_call_proof=str(E/'原脚本证据/U2D_原调用链.json'),source_prior_call_proof_sha256=sha(E/'原脚本证据/U2D_原调用链.json'),source_index=str(B/'native/native_methods.json'),constructors=rows,constants=constants,source_fields_and_inactive_hierarchy=str(E/'U2D10/原U2D有效激活与回调范围.json'),source_fields_sha256=sha(E/'U2D10/原U2D字段与网格.json'),activation_binding_audit_sha256=sha(E/'U2D10/U2D原禁用父节点_精确动画激活审计.json'),runtime_restored=False,qualified_count=0)
out.write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8');text=D/'AlphaGroup原构造.txt';text.write_text('\n\n'.join(r['method']['signature']+'\n'+'\n'.join(r['disassembly']) for r in rows if r['method']['type']=='U2DAlphaGroup'),encoding='utf-8');print(json.dumps(dict(proof=str(out),constructors=len(rows),alpha_group=str(text)),ensure_ascii=False))
