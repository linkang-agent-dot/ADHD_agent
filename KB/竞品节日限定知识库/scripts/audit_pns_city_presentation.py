"""Export source-bound city stills and a separate dynamic queue. Never mutate the shared gallery.

The verdict concerns the ordinary, unupgraded castle skin itself. Purchased atmosphere,
shield, burning/teleport and nighttime lamp layers are separate runtime states.
"""
import csv
import hashlib
import json
import shutil
import sys
from datetime import datetime
from pathlib import Path
from collections import Counter

sys.path.insert(0, r'D:\gamelab_cache\tools\python-libs')
import UnityPy
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
CACHE = Path(r'D:\gamelab_cache\skin_catalog_8games_20261117')
BASE = CACHE / 'puzzles_and_survival'
OUT = ROOT / '美术资产/主城皮肤_批次_20261119/P&S'
OUT.mkdir(parents=True, exist_ok=True)
(OUT / '静图').mkdir(exist_ok=True)
(OUT / '接触表').mkdir(exist_ok=True)

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def source(p):
    assert p.is_file(), p
    return {'path': str(p), 'sha256': sha(p), 'bytes': p.stat().st_size}

index = ROOT / '美术资产/八款游戏皮肤索引.json'
records = [r for r in json.loads(index.read_text(encoding='utf-8'))['records']
           if r['game'] == 'P&S' and r['kind'] == '主城外观']
table = Path(records[0]['source'])
with table.open(encoding='utf-8-sig', newline='') as f:
    tables = {r['id']: r for r in csv.DictReader(f)}
lua = BASE / 'city_audit/wmcastletile.lua'
text = lua.read_text(encoding='utf-8')
assert 'params and params.mulFrame==1' in text
assert 'table.insert(spriteNames,spriteName)' in text
assert 'castleAtmosphereBaseId or 1' in text
assert 'WorldMapManager:SetMulSprites(self.BuildingBaseSprite,spriteNames)' in text
old_lua = BASE / 'march_motion/lua/worldmaptileitem.lua'
manager = BASE / 'march_motion/lua/worldmapmanager.lua'
decl = BASE / 'march_motion/lua/castleappearanceconfig.lua'
prefab = BASE / 'march_motion/source/e9c0796d171e5e240a5d75b86e0e545b.assetbundles'
raw = prefab.read_bytes()
env = UnityPy.load(raw[8:] if raw.startswith(b'UnityRawUnityFS\0') else raw)
objects = {o.path_id: o for o in env.objects}
material = objects[-6562632805628259368]
mat = material.read_typetree()
assert mat['m_Name'] == 'Sprites-Default'
assert material.assets_file.externals[mat['m_Shader']['m_FileID']-1].path == 'Resources/unity_builtin_extra'
assert mat['m_Shader']['m_PathID'] == 10753
assert not mat['m_ValidKeywords']
assert all(not t['m_Texture']['m_PathID'] and t['m_Scale']=={'x':1.0,'y':1.0} and t['m_Offset']=={'x':0.0,'y':0.0}
           for _, t in mat['m_SavedProperties']['m_TexEnvs'])
images_path = BASE / 'art_index/images.json'
images = json.loads(images_path.read_text(encoding='utf-8'))
by_name = {}
for image in images:
    if image['type'] == 'Sprite' and '/scenes/worldmap/' in image.get('container',''):
        by_name.setdefault(image['name'], []).append(image)
seq_path = ROOT / '美术资产/P&S_主城序列帧候选核查_20261119.json'
seqs = {r['record']: r for r in json.loads(seq_path.read_text(encoding='utf-8'))['rows']}
sources = [source(p) for p in [table, lua, old_lua, manager, decl, prefab, images_path]]
rows = []
for record in records:
    ident = record['skin_id'].split('-')[-1]
    t = tables[ident]
    row = {'key': record['key'], 'id': ident, 'name': record['name'], 'game':'P&S',
           'version':record['version'], 'configuration': t,
           'scope':'普通等级、日间、未装备独立主城特效的主城皮肤本体；非原客户端录像或线上生效证明。',
           'dynamic_review': {'source_table': str(table), 'source_id': ident,
                              'world_call': str(lua), 'shared_prefab': str(prefab)}}
    if not t['icon']:
        row.update(has_dynamic='未确定', gap='默认经典外观按CastleBase/城堡等级另选资源，不由空icon推静态。')
    elif int(t['mulFrame']) > 0:
        sequence = seqs.get(record['key'])
        row.update(has_dynamic='是', dynamic_evidence={
            'component':'WorldMapBaseSprite / 原世界序列帧', 'mulFrame': int(t['mulFrame']),
            'world_branch':'WMCastleTile:ChangeBuildSprite mulFrame>0 → icon_1..frameNum → SetMulSprites',
            'sequence': sequence}, gap='原序列帧包尚未完整取到；不把单图或任意帧率当动态完成。')
    else:
        assert t['gradeId'] == '0', 'Upgradable skin needs upgrade branch audit'
        row['has_dynamic'] = '否'
        row['dynamic_review'].update(has_dynamic=False, evidence=[
            'CastleSurfaceConfig.mulFrame=0 / gradeId=0，普通等级走单张lo.icon分支；旧、新地图调用一致。',
            'WMCastleTile:ChangeBuildSprite只向spriteNames放入一个spriteName；SetMulSprites直接传给ChangeSprite。',
            '共享Building为SpriteRenderer+WorldMapBaseSprite；原材质Sprites-Default指向unity_builtin_extra/10753，无动画纹理、UV偏移或动态keywords。',
            '独立castleAtmosphereBaseId不属于皮肤本体；夜间worldLamp是另一个单Sprite层。',
            '共享TweenPosition是通用迁城表现，原from=to，不视为该皮肤待机自带动态。'])
        image = record.get('preview_image')
        assert image and Path(image['path']).is_file(), record['key']
        matches = by_name.get(t['icon'], [])
        exact = [i for i in matches if i['file'] in image.get('source_url','')]
        assert len(exact)==1, (record['key'], matches)
        original = Path(image['path'])
        with Image.open(original) as im:
            assert im.size == (exact[0]['w'], exact[0]['h'])
            assert im.mode in ['RGBA','P'], (record['key'], im.mode)
            rgba = im.convert('RGBA')
            assert rgba.getchannel('A').getextrema()[0] == 0
            bbox = rgba.getchannel('A').getbbox()
        output = OUT / '静图' / f'{ident}_{record["name"]}.png'
        if output.exists():
            assert sha(output)==sha(original), output
        else:
            shutil.copyfile(original, output)
        row.update(image=str(output), image_sha256=sha(output),
                   source_image=source(original), sprite=exact[0], alpha_bbox=bbox,
                   static_preview_review={'approved':False, 'status':'待逐张接触表目视',
                   'no_image_editing':True, 'binding':'精确原世界Sprite名、container、PathID、像素尺寸及原图SHA一致。'})
    rows.append(row)

font=ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc',19)
small=ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc',16)
static=[r for r in rows if r['has_dynamic']=='否']
sheets=[]
for page in range((len(static)+11)//12):
    batch=static[page*12:(page+1)*12]
    sheet=Image.new('RGB',(1280,1150),(22,31,43));draw=ImageDraw.Draw(sheet)
    draw.text((20,10),f'P&S 主城原世界静图 / {page+1} / 共{len(static)}款（未改源图）',font=font,fill='white')
    for j,row in enumerate(batch):
        x=(j%4)*320;y=50+(j//4)*365
        draw.rectangle((x+6,y,x+314,y+352),outline=(77,91,110))
        with Image.open(row['image']) as im:
            im=im.convert('RGBA');im.thumbnail((300,300),Image.Resampling.LANCZOS)
            sheet.paste(im,(x+(320-im.width)//2,y+(305-im.height)//2),im)
        draw.text((x+12,y+307),row['id']+' '+row['name'],font=font,fill='white')
        draw.text((x+12,y+334),'单图分支 / '+row['configuration']['icon'],font=small,fill=(178,196,214))
    p=OUT/'接触表'/f'静图_{page+1:02}.png';sheet.save(p);sheets.append(str(p))
payload={'at':datetime.now().astimezone().isoformat(),'goal':'先判主城本体动态，再交可审静图和原动态GIF队列；每小时至少10款。',
         'status':'静图已导出，目视待审；动态只判定未制GIF','sources':sources,
         'stats':dict(Counter(r['has_dynamic'] for r in rows)), 'records':rows,'contact_sheets':sheets,
         'shared_gallery_modified':False,'native_device':'现成LA OnePlus被其他job占用；未抢占、未安装新包。'}
(OUT/'batch.json').write_text(json.dumps(payload,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'output':str(OUT),'stats':payload['stats'],'static_files':len(static),'contact_sheets':sheets},ensure_ascii=False))
