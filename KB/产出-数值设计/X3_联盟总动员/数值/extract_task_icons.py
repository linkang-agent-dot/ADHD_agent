# -*- coding: utf-8 -*-
"""公会远航赛 任务板图标：从 UIActvGuildRegattaBoard.prefab 的隐藏 IconLib 取每个子节点的 sprite（guid → png），
连同代码 TASK_ICONS（TaskType → 子节点名）一起输出 task_icons.json（png 以 base64 内嵌，给 build_task_overview 用）。
用法：python extract_task_icons.py [ref=origin/dev_festival]
"""
import base64
import io
import json
import os
import re
import subprocess
import sys

REPO = r'C:\x3-project'
REF = sys.argv[1] if len(sys.argv) > 1 else 'origin/dev_festival'
HERE = os.path.dirname(os.path.abspath(__file__))
PREFAB = 'client/Assets/Res/UI/Prefab/ActvGuildRegatta/UIActvGuildRegattaBoard.prefab'
CODE = 'client/Assets/Scripts/UI/ActvGuildRegatta/UIActvGuildRegattaBoard.cs'


def show(path):
    return subprocess.run(['git', '-C', REPO, 'show', f'{REF}:{path}'], capture_output=True).stdout

ITEM_DK = {'55100': 'DK_icon_global_ship_wood', '55101': 'DK_icon_global_ship_alloy', '1002': 'DK_icon_global_gem', '7001': 'DK_icon_item_drawcard',
           '7002': 'DK_icon_item_drawcard_1', '19003': 'DK_icon_Skill_Book_1_3', '1022': 'DK_icon_remember_flower', '1008': 'DK_icon_item_exp',
           '1142': 'DK_img_item_SirenExp', '4800001': 'DK_icon_item_siren_equip_exp', '1001': 'DK_icon_global_gold', '51001': 'DK_Img_Hero_Token_1'}  # Item.DK_Icon


def dk_png(dk):
    files = subprocess.run(['git', '-C', REPO, 'grep', '-l', f'key: {dk}$', REF, '--', 'client/Assets/Res/Config/DisplayKey/Path_*.asset'], capture_output=True).stdout.decode('utf-8').split()
    for f in files:
        t = show(f.split(':', 1)[1]).decode('utf-8')
        m = re.search(r'key: ' + re.escape(dk) + r'\r?\n\s*objPath: (\S+)', t)
        if m:
            return 'client/' + m.group(1)
    return None


def png_b64(png):
    ptr = show(png)
    data = subprocess.run(['git', '-C', REPO, 'lfs', 'smudge', png], input=ptr, capture_output=True).stdout if ptr.startswith(b'version https://git-lfs') else ptr
    return base64.b64encode(data).decode('ascii'), len(data)


def main():
    code = show(CODE).decode('utf-8')
    block = code[code.index('TASK_ICONS = new()'):]
    block = block[:block.index('};')]
    mapping = {int(k): v for k, v in re.findall(r'\[(\d+)\]\s*=\s*"(\w+)"', block)}
    y = show(PREFAB).decode('utf-8')
    docs = {}
    for m in re.finditer(r'--- !u!(\d+) &(-?\d+)[^\n]*\n(.*?)(?=\n--- !u!|\Z)', y, re.S):
        docs[m.group(2)] = (m.group(1), m.group(3))
    go_name = {fid: re.search(r'm_Name: (.*)', body).group(1).strip() for fid, (t, body) in docs.items() if t == '1'}
    # IconLib 的 RectTransform → 子 Transform → 子 GameObject
    lib_go = next(fid for fid, n in go_name.items() if n == 'IconLib')
    lib_tr = next(fid for fid, (t, body) in docs.items() if t == '224' and re.search(rf'm_GameObject: {{fileID: {lib_go}}}', body))
    kids = re.findall(r'- {fileID: (-?\d+)}', docs[lib_tr][1].split('m_Children:')[1].split('m_Father')[0])
    sprite_of = {}
    for k in kids:
        g = re.search(r'm_GameObject: {fileID: (-?\d+)}', docs[k][1]).group(1)
        name = go_name[g]
        for fid, (t, body) in docs.items():
            if t == '114' and re.search(rf'm_GameObject: {{fileID: {g}}}', body):
                sm = re.search(r'm_Sprite: {fileID: -?\d+, guid: (\w+)', body)
                if sm:
                    sprite_of[name] = sm.group(1)
    # guid → png 路径（git grep .meta）
    out = {'ref': REF, 'mapping': mapping, 'icons': {}}
    for name, guid in sprite_of.items():
        hit = subprocess.run(['git', '-C', REPO, 'grep', '-l', f'guid: {guid}', REF, '--', 'client/Assets/Res/UI/*.meta'], capture_output=True).stdout.decode('utf-8').strip().splitlines()
        if not hit:
            out['icons'][name] = {'guid': guid, 'path': None}
            continue
        meta = hit[0].split(':', 1)[1]
        png = meta[:-5]
        ptr = show(png)
        data = subprocess.run(['git', '-C', REPO, 'lfs', 'smudge', png], input=ptr, capture_output=True).stdout if ptr.startswith(b'version https://git-lfs') else ptr
        out['icons'][name] = {'guid': guid, 'path': png, 'b64': base64.b64encode(data).decode('ascii'), 'bytes': len(data)}
    out['items'] = {}
    for iid, dk in ITEM_DK.items():
        png = dk_png(dk)
        if png:
            b, n = png_b64(png)
            out['items'][iid] = {'dk': dk, 'path': png, 'b64': b, 'bytes': n}
            print('item', iid, png, n)
    io.open(os.path.join(HERE, 'task_icons.json'), 'w', encoding='utf-8').write(json.dumps(out, ensure_ascii=False))
    for n, v in out['icons'].items():
        print(n, v.get('path'), v.get('bytes'))
    print('mapping', len(mapping), 'icons', len(out['icons']))


if __name__ == '__main__':
    main()
