# -*- coding: utf-8 -*-
"""把 task_icon_candidates.json 里每个候选 png（dev_festival，LFS 解出）缩到 96px 内嵌，写 task_icon_cand_imgs.json 供网页用。
用法：python fetch_icon_candidates.py [ref=origin/dev_festival]
"""
import base64
import io
import json
import os
import subprocess
import sys

from PIL import Image

REPO = r'C:\x3-project'
REF = sys.argv[1] if len(sys.argv) > 1 else 'origin/dev_festival'
HERE = os.path.dirname(os.path.abspath(__file__))


def png_bytes(path):
    ptr = subprocess.run(['git', '-C', REPO, 'show', f'{REF}:{path}'], capture_output=True).stdout
    if ptr.startswith(b'version https://git-lfs'):
        return subprocess.run(['git', '-C', REPO, 'lfs', 'smudge', path], input=ptr, capture_output=True).stdout
    return ptr


def main():
    cand = json.load(io.open(os.path.join(HERE, 'task_icon_candidates.json'), encoding='utf-8'))
    out = {}
    sys.path.insert(0, HERE)
    import gen_task_icon_lib as g
    extra = [{'png': p} for p in g.chosen().values()]
    cand = dict(cand, _chosen=extra)
    for task, lst in cand.items():
        for c in lst:
            p = c['png']
            if p in out:
                continue
            try:
                im = Image.open(io.BytesIO(png_bytes(p))).convert('RGBA')
            except Exception as e:  # noqa: BLE001
                print('读图失败', p, e)
                continue
            w, h = im.size
            im.thumbnail((96, 96))
            buf = io.BytesIO()
            im.save(buf, 'PNG', optimize=True)
            out[p] = {'b64': base64.b64encode(buf.getvalue()).decode('ascii'), 'src_size': f'{w}×{h}'}
    io.open(os.path.join(HERE, 'task_icon_cand_imgs.json'), 'w', encoding='utf-8').write(json.dumps(out, ensure_ascii=False))
    print('图', len(out))


if __name__ == '__main__':
    main()
