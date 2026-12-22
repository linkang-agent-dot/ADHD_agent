"""Read selected managed method bodies without loading/executing the assembly.

dncil reader API: https://github.com/mandiant/dncil/blob/main/scripts/print_cil_from_bytes.py
"""
import argparse,bisect,json,re,struct,sys
from pathlib import Path
ap=argparse.ArgumentParser(__doc__)
ap.add_argument('assembly',type=Path)
ap.add_argument('--deps',type=Path,required=True)
ap.add_argument('--cil-deps',type=Path,required=True)
ap.add_argument('--type',action='append',default=[])
ap.add_argument('--methods',help='Exact method-name regex')
ap.add_argument('--caller-of',action='append',default=[],help='Find direct call/callvirt callers of exact Type::Method')
ap.add_argument('--field-writer-of',action='append',default=[],help='Find stfld/stsfld writers of exact Type::Field')
ap.add_argument('--string-token',action='append',default=[],type=lambda x:int(x,0),help='Decode only an explicitly selected static 0x70 user-string token')
ap.add_argument('--out',type=Path,required=True)
args=ap.parse_args()
assert args.string_token or args.caller_of or args.field_writer_of or (args.type and args.methods),'Choose exact methods, references or string tokens'
sys.path[:0]=[str(args.deps),str(args.cil_deps)]
import dnfile
from dncil.cil.body.reader import read_method_body_from_bytes
from dncil.clr.token import Token
pe=dnfile.dnPE(str(args.assembly))
tables={n:list(getattr(pe.net.mdtables,name) or []) for n,name in [(1,'TypeRef'),(2,'TypeDef'),(4,'Field'),(6,'MethodDef'),(10,'MemberRef'),(43,'MethodSpec')]}
owners={}
for t in tables[2]:
    for x in list(t.MethodList)+list(t.FieldList):owners[id(x.row)]=str(t.TypeName)
def resolve(value):
    if not isinstance(value,Token):return value if isinstance(value,(int,float,str,list,type(None))) else str(value)
    if value.table==112:return str(value) # no user-string heap values dumped
    rows=tables.get(value.table,[])
    if not 0<value.rid<=len(rows):return str(value)
    row=rows[value.rid-1]
    name=str(getattr(row,'Name',getattr(row,'TypeName',value)))
    owner=owners.get(id(row))
    if value.table==10:
        parent=row.Class.row
        owner=str(getattr(parent,'TypeName',''))
    return (owner+'::' if owner else '')+name
callers=set()
if args.caller_of or args.field_writer_of:
    token_ops={0x06000000+n:{'call','callvirt'} for n,row in enumerate(tables[6],1) if owners.get(id(row),'')+'::'+str(row.Name) in args.caller_of}
    token_ops.update({0x04000000+n:{'stfld','stsfld'} for n,row in enumerate(tables[4],1) if owners.get(id(row),'')+'::'+str(row.Name) in args.field_writer_of})
    assert token_ops,'Requested target method/field absent'
    by_rva={}
    for row in tables[6]:
        if row.Rva:by_rva.setdefault(row.Rva,[]).append(row)
    rvas=sorted(by_rva);candidates=set();blob=args.assembly.read_bytes()
    opcodes={'call':b'\x28','callvirt':b'\x6f','stfld':b'\x7d','stsfld':b'\x80'}
    for token,ops in token_ops.items():
        for opcode in [opcodes[op] for op in ops]:
            needle=opcode+struct.pack('<I',token);pos=blob.find(needle)
            while pos>=0:
                section=next((s for s in pe.sections if s.PointerToRawData<=pos<s.PointerToRawData+s.SizeOfRawData),None)
                if section:
                    rva=section.VirtualAddress+pos-section.PointerToRawData
                    index=bisect.bisect_right(rvas,rva)-1
                    if index>=0:candidates.add(rvas[index])
                pos=blob.find(needle,pos+1)
    for rva in candidates:
        body=read_method_body_from_bytes(pe.get_data(rva,65536))
        if any(isinstance(i.operand,Token) and i.mnemonic in token_ops.get(i.operand.value,set()) for i in body.instructions):
            callers.update(id(row) for row in by_rva[rva])
results=[]
for t in tables[2]:
    for x in t.MethodList:
        method=x.row;name=str(method.Name)
        explicit=str(t.TypeName) in args.type and args.methods and re.fullmatch(args.methods,name)
        if not (explicit or id(method) in callers) or not method.Rva:continue
        body=read_method_body_from_bytes(pe.get_data(method.Rva,65536))
        results.append({'type':str(t.TypeName),'method':name,'rva':method.Rva,'code_size':body.code_size,'instructions':[{'offset':i.offset,'op':i.mnemonic,'operand':resolve(i.operand)} for i in body.instructions]})
args.out.parent.mkdir(parents=True,exist_ok=True)
assert not args.out.exists(),'Refusing to overwrite previous IL evidence'
strings={}
for token in args.string_token:
    assert token>>24==112,'Only explicit user-string tokens accepted'
    value=pe.net.user_strings.get(token&0xFFFFFF)
    assert value is not None
    strings[hex(token)]=str(value)
args.out.write_bytes((json.dumps({'assembly':str(args.assembly),'scope':'Static method bodies; no game execution or runtime state proof','methods':results,'selected_static_strings':strings},ensure_ascii=False,indent=2)+'\n').encode('utf-8'))
print(json.dumps({'methods':len(results),'instructions':sum(len(x['instructions']) for x in results),'out':str(args.out)},ensure_ascii=False))
