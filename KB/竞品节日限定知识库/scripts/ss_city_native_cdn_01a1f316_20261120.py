"""Read-only ARM64/source literals for SS official resource URL construction; all new evidence on E."""
import sys,json,struct,bisect,hashlib
from pathlib import Path
sys.path.insert(0,'D:/gamelab_cache/tools/python-libs')
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
from native_inspect import segments
B=Path('D:/gamelab_cache/State_of_Survival/source_trace_20261117');E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120/来源证据');E.mkdir(parents=True,exist_ok=True)
d=(B/'libil2cpp.so').read_bytes();segs=segments(d);md=(B/'global-metadata.dat').read_bytes();off,n,do,dn=struct.unpack_from('<4I',md,8)
literals=[]
for i in range(n//8):
 length,index=struct.unpack_from('<II',md,off+i*8);assert index+length<=dn
 literals.append(md[do+index:do+index+length].decode('utf-8','replace'))
methods=json.loads((B/'native/native_methods.json').read_text(encoding='utf-8'));addresses=[r['va'] for r in methods]
shoff=struct.unpack_from('<Q',d,40)[0];shsize,shcount=struct.unpack_from('<HH',d,58);relocations={}
for i in range(shcount):
 section=struct.unpack_from('<IIQQQQIIQQ',d,shoff+i*shsize)
 if section[1]!=4:continue
 for pos in range(section[4],section[4]+section[5],24):
  target,info,addend=struct.unpack_from('<QQq',d,pos)
  if info&0xffffffff==1027:relocations[target]=addend
def resolve(va):
 pos=bisect.bisect_right(addresses,va)-1
 if pos>=0 and va<methods[pos]['va']+methods[pos]['length']:
  r=methods[pos];return r['type']+'::'+r['signature']
 return hex(va)
def literal_slot(va):
 seg=next((s for s in segs if s[3]<=va< s[3]+s[5]-8),None)
 if not seg:return ''
 value=struct.unpack_from('<Q',d,seg[2]+va-seg[3])[0]
 pointer=relocations.get(va)
 if pointer:
  target=next((s for s in segs if s[3]<=pointer<s[3]+s[5]-8),None)
  if target:value=struct.unpack_from('<Q',d,target[2]+pointer-target[3])[0]
 candidates=[];index=(value&0x1ffffffe)>>1
 if value>>29==5 and value&1 and index<len(literals) and len(literals[index])<250:candidates.append((index,literals[index]))
 return ' slot='+hex(va)+(' relocated='+hex(pointer) if pointer else '')+' raw='+hex(value)+(' literal_candidates='+json.dumps(candidates,ensure_ascii=False) if candidates else '')
selected=[r for r in methods if (r['type']=='AssetPathUtils' and any(k in r['signature'] for k in ('GetRemoteBundleUrl(','GetRemoteBundleListFilePath(','GetPlatformPath(','GetBundlePath(','GetLocalRelatedBundlePath('))) or (r['type']=='AssetBundleSynchro' and any(k in r['signature'] for k in ('GetRemoteBundleUrl(','SyncAssetBundlesEx(','SyncAssetPacks(')))]
dis=Cs(CS_ARCH_ARM64,CS_MODE_ARM);dis.detail=True;lines=[]
for r in selected:
 lines.append(json.dumps(r,ensure_ascii=False));regs={}
 for ins in dis.disasm(d[r['offset']:r['offset']+r['length']],r['va']):
  extra=''
  if ins.mnemonic in ('bl','b') and ins.op_str.startswith('#0x'):extra=' ; '+resolve(int(ins.op_str[1:],16))
  operands=ins.operands
  if ins.mnemonic=='adrp' and len(operands)==2:regs[operands[0].reg]=operands[1].imm
  elif ins.mnemonic=='add' and len(operands)==3 and operands[1].reg in regs and operands[2].type==2:regs[operands[0].reg]=regs[operands[1].reg]+operands[2].imm;extra+=literal_slot(regs[operands[0].reg])
  elif ins.mnemonic=='ldr' and len(operands)==2:
   if operands[1].type==3 and operands[1].mem.base in regs:extra+=literal_slot(regs[operands[1].mem.base]+operands[1].mem.disp)
   regs.pop(operands[0].reg,None)
  elif ins.mnemonic=='mov' and operands:regs.pop(operands[0].reg,None)
  if ins.mnemonic=='bl':regs.clear()
  lines.append(f'{ins.address:x}: {ins.mnemonic} {ins.op_str}{extra}')
path=E/'AssetPathUtils_原URL拼接.txt';path.write_text('\n'.join(lines),encoding='utf-8')
proof=[{'index':i,'text':s} for i,s in enumerate(literals) if len(s)<300 and ('ss-global-cdn' in s or any(k in s for k in ('bundle_list_{','bundle_assets_{','bundle_dependences_{','GameAssets/AssetBundle2/')))]
(E/'原元数据资源URL字面量.json').write_text(json.dumps({'source':str(B/'global-metadata.dat'),'sha256':hashlib.sha256(md).hexdigest(),'records':proof},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'selected_methods':len(selected),'evidence':str(path),'lines':len(lines)},ensure_ascii=False))
print('\n'.join(line for line in lines if 'literal_candidates=' in line or 'String::' in line or 'get_' in line)[:6500])
