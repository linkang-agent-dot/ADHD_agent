import json
from snapshot import ROOT
j=json.loads((ROOT/'dependencies_df.json').read_text(encoding='utf-8'));parents={}
for e in j['edges']:
 for r in e['refs']:parents.setdefault(e['path'],set()).add(r['source'])
for g,refs in j['unresolved'].items():
 sources={r['source'] for r in refs};seen=set();q=sources.copy()
 while q:
  n=q.pop()
  if n in seen:continue
  seen.add(n);q|=parents.get(n,set())-seen
 print(g,'roots',sorted(seen&set(j['roots'])))
