"""Locate structurally bounded TextAsset Lua bytecode in plain SerializedFile data.

Does not decode encrypted object metadata, execute bytecode or infer game rules.
Every candidate retains absolute offsets and length-prefix checks.
"""
import json
import re
import struct
from collections import Counter
from pathlib import Path

BASE=Path('D:/gamelab_cache/sgmdtx/probe_20261116')
index=json.loads((BASE/'lua_ufs/ufs_index.json').read_text(encoding='utf-8'))
path=Path(index['entries'][0]['output']); data=path.read_bytes()
metadata_size,file_size,data_offset,_=struct.unpack('>IQQQ',data[20:48])
assert file_size==len(data)
assert struct.unpack('>I',data[8:12])[0]==22
magic=b'\x1bLua'
positions=[m.start() for m in re.finditer(re.escape(magic),data)]
candidates=[]
for pos in positions:
    if pos < data_offset+8: continue
    length=struct.unpack_from('<I',data,pos-4)[0]
    if length<32 or length>20_000_000 or pos+length>len(data): continue
    # Name's aligned end must be exactly the script length prefix.
    for start in range(max(data_offset,pos-264),pos-8):
        if start%4: continue
        n=struct.unpack_from('<I',data,start)[0]
        if not 1<=n<=256 or (start+4+n+3)//4*4!=pos-4: continue
        name_bytes=data[start+4:start+4+n]
        if not re.fullmatch(rb'[A-Za-z0-9_./\-]+',name_bytes): continue
        candidates.append({'name':name_bytes.decode('ascii'),'name_offset':start,
            'script_offset':pos,'script_bytes':length,'prefix_hex':data[pos:pos+24].hex()})
        break
result={'source':str(path),'metadata_bytes':metadata_size,'data_offset':data_offset,
    'lua_magic_count':len(positions),'bounded_textasset_candidates':len(candidates),
    'bytecode_versions':dict(Counter(r['prefix_hex'][8:10] for r in candidates)),
    'candidates':candidates,'limitation':'structural carving candidates; no object-table ID, no bytecode execution or business semantics'}
(BASE/'carved_lua_index.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in result.items() if k!='candidates'},ensure_ascii=False))
print(json.dumps(candidates[:12],ensure_ascii=False))
