"""Reuse the approved SS encoder, bounded to1..10 exact assigned roots per immutable job."""
import argparse,json,sys
from pathlib import Path
R=Path(__file__).resolve().parent.parent;E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
ap=argparse.ArgumentParser();ap.add_argument('--source-input',required=True);ap.add_argument('--source-job',required=True);ap.add_argument('--revision',required=True);ap.add_argument('--allow-running-source',action='store_true');ap.add_argument('--python39',action='store_true');ap.add_argument('--only-ids');a=ap.parse_args();source_ids=[r['id'] for r in read(E/'原生输入'/a.source_input/'batch.json')['runs']];ids=a.only_ids.split(',') if a.only_ids else source_ids;assert 1<=len(ids)<=10 and len(set(ids))==len(ids) and set(ids)<=set(source_ids) and set(ids)<=set(read(A/'批量303_范围与进度.json')['ids'])
if a.only_ids:
 index=sys.argv.index('--only-ids');del sys.argv[index:index+2]
from ss_scope_guard_01a1f316_20261120 import validate_ids
validate_ids(ids)
src=R/'scripts/ss_city_stage_encode_01a1f316_20261120.py';code=src.read_text(encoding='utf-8-sig');old='assert len(metadata)==10';assert old in code;code=code.replace(old,'assert len(metadata)==len(ids)')
if a.python39:
 assert (E/'编码依赖_cp39').is_dir();code=code.replace("E/'编码依赖_cp310'","E/'编码依赖_cp39'");sys.argv.remove('--python39')
sys.argv[0]=str(src);exec(compile(code,str(src),'exec'),{'__file__':str(src),'__name__':'__main__'})
dest=E/'导出输入'/a.revision;worker=dest/'encode.py';code=worker.read_text(encoding='utf-8-sig');old="assert len(batch['runs'])==10";assert old in code;code=code.replace(old,"assert 1<=len(batch['runs'])<=10").replace('10*225',"len(batch['runs'])*225").replace('10*270',"len(batch['runs'])*270");worker.write_text(code,encoding='utf-8')
if a.only_ids:
 batch=read(dest/'batch.json');batch['runs']=[r for r in batch['runs'] if r['id'] in ids];assert [r['id'] for r in batch['runs']]==ids;(dest/'batch.json').write_text(json.dumps(batch,ensure_ascii=False,indent=2),encoding='utf-8');meta=read(dest/'metadata.json');(dest/'metadata.json').write_text(json.dumps({sid:meta[sid] for sid in ids},ensure_ascii=False,indent=2),encoding='utf-8')
print('ENCODER_BOUNDED_TO_EXACT_IDS',','.join(ids))
