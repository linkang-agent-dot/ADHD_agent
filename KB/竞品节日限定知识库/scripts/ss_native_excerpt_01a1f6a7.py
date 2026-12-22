"""Bounded original ARM64 excerpts with the existing verified relocation resolver; own outputs."""
import argparse,hashlib,json
from pathlib import Path
ap=argparse.ArgumentParser();ap.add_argument('--type',required=True);ap.add_argument('--contains',required=True);ap.add_argument('--out',required=True);a=ap.parse_args();assert '/' not in a.out and '\\' not in a.out
source=Path(__file__).with_name('ss_city_native_cdn_01a1f316_20261120.py');text=source.read_text(encoding='utf-8-sig');prefix=text[:text.index("selected=[r for r in methods")];old="E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120/来源证据')";assert prefix.count(old)==1;prefix=prefix.replace(old,"E=Path('E:/CompetitorRender/SS_01a1f6a7_20261120/来源证据')");exec(compile(prefix,str(source),'exec'))
selected=[r for r in methods if r['type']==a.type and a.contains in r['signature']]
assert selected
dis=Cs(CS_ARCH_ARM64,CS_MODE_ARM);dis.detail=True;lines=[];calls=[]
for r in selected:
    lines.append(json.dumps(r,ensure_ascii=False));regs={};rc=[]
    for ins in dis.disasm(d[r['offset']:r['offset']+r['length']],r['va']):
        extra='';ops=ins.operands
        if ins.mnemonic in ('bl','b') and ins.op_str.startswith('#0x'):
            called=resolve(int(ins.op_str[1:],16));extra=' ; '+called;rc.append(called)
        if ins.mnemonic=='adrp' and len(ops)==2:regs[ops[0].reg]=ops[1].imm
        elif ins.mnemonic=='add' and len(ops)==3 and ops[1].reg in regs and ops[2].type==2:regs[ops[0].reg]=regs[ops[1].reg]+ops[2].imm;extra+=literal_slot(regs[ops[0].reg])
        elif ins.mnemonic=='ldr' and len(ops)==2:
            if ops[1].type==3 and ops[1].mem.base in regs:extra+=literal_slot(regs[ops[1].mem.base]+ops[1].mem.disp)
            regs.pop(ops[0].reg,None)
        elif ins.mnemonic=='mov' and ops:regs.pop(ops[0].reg,None)
        if ins.mnemonic=='bl':regs.clear()
        lines.append(f'{ins.address:x}: {ins.mnemonic} {ins.op_str}{extra}')
    calls.append({'type':r['type'],'method':r['signature'],'va':r['va'],'calls':rc})
out=E/(a.out+'.txt');out.write_text('\n'.join(lines),encoding='utf-8');(E/(a.out+'_calls.json')).write_text(json.dumps(calls,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'methods':len(selected),'evidence':str(out),'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'calls':calls},ensure_ascii=False)[:6500])
