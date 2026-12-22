"""Reuse proven source assembly/profile/interval code in an immutable, named batch directory."""
import argparse,sys,json
from pathlib import Path
ap=argparse.ArgumentParser();ap.add_argument('mode',choices=['assemble','profile','intervals']);ap.add_argument('--revision',required=True);ap.add_argument('--fetched');ap.add_argument('--allow-sorting',action='store_true');args=ap.parse_args();assert args.revision.isascii() and args.revision.replace('_','').isalnum()
R=Path(__file__).resolve().parent;folder='前段Visibility_'+args.revision
if args.mode=='intervals':
 p=R/'ss_visibility10_intervals_01a1f316_20261120.py';s=p.read_text(encoding='utf-8-sig').replace('前段Visibility10',folder)
else:
 p=R/'ss_visibility10_source_01a1f316_20261120.py';s=p.read_text(encoding='utf-8-sig').replace('前段Visibility10',folder)
 old="read(B.parent/'Visibility2/全部原逻辑源.json')['records']";assert old in s;s=s.replace(old,"read(B.parent/'前段Visibility10/全部原逻辑源.json')['records']")
 if args.allow_sorting:
  old="expected={r['id']:r['night_count'] for r in read(E/'来源证据/本窗Night120_Visibility字段适用性.json')['records']}";assert old in s;s=s.replace(old,"expected={r['id']:r['component_counts']['MonoBehaviour'] for r in read(E/'来源证据/本窗Night120_Visibility字段适用性.json')['records']}")
 sys.argv=[str(p),args.mode]+(['--fetched',args.fetched] if args.fetched else [])
exec(compile(s,str(p),'exec'),{'__file__':str(p),'__name__':'__main__'})
if args.allow_sorting and args.mode=='intervals':
 E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');A=R.parent/'美术资产/交付暂存/A主城_20261119/SS_01a1f316';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));claim={r['id']:r for r in read(A/('认领_前段Visibility_'+args.revision+'.json'))['records']};p=E/'批量303'/folder/'原区间计划.json';m=read(p)
 for r in m['records']:r.update(all_original_MonoBehaviour_count=r['Night_count'],Night_count=claim[r['id']]['night_count'],sorter_count=claim[r['id']]['sorter_count'])
 p.write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8')
