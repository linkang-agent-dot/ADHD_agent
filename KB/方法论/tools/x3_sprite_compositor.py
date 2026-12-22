"""Offline screenshot mockups using verified Unity prefab sprites.

Reads an audit from unity_prefab_style_audit, resolves current sprite GUIDs,
retains 9-slice borders, records every source/use. Never opens Unity or writes Assets.
"""
from pathlib import Path
import hashlib
import json
import re
from PIL import Image, ImageChops, ImageDraw, ImageFont, ImageOps


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def nine_slice(im, size, border):
    w, h = map(lambda x: max(1, round(x)), size)
    l, b, r, t = map(round, border)
    if not any(border):
        return im.resize((w, h), Image.Resampling.LANCZOS)
    sw, sh = im.size
    factor = min(1, w / max(1, l + r), h / max(1, t + b))
    dl, db, dr, dt = [round(v * factor) for v in (l, b, r, t)]
    sx, sy = [0, l, sw-r, sw], [0, t, sh-b, sh]
    dx, dy = [0, dl, w-dr, w], [0, dt, h-db, h]
    out = Image.new('RGBA', (w, h))
    for x in range(3):
        for y in range(3):
            ww, hh = dx[x+1]-dx[x], dy[y+1]-dy[y]
            if ww > 0 and hh > 0 and sx[x+1] > sx[x] and sy[y+1] > sy[y]:
                part = im.crop((sx[x], sy[y], sx[x+1], sy[y+1])).resize((ww,hh), Image.Resampling.LANCZOS)
                out.alpha_composite(part, (dx[x],dy[y]))
    return out


class AssetLibrary:
    def __init__(self, audit, project, out):
        self.rows = json.loads(Path(audit).read_text(encoding='utf-8-sig'))
        self.project = Path(project)
        self.out = Path(out)
        self.out.mkdir(parents=True, exist_ok=True)
        self.aliases, self.uses = {}, []
        self.guid_map = {}
        saved = self.out/'sprite-sources.json'
        if saved.is_file():
            for item in json.loads(saved.read_text(encoding='utf-8')):
                self.guid_map[item['guid']] = Path(item['path'])
        self.indexed = False

    def index(self):
        if self.indexed:
            return
        # Only UI asset metadata; code and unrelated Assets are not searched.
        for folder in ('Spirits', 'NewSprite', 'Sprite', 'Atlas', 'ActvAC'):
            root = self.project / 'Assets/Res/UI' / folder
            if not root.is_dir():
                continue
            for meta in root.rglob('*.meta'):
                asset = Path(str(meta)[:-5])
                if asset.suffix.lower() not in ('.png','.jpg','.jpeg') or not asset.is_file():
                    continue
                with meta.open(encoding='utf-8-sig') as f:
                    head = f.read(180)
                m = re.search(r'^guid: ([0-9a-f]{32})', head, re.M)
                if m:
                    self.guid_map[m.group(1)] = asset
        self.indexed = True

    def register(self, alias, prefab, suffix):
        row = next(r for r in self.rows if Path(r['path']).stem == prefab)
        hits = [n for n in row['nodes'] if n['path'].endswith(suffix)]
        if len(hits) != 1:
            raise ValueError((prefab,suffix,'node hits',len(hits)))
        node = hits[0]
        comps = [c for c in node['components'] if 'guid:' in c.get('m_Sprite','')]
        if len(comps) != 1:
            raise ValueError((prefab,suffix,'sprite hits',len(comps)))
        comp = comps[0]
        guid = re.search(r'guid: ([0-9a-f]{32})', comp['m_Sprite']).group(1)
        path = None
        for key in ('current_sprite_path','sprite_path_hint'):
            hint = comp.get(key)
            if hint:
                candidate = Path(hint) if Path(hint).is_absolute() else self.project / hint
                meta = Path(str(candidate)+'.meta')
                if candidate.is_file() and meta.is_file() and f'guid: {guid}' in meta.read_text(encoding='utf-8-sig')[:180]:
                    path = candidate
                    break
        if path is None:
            cached = self.guid_map.get(guid)
            if cached is not None:
                meta = Path(str(cached)+'.meta')
                if cached.is_file() and meta.is_file() and f'guid: {guid}' in meta.read_text(encoding='utf-8-sig')[:180]:
                    path = cached
        if path is None:
            self.index()
            path = self.guid_map.get(guid)
        if path is None:
            raise FileNotFoundError(f'Current sprite GUID unresolved: {alias} {guid}')
        meta = Path(str(path)+'.meta')
        raw = meta.read_text(encoding='utf-8-sig')
        match = re.search(r'spriteBorder: \{x: ([\d.]+), y: ([\d.]+), z: ([\d.]+), w: ([\d.]+)\}',raw)
        im = Image.open(path).convert('RGBA')
        self.aliases[alias] = {'alias':alias,'prefab':row['path'],'node':node['path'],
                               'prefab_sha256':digest(row['path']),'guid':guid,'path':str(path),
                               'asset_sha256':digest(path),'meta_sha256':digest(meta),'size':list(im.size),
                               'border':list(map(float,match.groups())) if match else [0,0,0,0],
                               'image_type':comp.get('m_Type'), 'color':comp.get('m_Color')}
        return alias

    def image(self, alias):
        return Image.open(self.aliases[alias]['path']).convert('RGBA')

    def register_dk(self, alias, key, registry, folders):
        """Resolve a runtime DisplayKey, retaining registry -> GUID -> texture evidence."""
        registry=Path(registry)
        raw=registry.read_text(encoding='utf-8-sig')
        match=re.search(r'- key: '+re.escape(key)+r'\s.*?guid: ([a-f0-9]{32})',raw,re.S)
        if not match:raise ValueError('Missing DK '+key)
        guid=match.group(1)
        for folder in folders:
            for meta in Path(folder).glob('*.png.meta'):
                content=meta.read_text(encoding='utf-8-sig')
                if f'guid: {guid}' not in content[:180]:continue
                asset=Path(str(meta)[:-5])
                border=re.search(r'spriteBorder: \{x: ([\d.]+), y: ([\d.]+), z: ([\d.]+), w: ([\d.]+)\}',content)
                self.aliases[alias]={'alias':alias,'prefab':'runtime ItemUnitView.SetFrameSprite','node':key,
                    'registry':str(registry),'registry_sha256':digest(registry),'guid':guid,'path':str(asset),
                    'asset_sha256':digest(asset),'meta_sha256':digest(meta),'size':list(Image.open(asset).size),
                    'border':list(map(float,border.groups())) if border else [0,0,0,0]}
                return alias
        raise FileNotFoundError('Unresolved DK '+key+' '+guid)

    def sprite(self, canvas, alias, box, fit='slice', page=''):
        x,y,w,h = map(round,box)
        im = self.image(alias)
        if fit == 'contain':
            im = ImageOps.contain(im,(w,h),Image.Resampling.LANCZOS)
            x += (w-im.width)//2; y += (h-im.height)//2
        elif fit == 'slice':
            im = nine_slice(im,(w,h),self.aliases[alias]['border'])
        else:
            im = im.resize((w,h),Image.Resampling.LANCZOS)
        canvas.alpha_composite(im,(x,y))
        self.uses.append({'page':page,'alias':alias,'box':list(box),'fit':fit})

    def save(self):
        (self.out/'sprite-sources.json').write_text(json.dumps(list(self.aliases.values()),ensure_ascii=False,indent=2),encoding='utf-8')
        (self.out/'sprite-uses.json').write_text(json.dumps(self.uses,ensure_ascii=False,indent=2),encoding='utf-8')

    def contact(self):
        tiles=[]
        for alias,a in self.aliases.items():
            tile=Image.new('RGB',(260,235),'#333b43')
            im=self.image(alias);im.thumbnail((244,177),Image.Resampling.LANCZOS)
            tile.paste(im,((260-im.width)//2,6),im)
            d=ImageDraw.Draw(tile);d.text((8,185),alias,fill='white',font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',18))
            d.text((8,210),str(a['size'])+' '+str(a['border']),fill='white')
            tiles.append(tile)
        out=Image.new('RGB',(260*5,235*((len(tiles)+4)//5)),'#333b43')
        for i,t in enumerate(tiles):out.paste(t,((i%5)*260,(i//5)*235))
        out.save(self.out/'sprite-contact.jpg',quality=94)


def text(canvas, xy, value, size=32, fill='#593d24', anchor='la', width=None, stroke=0):
    # Current project CJK glyph fallback, no generated lettering or baked-in new text.
    fontpath='C:/Windows/Fonts/msyhbd.ttc'
    face=ImageFont.truetype(fontpath,size)
    draw=ImageDraw.Draw(canvas)
    if width:
        while draw.textlength(value,font=face)>width and size>20:
            size-=1;face=ImageFont.truetype(fontpath,size)
    draw.text(xy,value,font=face,fill=fill,anchor=anchor,stroke_width=stroke,stroke_fill='#2d1b13')
