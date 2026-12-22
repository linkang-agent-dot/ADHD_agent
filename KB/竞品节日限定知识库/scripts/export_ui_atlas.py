"""Export original NGUI atlas and named sprite rectangles for UI research."""
import argparse
import json
import sys
from pathlib import Path


def main():
    p = argparse.ArgumentParser(__doc__)
    p.add_argument('bundle', type=Path)
    p.add_argument('--deps', type=Path, required=True)
    p.add_argument('--out-dir', type=Path, required=True)
    args = p.parse_args()
    sys.path.insert(0, str(args.deps))
    import UnityPy
    env = UnityPy.load(str(args.bundle))
    args.out_dir.mkdir(parents=True, exist_ok=True)
    sprites = []
    textures = []
    for obj in env.objects:
        if obj.type.name == 'Texture2D':
            data = obj.read()
            im = data.image
            path = args.out_dir / f'{obj.path_id}.png'
            im.save(path)
            textures.append({'path': str(path), 'size': im.size})
        elif obj.type.name == 'MonoBehaviour':
            tree = obj.read_typetree()
            if 'mSprites' in tree:
                sprites = tree['mSprites']
    if len(textures) == 1:
        from PIL import Image
        im = Image.open(textures[0]['path'])
        for s in sprites:
            name = s.get('name', '')
            if name in ['bg_fhj_01', 'img_fhj_banner_sjjs', 'btn_fhj_zadan_01', 'icon_fhj_caidanchui']:
                x, y, w, h = [s[k] for k in ['x', 'y', 'width', 'height']]
                im.crop((x, y, x+w, y+h)).save(args.out_dir / f'{name}.png')
    manifest = {'source': str(args.bundle), 'textures': textures, 'sprites': sprites,
                'scope': 'Original exported atlas/sprite pixels, not a runtime screenshot.'}
    (args.out_dir / 'atlas_manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps({'textures': textures, 'sprites': len(sprites)}))


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
