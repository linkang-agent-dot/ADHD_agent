"""Inspect original light-data deserialization and sound lifecycle; no runtime change."""
from pathlib import Path
p=Path(__file__).with_name('ss_back_native_methods_01a1f32a_20261120.py');s=p.read_text(encoding='utf-8');start=s.index('selected=[m for m in methods');end=s.index(';dis=Cs',start);s=s[:start]+"selected=[m for m in methods if m['type'] in ('UniversalAdditionalLightData','PlaySoundHelper')]"+s[end:];s=s.replace('Night与排序_原ARM64.txt','附加灯与声音_原ARM64.txt').replace('Night与排序_原调用链.json','附加灯与声音_原调用链.json');exec(compile(s,str(p),'exec'))
