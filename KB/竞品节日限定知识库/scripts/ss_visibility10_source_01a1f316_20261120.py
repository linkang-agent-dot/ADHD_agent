"""Assemble exact claimed front-half DLC and original PPtr closure, reusing previously decoded originals."""
import sys,json,os
from pathlib import Path
R=Path(__file__).resolve().parent;E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');B=E/'批量303';D=B/'前段Visibility10';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
mode=sys.argv[1]
if mode=='assemble':
 D.mkdir(exist_ok=True);raw=(B/'前段Visibility10_取源计划.json').read_bytes();p=D/'取源计划.json'
 if p.exists():assert p.read_bytes()==raw
 else:p.write_bytes(raw)
 p=R/'ss_bulk_prepare_01a1f316_20261120.py';s=p.read_text(encoding='utf-8-sig')
 for old,new in [("B=E/'批量303'","B=E/'批量303/前段Visibility10'"),("B/'原生84_取源计划.json'","B/'取源计划.json'"),("read(O/'原逻辑依赖已解包.json')['records']","read(B.parent/'Visibility2/全部原逻辑源.json')['records']")]:assert old in s;s=s.replace(old,new)
 exec(compile(s,str(p),'exec'),{'__file__':str(p),'__name__':'__main__'})
else:
 assert mode=='profile';O=D/'原根与闭包';assert not O.exists();O.mkdir();logical=read(D/'全部原逻辑源.json');byid={r['catalog']['id']:r for r in logical['records']};plan=read(D/'取源计划.json');expected={r['id']:r['night_count'] for r in read(E/'来源证据/本窗Night120_Visibility字段适用性.json')['records']};(O/'原逻辑依赖已解包.json').write_text(json.dumps(logical,ensure_ascii=False,indent=2),encoding='utf-8');(O/'十根与依赖下载计划_原生组件10.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2),encoding='utf-8');(O/'roots').mkdir()
 for r in plan['selected_roots']:os.link(Path(byid[r['bundle']['id']]['path']),O/'roots'/(r['id']+'.unity3d'))
 for name in ['ss_city_native_profile_01a1f316_20261120.py','ss_city_object_closure_01a1f316_20261120.py']:
  p=R/name;s=p.read_text(encoding='utf-8-sig');assert s.count("O=E/'官方DLC_0554'")==1;s=s.replace("O=E/'官方DLC_0554'",'O='+repr(O).replace('WindowsPath','Path'))
  if 'native_profile' in name:
   assert "assert not counts['MonoBehaviour']" in s;s=s.replace("assert not counts['MonoBehaviour']","assert counts['MonoBehaviour']==expected[row['id']]")
   s=s.replace("min(s['lengthInSec'] for s in r['systems'])","min((s['lengthInSec'] for s in r['systems']),default=0)").replace("max(s['lengthInSec'] for s in r['systems'])","max((s['lengthInSec'] for s in r['systems']),default=0)")
  exec(compile(s,str(p),'exec'),{'__file__':str(p),'__name__':'__main__','expected':expected})
