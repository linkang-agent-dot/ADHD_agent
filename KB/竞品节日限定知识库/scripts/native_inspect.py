"""Static ARM64 inspection of a Cpp2IL attributeinjector export.

Uses Address.Offset as file offset and independently maps ELF PT_LOAD virtual addresses.
No native code or game DLL is executed. Unknown calls remain numeric.
"""
import argparse
import bisect
import json
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0,'D:/gamelab_cache/tools/python-libs')
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM

def segments(data):
    assert data[:5] == b'\x7fELF\x02' and data[5] == 1
    off = struct.unpack_from('<Q',data,32)[0]
    size,count = struct.unpack_from('<HH',data,54)
    return [row for i in range(count) if (row:=struct.unpack_from('<IIQQQQQQ',data,off+i*size))[0] == 1]

def index_methods(root,segs):
    result = []
    pattern = re.compile(r'\[Address\(RVA = "(0x[0-9A-Fa-f]+)", Offset = "(0x[0-9A-Fa-f]+)", Length = "(0x[0-9A-Fa-f]+)"\)\]\s*(?:\[[^\n]*\]\s*)*([^\n]+)')
    for path in root.rglob('*.cs'):
        text = path.read_text(encoding='utf-8-sig')
        for match in pattern.finditer(text):
            offset = int(match[2],16); length = int(match[3],16)
            seg = next((s for s in segs if s[2] <= offset < s[2]+s[5]),None)
            if seg is None: continue
            result.append({'offset':offset,'va':seg[3]+offset-seg[2],'length':length,
                'source':str(path),'type':path.stem,'signature':match[4].strip()})
    return sorted(result,key=lambda r:r['va'])

def main():
    ap = argparse.ArgumentParser(__doc__)
    ap.add_argument('--binary',type=Path,required=True)
    ap.add_argument('--schema-root',type=Path,required=True)
    ap.add_argument('--out-dir',type=Path,required=True)
    ap.add_argument('--type',required=True)
    ap.add_argument('--method',default='')
    ap.add_argument('--callers',action='store_true')
    args = ap.parse_args()
    assert args.out_dir.resolve().is_relative_to(Path('D:/gamelab_cache').resolve())
    args.out_dir.mkdir(exist_ok=True,parents=True)
    data = args.binary.read_bytes(); segs = segments(data)
    cache = args.out_dir/'native_methods.json'
    if cache.exists(): methods=json.loads(cache.read_text(encoding='utf-8'))
    else:
        methods=index_methods(args.schema_root,segs)
        cache.write_text(json.dumps(methods,ensure_ascii=False),encoding='utf-8')
    addresses=[r['va'] for r in methods]
    def resolve(va):
        pos=bisect.bisect_right(addresses,va)-1
        if pos>=0 and methods[pos]['va']<=va<methods[pos]['va']+methods[pos]['length']:
            r=methods[pos]
            return r['type']+'::'+r['signature']+' +'+hex(va-r['va'])
        return hex(va)
    selected=[r for r in methods if r['type']==args.type and args.method in r['signature']]
    dis=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    lines=[]
    for row in selected:
        lines.append(json.dumps(row,ensure_ascii=False))
        if args.callers:
            target=row['va']
            for seg in segs:
                if not seg[1]&1: continue
                block=memoryview(data)[seg[2]:seg[2]+seg[5]]
                for i,(word,) in enumerate(struct.iter_unpack('<I',block[:len(block)//4*4])):
                    if word&0xfc000000!=0x94000000: continue
                    imm=word&0x3ffffff
                    if imm&0x2000000: imm-=0x4000000
                    address=seg[3]+i*4
                    if address+imm*4==target: lines.append('CALLER '+hex(address)+' '+resolve(address))
        else:
            for instruction in dis.disasm(data[row['offset']:row['offset']+row['length']],row['va']):
                extra=''
                if instruction.mnemonic in ('bl','b') and instruction.op_str.startswith('#0x'):
                    extra=' ; '+resolve(int(instruction.op_str[1:],16))
                lines.append(f'{instruction.address:x}: {instruction.mnemonic} {instruction.op_str}{extra}')
    output=args.out_dir/(args.type+'_'+re.sub(r'[^A-Za-z0-9_]','_',args.method)+('_callers' if args.callers else '')+'.txt')
    output.write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(json.dumps({'methods_indexed':len(methods),'selected':len(selected),'output':str(output),'lines':len(lines)},ensure_ascii=False))
    print('\n'.join(lines[:110]))

if __name__=='__main__':main()
