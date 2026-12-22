"""Reuse the verified PPtr resolver for remaining20; only cached sources, own new evidence, no render."""
import json
from pathlib import Path
script=Path(__file__).with_name('ss_night20_object_closure_01a1f6a7.py');code=script.read_text(encoding='utf-8-sig')
old="audit=read(E/'来源证据/Night20_原序列化字段.json');pools="
new="""front=read(E/'来源证据/前窗20_原字段复核.json');release=read(Path(__file__).resolve().parent.parent/'美术资产/交付暂存/A主城_20261119/SS_01a1f316/释放20给01a1f6a7_1110.json');byroot={str(r['id']):r for r in release['records']};audit={'records':[{'id':str(r['id']),'resource_key':byroot[str(r['id'])]['resource_key'],'source_path':r['source_bundle'],'sha256':r['source_sha256'],'scripts':[{'original_tree':s['source_fields']} for s in r['scripts'] if s['class']=='NightElement']} for r in front['records']]};assert len(audit['records'])==20;pools="""
assert code.count(old)==1;code=code.replace(old,new)
pool_anchor='bycab={};byid={}'
pool_extension="""# Reuse current front-window verified source receipts, without changing peer inputs.
for folder in ['新原生2','原脚本4','前段Visibility10','Visibility2','Shader动态待核2']:
 path=U/'批量303'/folder/'全部原逻辑源.json';assert path.is_file();pools.append(path)
for i in range(1,10):
 path=U/'批量303'/('批%03d'%i)/'原逻辑依赖已解包.json';assert path.is_file();pools.append(path)
for rel in ['批量303/新原生2/批001','批量303/原脚本4/原排序22','批量303/原脚本4/原VisualEffect3','批量303/前段Visibility10/原根与闭包','批量303/Visibility2/批001','批量303/Shader动态待核2/批001']:
 path=U/rel/'原逻辑依赖已解包.json';assert path.is_file();pools.append(path)
for rel in ['Night保留10闭包','Night字段合格5','排序2']:
 path=B/rel/'原逻辑依赖已解包.json';assert path.is_file();pools.append(path)
remaining_supplement=E/'余20补源/原逻辑补源.json'
if remaining_supplement.is_file():pools.append(remaining_supplement)
bycab={};byid={}"""
assert code.count(pool_anchor)==1;code=code.replace(pool_anchor,pool_extension)
anchor='@functools.lru_cache(maxsize=12)'
root_index='''# The original front20 standalone roots are not all in the old back20 cache lists.
for row in audit['records']:
 original=byroot[row['id']];profile=read(Path(original['source_profile']));path=Path(row['source_path']);assert sha(path)==row['sha256'];catalog=profile['source_bundle'];bid=catalog['id']
 if bid in byid:assert sha(Path(byid[bid]['path']))==row['sha256'],('Same logical ID has different bytes',bid)
 env=UnityPy.load(str(path));names={str(o.assets_file.name).lower() for o in env.objects};entry={'catalog':catalog,'path':str(path),'sha256':row['sha256'],'nodes':[{'name':n} for n in names]};byid[bid]=entry
 for name in names:
  if name.startswith('cab-') and not name.endswith(('.ress','.resource')):bycab[name]=entry
'''
assert code.count(anchor)==1;code=code.replace(anchor,root_index+anchor)
old="'settings':t.get('m_AnimationClipSettings')";assert code.count(old)==1;code=code.replace(old,old+",'original_AnimationEvents':t.get('m_Events',[])")
code=code.replace("Night20_原对象引用闭包.json","Remaining20_原对象引用闭包.json")
assert "Remaining20_原对象引用闭包.json" in code
exec(compile(code,str(script),'exec'))
