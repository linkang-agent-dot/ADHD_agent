"""Offline method catalog/IL using inspected gamelab ECMA readers; never executes PE code."""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

ap=argparse.ArgumentParser(__doc__)
ap.add_argument('--source',type=Path,required=True)
ap.add_argument('--tools',type=Path,required=True)
ap.add_argument('--match',required=True)
ap.add_argument('--method',default='(?!)')
ap.add_argument('--out',type=Path,required=True)
args=ap.parse_args()
assert args.source.is_file() and args.tools.is_dir()
assert args.out.resolve().is_relative_to(Path('D:/gamelab_cache').resolve())
for name in ['dotnet_meta.py','ecma.py','il.py','il_text.py']:
    assert (args.tools/name).is_file()
sys.path.insert(0,str(args.tools))
import il_text
reader=il_text.IL(str(args.source))
types=[]
for t in reader.tds:
    if not re.search(args.match,t['ns']+'.'+t['name'],re.I):continue
    methods=[]
    for index in t['methods']:
        row=reader.M[index-1]; name=reader.a.str(row[3])
        record={'name':name,'token':hex(0x06000000|index),'rva':hex(row[0])}
        if re.search(args.method,name,re.I):
            body=reader.a.body(index)
            record['body_sha256']=hashlib.sha256(body).hexdigest()
            # Keep source IL bytes for independent disassembler review; text is a minimal reader.
            record['body_hex']=body.hex()
            candidates=reader.method(t['name'],name)
            record['il_candidates']=candidates
        methods.append(record)
    types.append({'namespace':t['ns'],'name':t['name'],'type_token':hex(0x02000000|t['idx']),'methods':methods})
result={'source':str(args.source),'source_sha256':hashlib.sha256(args.source.read_bytes()).hexdigest(),
        'reader_sources':{n:hashlib.sha256((args.tools/n).read_bytes()).hexdigest() for n in ['dotnet_meta.py','ecma.py','il.py','il_text.py']},
        'types':types,'limitations':['minimal IL reader uses raw opXX labels for some opcodes; body bytes retained',
        'il_candidates selected by short class/method name and can include overloads; exact token/body identify selected method',
        'metadata/IL only, no PE execution or current server behavior proof; build/table binding checked separately']}
args.out.parent.mkdir(parents=True,exist_ok=True)
args.out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'types':len(types),'catalog':[{k:t[k] for k in ['namespace','name']}|{'methods':[m['name'] for m in t['methods']][:36]} for t in types[:18]],'out':str(args.out)},ensure_ascii=False))
