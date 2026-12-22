"""Disable pixel pre-fit for a fresh diagnostic request only; cycle gates stay unchanged."""
import argparse,hashlib,json,shutil
from pathlib import Path
ap=argparse.ArgumentParser();ap.add_argument('--input',type=Path,required=True);ap.add_argument('--id',required=True);args=ap.parse_args()
assert args.input.resolve().is_relative_to(Path('E:/CompetitorRender/LWFront_01a1f32a_20261119/原AWM输入').resolve())
p=args.input/'requests'/(args.id+'-diagnostic.json');backup=p.with_name(args.id+'-diagnostic_before_unfitted.json');assert not backup.exists()
raw=p.read_bytes();d=json.loads(raw);assert not d['capture'] and d['fitVisiblePixels']
shutil.copyfile(p,backup);d['fitVisiblePixels']=False;p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
proof={'id':args.id,'diagnostic_only':True,'change':'fitVisiblePixels true -> false in diagnostic only; source assets/clock and cycle request unchanged','before_sha256':hashlib.sha256(raw).hexdigest(),'after_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'qualified':False,'ready_for_gallery':False}
(args.input/'unfitted_diagnostic_variant.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(proof))
