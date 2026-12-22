"""Static references to the observed YooAssetProcedure type-info slot; no execution."""
import bisect
import json
import struct
from pathlib import Path
from native_inspect import segments

BASE=Path('D:/gamelab_cache/endlesssea/probe_20261116')
data=(BASE/'libil2cpp.so').read_bytes()
methods=json.loads((BASE/'native_probe/native_methods.json').read_text(encoding='utf-8'))
addresses=[r['va'] for r in methods]
target=0x4712b60
found=[]
for seg in segments(data):
    if not seg[1]&1: continue
    block=memoryview(data)[seg[2]:seg[2]+seg[5]]
    for i,(word,) in enumerate(struct.iter_unpack('<I',block[:len(block)//4*4])):
        if word&0x9f000000!=0x90000000: continue
        imm=((word>>29)&3)|(((word>>5)&0x7ffff)<<2)
        if imm&0x100000:imm-=0x200000
        address=seg[3]+i*4
        page=(address&~4095)+(imm<<12)
        if page!=target&~4095:continue
        register=word&31
        for delta in range(4,68,4):
            if i*4+delta+4>len(block):break
            next_word=struct.unpack_from('<I',block,i*4+delta)[0]
            if next_word&0xffc00000==0xf9400000 and (next_word>>5)&31==register and ((next_word>>10)&4095)*8==target&4095:
                pos=bisect.bisect_right(addresses,address)-1
                owner=methods[pos] if pos>=0 and address<methods[pos]['va']+methods[pos]['length'] else None
                found.append({'adrp_va':hex(address),'load_va':hex(address+delta),'method':owner})
                break
out=BASE/'native_probe/key_global_xrefs.json'
out.write_text(json.dumps({'target':hex(target),'references':found,
    'limitation':'ADRP+LDR static references include reads; does not establish field assignments'},ensure_ascii=False,indent=2),encoding='utf-8')
unique={(r['method']['type'],r['method']['signature']) for r in found if r['method']}
print(json.dumps({'references':len(found),'methods':sorted(unique),'output':str(out)},ensure_ascii=False))
