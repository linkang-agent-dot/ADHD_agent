"""Read-only original ARM64 cross-references to the actual NightElement TypeInfo cell."""
from pathlib import Path
import struct,json,bisect
p=Path(__file__).with_name('ss_city_native_cdn_01a1f316_20261120.py');code=p.read_text(encoding='utf-8-sig');exec(compile(code[:code.index('selected=[r for r in methods')],str(p),'exec'))
target=0xc121860;slots=sorted(slot for slot,cell in relocations.items() if cell==target);assert slots
dis=Cs(CS_ARCH_ARM64,CS_MODE_ARM);dis.detail=True;hits=[];seen=set()
for slot in slots:
 offset=slot&0xfff;assert offset%8==0;word=0xf9400000|((offset//8)<<10);needle=struct.pack('<H',word>>16);pos=0
 while True:
  pos=d.find(needle,pos)
  if pos<0:break
  at=pos-2;pos+=1
  if at<0 or at%4 or (struct.unpack_from('<I',d,at)[0]&0xfffffc00)!=word:continue
  seg=next((s for s in segs if s[0]==1 and s[1]&1 and s[2]<=at<s[2]+s[5]),None)
  if not seg:continue
  va=seg[3]+at-seg[2];start=max(seg[2],at-48);insns=list(dis.disasm(d[start:at+4],seg[3]+start-seg[2]));last=insns[-1];base=last.operands[1].mem.base;computed=None
  for ins in reversed(insns[:-1]):
   ops=ins.operands
   if ops and ops[0].type==1 and ops[0].reg==base:
    if ins.mnemonic=='adrp':computed=ops[1].imm+offset
    break
  if computed!=slot or va in seen:continue
  seen.add(va);idx=bisect.bisect_right(addresses,va)-1;owner=methods[idx] if idx>=0 and va<methods[idx]['va']+methods[idx]['length'] else None
  context=[]
  for ins in dis.disasm(d[max(seg[2],at-16):at+100],va-16):
   extra=''
   if ins.mnemonic in ('bl','b') and ins.op_str.startswith('#0x'):extra=' ; '+resolve(int(ins.op_str[1:],16))
   context.append(f'{ins.address:x}: {ins.mnemonic} {ins.op_str}{extra}')
  hits.append({'reference_va':hex(va),'GOT_slot':hex(slot),'owner':owner,'context':context})
out=E/'NightElement_TypeInfo_原生交叉引用.json';out.write_text(json.dumps({'TypeInfo_cell':hex(target),'GOT_slots':[hex(x) for x in slots],'references':hits,'scope':'Read-only native direct TypeInfo references. Absence of direct native assignment does not exclude Lua/reflection/hotpatch writes.'},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'output':str(out),'slots':len(slots),'references':len(hits),'owners':sorted(set((h['owner']['type']+'::'+h['owner']['signature']) if h['owner'] else '?' for h in hits))},ensure_ascii=False))
