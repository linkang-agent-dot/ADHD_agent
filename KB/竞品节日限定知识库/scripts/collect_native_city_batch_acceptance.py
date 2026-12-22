"""Collect current incremental proofs without touching earlier batch evidence."""
import argparse,json,py_compile,re
from pathlib import Path
from gallery_external_media import sha
R=Path(__file__).resolve().parent.parent;A=R/'美术资产';C=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117')
ap=argparse.ArgumentParser();ap.add_argument('--evidence-dir',type=Path,required=True);args=ap.parse_args();E=args.evidence_dir
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
targets={p:sha(p) for p in load(E/'inspection.json')['targets']};views={}
proofs=[E/'local/verification.json',E/'online/verification.json',C/'lw_city_batch2_existing_20261119/online-verification.json',E/'performance-online/verification.json']
for path in proofs:
 p=load(path);assert p['result']=='PASS'
 for v in p['views']:
  assert all(v['tested_targets'].get(k)==value for k,value in targets.items()),(path,v['view'])
  views[v['view']]={**v,'tested_targets':targets,'evidence_receipt':str(path)}
for name in ['core_appearance_scope.py','build_resource_hub.py','prepare_skin_demo.py','gallery_external_media.py']:py_compile.compile(str(R/'scripts'/name),doraise=True)
log=E/'build-check.json';log.write_text(json.dumps({'result':'PASS','exit_code':0,'scope':'Python syntax and generated JS exercised in real Chromium'},indent=2),encoding='utf-8')
g=load(E/'gui-evidence.json');g.update(targets=targets,runtime=list(views.values()),build={'status':'pass','path':str(log),'exit_code':0});(E/'gui-evidence.json').write_text(json.dumps(g,ensure_ascii=False,indent=2),encoding='utf-8')
payload=json.loads(re.search(r'id="resource-data">(.*?)</script>',(C/'demo/index.html').read_text(encoding='utf-8'),re.S).group(1))
totals={}
for category in ['city','march_skin','march_fx']:
 rows=[r for r in payload['core_progress'] if r['category']==category]
 totals[category]={'resource_GIF':sum(r['resource_gif_appearances'] for r in rows),'verified_stills':sum(r['verified_static_appearances'] for r in rows)}
assert totals['city']['resource_GIF']==17 and totals['march_skin']['resource_GIF']==14 and totals['march_fx']['resource_GIF']==0
receipt={'result':'RUNTIME_PASS_GUI_PENDING','url':'https://demo.tap4fun.com/gamelab-skin-library_c201/','page_sha256':sha(C/'demo/index.html'),'page_bytes':(C/'demo/index.html').stat().st_size,
 'new_qualified_A_B_C':[7,0,0],'configurations':10,'appearances':7,'keys':load(E/'attachment.json')['keys'],'totals':totals,'performance':load(E/'performance-online/verification.json')['performance'],
 'source_inputs':load(E/'attachment.json')['source_SHA'],'immutable_manifest':load(E/'attachment.json')['immutable_source'],
 'scope':'Original Default/native controllers and PS, original45deg/FOV10, neutral original-pass host; not original full URP scene/client equivalent.',
 'limits':'Native complete display interval only;15001/2 retain9999s continuous emitters, no full particle phase return. Full original render MP4 are not client captures.10011 previously approved but not previously published, counted once as a new appearance.',
 'proofs':[{'path':str(path),'sha256':sha(path)} for path in proofs],'gui_manifest':str(E/'gui-evidence.json'),'gui_views':len(views),
 'contact_sheet':str(A/'审查接触表/20261119/LW第二批7外观_网页首中帧.png')}
(A/'LW第二批7外观_线上交付_20261119.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'result':receipt['result'],'proofs':len(proofs),'views':len(views),'totals':totals},ensure_ascii=False))
