"""One review entry and contact sheet; never duplicate or auto-approve existing media."""
import hashlib,json
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parent.parent
STAGE=ROOT/'美术资产/交付暂存/A主城_20261119'
sources=[STAGE/p/'manifest.json' for p in ['LastWar10011_原Default与特效周期','LastWar10013_原Default与特效周期','LastWar原Simple_6配置3外观_宽取景','LastWar原World特效_2346_待审']]
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
records=[];appearances=[]
for source in sources:
    m=read(source)
    assert all(r['qualified'] for r in m['records']),source
    for record in m['records']:
        record['source_manifest']=str(source);records.append(record)
    for appearance in m['appearances']:
        appearance['source_manifest']=str(source);appearances.append(appearance)
assert len(records)==10 and len({r['id'] for r in records})==10 and len(appearances)==7
out=STAGE/'LastWar_第二批10配置7外观';assert not out.exists();out.mkdir();(out/'逐款JSON').mkdir()
grid=Image.new('RGB',(1600,760),'#f5f5f5');draw=ImageDraw.Draw(grid);font=ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc',17)
for i,record in enumerate(records):
    source=Path(record['source_manifest']);mid=source.parent/'原证据'/record['appearance_id']/'中帧.png'
    im=Image.open(mid).convert('RGB');im.thumbnail((300,300));x=(i%5)*320;y=(i//5)*380
    grid.paste(im,(x+(320-im.width)//2,y+65));draw.text((x+8,y+5),record['id']+' '+record['name'],font=font,fill='#111111')
    draw.text((x+8,y+29),'原根 '+record['appearance_id']+(' / 已批' if record['ready_for_gallery'] else ' / 待批'),font=font,fill='#444444')
    (out/'逐款JSON'/(record['id']+'.json')).write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf-8')
contact=ROOT/'美术资产/审查接触表/20261119/A主城_01a1f32a/LW第二批10配置7外观.png';grid.save(contact)
manifest={'game':'Last War','scope':'front172 only; native original Default, original effect controller/class and native PS; neutral original-pass host, not game-client recording',
 'configuration_count':10,'appearance_count':7,'previously_approved_ids':['10011'],'new_pending_configuration_count':9,'new_pending_appearance_count':6,
 'records':records,'appearances':appearances,'source_manifests':[str(p) for p in sources],'contact_sheet':str(contact),
 'max_cover_bytes':max(r['cover']['bytes'] for r in records),'max_cover_ms':max(r['cover']['duration_ms'] for r in records),'leader_verdict':'pending','ready_for_gallery':False,
 'blocked_outside_batch':[{'id':'16013','reason':'Original Default clip did not bind; kept native failure receipt'}, {'id':'10019','reason':'Required original material missing on Eff_fuhuojie_Common_dadan; do not remove effect to pass'}],
 'notes':'10011 already leader-approved23:25; no double count. Other nine configs await batch approval. Long native intervals keep full GIF/MP4/PNG.15001/2 original9999s particle streams retained; no strict random particle phase return asserted.'}
assert manifest['max_cover_bytes']<=3*1024**2 and manifest['max_cover_ms']<=6000
(out/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'manifest':str(out/'manifest.json'),'contact':str(contact),'configs':10,'appearances':7,'max_cover_bytes':manifest['max_cover_bytes']},ensure_ascii=False))
