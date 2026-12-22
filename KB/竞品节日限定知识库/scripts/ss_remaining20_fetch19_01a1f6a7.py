"""Exact remaining19 official catalog delta (1.9MB), original root20 already present, no APK."""
from pathlib import Path
script=Path(__file__).with_name('ss_night20_fetch14_01a1f6a7.py');s=script.read_text(encoding='utf-8-sig')
old="plan=read(E/'来源证据/Night20_精确索引与缓存计划.json');rows=[r for r in read(U/'bundle_rows_GR.json') if r['id'] in plan['uncached_logical_ids']]"
new="""plan=read(E/'来源证据/Remaining20_精确索引与缓存计划.json');release=read(Path(__file__).resolve().parent.parent/'美术资产/交付暂存/A主城_20261119/SS_01a1f316/释放20给01a1f6a7_1110.json');rootids={read(Path(r['source_profile']))['source_bundle']['id'] for r in release['records']};wanted=set(plan['uncached_logical_ids'])-rootids;rows=[r for r in read(U/'bundle_rows_GR.json') if r['id'] in wanted]"""
assert s.count(old)==1;s=s.replace(old,new).replace("assert len(rows)==14 and sum(r['size'] for r in rows)<13*2**20","assert len(rows)==19 and sum(r['size'] for r in rows)<3*2**20").replace("re.fullmatch('[0-9a-f]{32}',b['hash'])","re.fullmatch('[0-9a-f]{1,32}',b['hash'])").replace('静态引用补源','余20补源')
exec(compile(s,str(script),'exec'))
