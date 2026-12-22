"""Parse Lua 5.4 prototypes for static inspection. Never loads or executes Lua.

Reference: https://www.lua.org/source/5.4/lundump.c.html and lopcodes.h.html.
Supports this archive's extra 03 byte after the magic, recorded in output.
"""
import argparse
import json
import struct
from pathlib import Path

OPS = ('MOVE LOADI LOADF LOADK LOADKX LOADFALSE LFALSESKIP LOADTRUE LOADNIL GETUPVAL '
       'SETUPVAL GETTABUP GETTABLE GETI GETFIELD SETTABUP SETTABLE SETI SETFIELD NEWTABLE '
       'SELF ADDI ADDK SUBK MULK MODK POWK DIVK IDIVK BANDK BORK BXORK SHRI SHLI ADD SUB '
       'MUL MOD POW DIV IDIV BAND BOR BXOR SHL SHR MMBIN MMBINI MMBINK UNM BNOT NOT LEN '
       'CONCAT CLOSE TBC JMP EQ LT LE EQK EQI LTI LEI GTI GEI TEST TESTSET CALL TAILCALL '
       'RETURN RETURN0 RETURN1 FORLOOP FORPREP TFORPREP TFORCALL TFORLOOP SETLIST CLOSURE '
       'VARARG VARARGPREP EXTRAARG').split()

class Reader:
    def __init__(self, data):
        self.extra = data.startswith(b'\x1bLua\x03\x54')
        self.b = data[:4]+data[5:] if self.extra else data
        self.i = 0
        assert self.take(12) == b'\x1bLua\x54\x00\x19\x93\r\n\x1a\n'
        assert self.take(3) == bytes([4,8,8])
        assert struct.unpack('<q',self.take(8))[0] == 0x5678
        assert struct.unpack('<d',self.take(8))[0] == 370.5
        self.main_upvalues = self.byte()

    def take(self,n):
        assert 0 <= n <= len(self.b)-self.i
        b=self.b[self.i:self.i+n]; self.i+=n; return b

    def byte(self): return self.take(1)[0]

    def var(self):
        x=0
        for _ in range(10):
            c=self.byte(); x=(x<<7)|(c&127)
            if c&128:return x
        raise ValueError('oversized integer')

    def string(self):
        n=self.var()
        return self.take(n-1).decode('utf-8','surrogateescape') if n else None

    def proto(self,parent=None,depth=0):
        assert depth < 80
        source=self.string() or parent
        p={'source':source,'first':self.var(),'last':self.var(),
           'params':self.byte(),'vararg':self.byte(),'stack':self.byte()}
        n=self.var(); assert n<1000000
        p['code']=list(struct.unpack('<'+str(n)+'I',self.take(n*4)))
        constants=[]
        for _ in range(self.var()):
            t=self.byte()
            if t==0: v=None
            elif t in (1,17):v=t==17
            elif t==3:v=struct.unpack('<q',self.take(8))[0]
            elif t==19:v=struct.unpack('<d',self.take(8))[0]
            elif t in (4,20):v=self.string()
            else:raise ValueError('unknown constant '+str(t))
            constants.append(v)
        p['constants']=constants
        p['upvalues']=[list(self.take(3)) for _ in range(self.var())]
        p['children']=[self.proto(source,depth+1) for _ in range(self.var())]
        delta=list(struct.unpack('<'+str(n)+'b',self.take(n))) if (n:=self.var()) else []
        absolute={self.var():self.var() for _ in range(self.var())}
        p['locals']=[{'name':self.string(),'start':self.var(),'end':self.var()} for _ in range(self.var())]
        n=self.var()
        p['upvalue_names']=[self.string() for _ in range(len(p['upvalues']) if n else 0)]
        line=p['first']; lines=[]
        for pc,d in enumerate(delta):
            line=absolute[pc] if d==-128 else line+d
            lines.append(line)
        p['lines']=lines
        return p

def listing(p,label='0'):
    out=[f"function {label} <{p['source']}:{p['first']},{p['last']}> params={p['params']} upvalues={p['upvalue_names']}"]
    K=p['constants']
    for pc,w in enumerate(p['code']):
        op=w&127; assert op<len(OPS)
        name=OPS[op];a=w>>7&255;b=w>>16&255;c=w>>24&255;k=w>>15&1;bx=w>>15
        refs=[]
        if name=='LOADK':refs=[bx]
        elif name in ('GETTABUP','GETFIELD'):refs=[c]
        elif name in ('SETTABUP','SETFIELD'):refs=[b]+([c] if k else [])
        elif name in ('SETTABLE','SELF') and k:refs=[c]
        elif name=='EQK':refs=[b]
        elif name.endswith('K') and name not in ('LOADKX','MMBINK'):refs=[c]
        detail=' '.join('K'+str(i)+'='+repr(K[i]) for i in refs)
        if name=='CLOSURE':detail='child='+label+'.'+str(bx)
        line=p['lines'][pc] if p['lines'] else '?'
        out.append(f'{pc+1:4} [{line}] {name:11} A={a} B={b} C={c} k={k} Bx={bx} {detail}')
    for i,child in enumerate(p['children']):out.extend(listing(child,label+'.'+str(i)))
    return out

def main():
    ap=argparse.ArgumentParser(__doc__);ap.add_argument('source',type=Path);ap.add_argument('--out',type=Path,required=True)
    args=ap.parse_args();r=Reader(args.source.read_bytes());p=r.proto()
    assert r.i==len(r.b),'unparsed trailing bytes'
    args.out.write_text('\n'.join(listing(p))+'\n',encoding='utf-8',errors='backslashreplace')
    args.out.with_suffix('.json').write_text(json.dumps({'extra_03_removed':r.extra,'prototype':p},ensure_ascii=True,indent=2),encoding='utf-8')
    print(json.dumps({'source':str(args.source),'out':str(args.out),'parsed_bytes':r.i,'top_children':len(p['children'])}))

if __name__=='__main__':main()
