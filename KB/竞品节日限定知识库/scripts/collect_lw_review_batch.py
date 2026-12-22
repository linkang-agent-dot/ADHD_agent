"""Consolidate one ten-config review batch without copying media or approving candidates."""
import argparse,json
from datetime import datetime
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageSequence
from contact_fonts import contact_font
ap=argparse.ArgumentParser();ap.add_argument('--name',required=True);ap.add_argument('--manifests',nargs='+',required=True);ap.add_argument('--ids',nargs='+');ap.add_argument('--cover-preview',action='store_true');ap.add_argument('--preview-plan',type=Path);ap.add_argument('--reframe-only',action='store_true');ap.add_argument('--partial-review',action='store_true',help='Submit an honestly labelled final partial batch without claiming ten items or a reframe.');args=ap.parse_args()
ROOT=Path(__file__).resolve().parent.parent;STAGE=ROOT/'美术资产/交付暂存/A主城_20261119'
assert '/' not in args.name and '\\' not in args.name
records=[];appearances=[];sources=[]
wanted=set(args.ids) if args.ids else None
for name in args.manifests:
    p=(STAGE/name/'manifest.json').resolve();assert p.is_relative_to(STAGE.resolve())
    m=json.loads(p.read_text(encoding='utf-8-sig'));sources.append(str(p))
    selected_appearances=set()
    for row in m['records']:
        if wanted is not None and row['id'] not in wanted:continue
        assert row['qualified'] and not row['ready_for_gallery'],'Only new self-reviewed candidates'
        records.append({**row,'source_manifest':str(p)})
        selected_appearances.add(row['appearance_id'])
    for row in m['appearances']:
        if row['id'] in selected_appearances:appearances.append({**row,'source_manifest':str(p)})
assert len({r['id'] for r in records})==len(records)
if args.reframe_only:assert 0<len(records)<=10 and all(r.get('postprocess_only_reframe') and r.get('previous_leader_rejection') for r in records)
elif args.partial_review:assert 0<len(records)<10
else:assert len(records)==10
if wanted is not None:assert wanted=={r['id'] for r in records}
assert len({r['id'] for r in appearances})==len(appearances)
preview_offsets={}
if args.preview_plan:
    assert args.cover_preview and args.preview_plan.resolve().is_relative_to(STAGE.resolve())
    preview_offsets=json.loads(args.preview_plan.read_text(encoding='utf-8-sig'))['offsets_seconds']
    assert set(preview_offsets)=={r['id'] for r in records}
out=STAGE/args.name;assert not out.exists();(out/'逐款JSON').mkdir(parents=True)
grid=Image.new('RGB',(320*min(5,len(records)),380*((len(records)+4)//5)),'#f5f5f5');draw=ImageDraw.Draw(grid);font=ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc',17);korean=ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf',17)
for i,row in enumerate(records):
    p=Path(row['source_manifest']).parent/'原证据'/row['appearance_id']/'中帧.png'
    if args.cover_preview:
        target_ms=1000*preview_offsets.get(row['id'],row['cover']['duration_ms']/2000)
        assert 0<=target_ms<row['cover']['duration_ms']
        with Image.open(row['cover']['path']) as gif:
            elapsed=0
            for frame in ImageSequence.Iterator(gif):
                im=frame.convert('RGB').copy();elapsed+=frame.info.get('duration',0)
                if elapsed>target_ms:break
    else:im=Image.open(p).convert('RGB')
    im.thumbnail((300,300));x=i%5*320;y=i//5*380
    grid.paste(im,(x+(320-im.width)//2,y+65));title=row['id']+' '+row['name'];titlefont=contact_font(title,17)
    while draw.textbbox((0,0),title,font=titlefont)[2]>304 and len(title)>8:title=title[:-2]+'…'
    draw.text((x+8,y+5),title,font=titlefont,fill='#111111')
    draw.text((x+8,y+30),'原资源 / 高光封面待批' if args.cover_preview else '原资源 / 待批',font=font,fill='#444444')
    if row.get('manual_original_state_display'):
        note=row['display_mode_label'];assert note=='原片段手动触发展示·非地图默认自动循环'
        draw.text((x+8,y+48),note,font=contact_font(note,12),fill='#444444')
    (out/'逐款JSON'/(row['id']+'.json')).write_text(json.dumps(row,ensure_ascii=False,indent=2),encoding='utf-8')
contact=ROOT/'美术资产/审查接触表'/datetime.now().strftime('%Y%m%d')/'A主城_01a1f32a'/(args.name+'.png');contact.parent.mkdir(parents=True,exist_ok=True);grid.save(contact)
m={'game':'Last War','scope':'front172 only; original resource neutral-pass preview, not game-client full-environment equivalence','configuration_count':len(records),'appearance_count':len(appearances),'records':records,'appearances':appearances,'source_manifests':sources,'contact_sheet':str(contact),'leader_verdict':'pending','ready_for_gallery':False,
   'max_cover_bytes':max(r['cover']['bytes'] for r in records),'max_cover_ms':max(r['cover']['duration_ms'] for r in records),'notes':'Long native intervals retain full GIF/MP4/PNG. Some folded/transformed states are small; per-item visual warnings remain. No strict random-particle phase return asserted.'}
assert m['max_cover_bytes']<=3*1024**2 and m['max_cover_ms']<=6000
if args.preview_plan:m.update(contact_snapshot_plan=str(args.preview_plan),contact_snapshot_nominal_seconds=preview_offsets)
if args.partial_review:m.update(partial_review_batch=True,partial_batch_note='Fewer than ten actually qualified candidates; unresolved roots remain separate and are not counted.')
(out/'manifest.json').write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'manifest':str(out/'manifest.json'),'contact':str(contact),'configurations':len(records),'appearances':len(appearances),'max_cover_bytes':m['max_cover_bytes']},ensure_ascii=False))
