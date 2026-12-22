"""Bounded read-only Lua disassembly browser; source lines are original Lua lines."""
import argparse
import json
import re
from pathlib import Path

ap=argparse.ArgumentParser(__doc__)
ap.add_argument('file',type=Path)
ap.add_argument('--source-line',type=int)
ap.add_argument('--limit',type=int,default=90)
args=ap.parse_args()
lines=args.file.read_text(encoding='utf-8-sig').splitlines()
if args.source_line is None:
    aliases=[]
    for line in lines:
        child=re.match(r'^function <[^>]+:(\d+),(\d+)>',line)
        if child and int(child[1])>0:break
        m=re.search(r'^  \[\d+\] L(\d+) SETTABLE R\d+\[K"([^"]+)"\] = R',line)
        if m:aliases.append({'source_line':int(m[1]),'name':m[2]})
        native=re.search(r'^\s*\d+\s+\[(\d+)\]\s+SETFIELD\s+.*; "([^"]+)"',line)
        if native:aliases.append({'source_line':int(native[1]),'name':native[2]})
    print(json.dumps({'file':str(args.file),'top_level_aliases':aliases},ensure_ascii=False))
else:
    headers=[]
    for i,line in enumerate(lines):
        m=re.match(r'^(\s*)(?:function|main) <@?.*:(\d+),(\d+)>',line)
        if m:headers.append((i,len(m[1]),int(m[2]),int(m[3])))
    candidates=[r for r in headers if r[2]<=args.source_line<=r[3] and r[2]>0]
    if not candidates:raise SystemExit('No function covers that original source line')
    start,indent,first,last=min(candidates,key=lambda r:r[3]-r[2])
    end=next((r[0] for r in headers if r[0]>start and r[1]<=indent),len(lines))
    print(json.dumps({'file':str(args.file),'disassembly_line':start+1,'source_range':[first,last],'function_lines':end-start},ensure_ascii=False))
    print('\n'.join(lines[start:min(end,start+args.limit)]))
