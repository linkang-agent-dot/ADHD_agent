"""Find ARM64 NightElement TypeInfo references, including actual IsRuntimeLoad writers."""
import json,struct,sys
from pathlib import Path
sys.path.insert(0,'D:/gamelab_cache/tools/python-libs')
import numpy as np
source=Path(__file__).with_name('ss_city_native_cdn_01a1f316_20261120.py');code=source.read_text(encoding='utf-8-sig');prefix=code[:code.index('selected=[r for r in methods')];old="E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120/来源证据')";assert prefix.count(old)==1;prefix=prefix.replace(old,"E=Path('E:/CompetitorRender/SS_01a1f6a7_20261120/来源证据')");exec(compile(prefix,str(source),'exec'))
# Verified NightElement::OnEnable at 0x72c42cc resolves this TypeInfo relocation.
typeinfo=0xc121860;slots={target for target,addend in relocations.items() if addend==typeinfo};assert 0xbcfb3d0 in slots
pages={s&~0xfff for s in slots};results=[]
for seg in segs:
    if not seg[1]&1:continue
    offset,va,size=seg[2],seg[3],seg[5]
    for start in range(0,size-size%4,4*1024*1024):
        count=min(4*1024*1024,size-size%4-start)//4
        words=np.frombuffer(d,dtype='<u4',count=count,offset=offset+start)
        idx=np.flatnonzero((words&0x9f000000)==0x90000000)
        op=words[idx].astype(np.int64);imm=((op>>29)&3)|(((op>>5)&0x7ffff)<<2);imm=np.where(imm&(1<<20),imm-(1<<21),imm)
        pcs=va+start+idx*4;dest=(pcs&~0xfff)+(imm<<12)
        good=np.isin(dest,list(pages))
        for local,page in zip(idx[good],dest[good]):
            pc=int(va+start+int(local)*4);word=int(words[local]);base=word&31
            for k in range(1,10):
                pos=offset+start+int(local)*4+4*k
                if pos+4>len(d):break
                nextword=struct.unpack_from('<I',d,pos)[0]
                if nextword&0xffc00000!=0xf9400000 or (nextword>>5)&31!=base:continue
                target=int(page)+((nextword>>10)&0xfff)*8
                if target not in slots:continue
                results.append({'adrp_va':hex(pc),'slot':hex(target),'ldr_va':hex(pc+k*4),'typeinfo_register':nextword&31,'method':resolve(pc)})
            
out=E/'Night_IsRuntimeLoad_TypeInfo交叉引用.json';out.write_text(json.dumps({'typeinfo':hex(typeinfo),'slots':[hex(s) for s in sorted(slots)],'references':results,'source_binary':str(B/'libil2cpp.so'),'source_mutated':False},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'slots':len(slots),'references':len(results),'methods':sorted({r['method'] for r in results}),'out':str(out)},ensure_ascii=False,indent=2))
