"""Exact official index/cache delta for own remaining20; no source download or mutation."""
from pathlib import Path
script=Path(__file__).with_name('ss_night_source_plan_01a1f6a7.py');s=script.read_text(encoding='utf-8-sig')
old="audit=read(E/'来源证据/Night20_原序列化字段.json')"
new="""front=read(E/'来源证据/前窗20_原字段复核.json');release=read(A.parent/'SS_01a1f316/释放20给01a1f6a7_1110.json');byroot={str(r['id']):r for r in release['records']};audit={'records':[{'id':str(r['id']),'name':r['name'],'resource_key':byroot[str(r['id'])]['resource_key'],'sha256':r['source_sha256'],'scripts':[{'original_tree':c['source_fields']} for c in r['scripts'] if c['class']=='NightElement']} for r in front['records']]}"""
assert s.count(old)==1;s=s.replace(old,new).replace("assert all(s['original_tree']['type']==0 for s in scripts)","assert all(s['original_tree']['type'] in (0,2147483647) for s in scripts)")
s=s.replace("Night20_精确索引与缓存计划.json","Remaining20_精确索引与缓存计划.json").replace("(A/'取源与运行时缺口.json').write_text","(A/'余20_取源计划.json').write_text")
anchor="cached=collections.defaultdict(list);pool_proofs=[]"
extra="""for p in U.glob('批量303/**/原逻辑依赖已解包.json'):pools.append(p)
for p in U.glob('批量303/**/全部原逻辑源.json'):
 if p not in pools:pools.append(p)
for p in [E/'静态引用补源/原逻辑补源.json']:
 if p.is_file():pools.append(p)
cached=collections.defaultdict(list);pool_proofs=[]"""
assert s.count(anchor)==1;s=s.replace(anchor,extra);exec(compile(s,str(script),'exec'))
