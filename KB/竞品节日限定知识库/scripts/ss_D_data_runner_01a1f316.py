"""Run proven per-job SS tools with new data on D; original E artifacts are read-only."""
import argparse,sys,json,shutil
from pathlib import Path
ap=argparse.ArgumentParser();ap.add_argument('tool',choices=['submit','encode_stage','collect','register','review','note','publish']);a,rest=ap.parse_known_args();assert '--python39' not in rest
R=Path(__file__).resolve().parent;old='E:/CompetitorRender/SSCity_01a1f316_20261120';new='D:/CompetitorRender/SSCity_01a1f316_20261120';DATA=Path(new);DATA.mkdir(parents=True,exist_ok=True)
if a.tool in ['submit','encode_stage']:assert shutil.disk_usage('D:/').free>=5*2**30
mapping={'submit':'ss_visibility_submit_01a1f316_20261120.py','encode_stage':'ss_bulk_encode_stage_01a1f316_20261120.py','collect':'ss_bulk_collect_01a1f316_20261120.py','register':'ss_register_encode_01a1f316_20261120.py','review':'ss_bulk_review_images_01a1f316_20261120.py','note':'ss_bulk_visual_note_01a1f316_20261120.py','publish':'ss_visibility_publish_01a1f316_20261120.py'}
p=R/mapping[a.tool];code=p.read_text(encoding='utf-8-sig');code=code.replace(old,new)
if a.tool=='submit':
 compatibility=Path(old)/'设备兼容性.json'
 if not (DATA/'设备兼容性.json').exists():shutil.copyfile(compatibility,DATA/'设备兼容性.json')
 anchor="s=p.read_text(encoding='utf-8-sig');";assert code.count(anchor)==1;code=code.replace(anchor,anchor+'s=s.replace('+repr(old)+','+repr(new)+');')
elif a.tool=='encode_stage':
 anchor="code=src.read_text(encoding='utf-8-sig');";assert code.count(anchor)==1
 patch='code=code.replace('+repr(old)+','+repr(new)+');'
 patch+='code=code.replace('+repr("shutil.copytree(E/'编码依赖_cp310',dest/'wheels')")+','+repr("shutil.copytree(Path('"+old+"')/'编码依赖_cp310',dest/'wheels')")+');'
 code=code.replace(anchor,anchor+patch)
elif a.tool=='publish':
 anchor="s=p.read_text(encoding='utf-8-sig')";assert code.count(anchor)==1;code=code.replace(anchor,anchor+';s=s.replace('+repr(old)+','+repr(new)+')')
sys.argv=[str(p),*rest];exec(compile(code,str(p),'exec'),{'__file__':str(p),'__name__':'__main__'})
if a.tool=='submit':
 group=rest[rest.index('--group')+1];f=R.parent/'美术资产/交付暂存/A主城_20261119/SS_01a1f316/批量原生作业.json';reg=json.loads(f.read_text(encoding='utf-8-sig'));reg['jobs'][group]['data_root']=new;f.write_text(json.dumps(reg,ensure_ascii=False,indent=2),encoding='utf-8')
