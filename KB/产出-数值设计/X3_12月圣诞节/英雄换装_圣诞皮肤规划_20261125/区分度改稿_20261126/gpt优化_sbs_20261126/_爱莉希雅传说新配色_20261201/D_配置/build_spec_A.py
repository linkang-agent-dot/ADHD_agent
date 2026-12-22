# -*- coding: utf-8 -*-
"""由 A 的 payload/ 生成俱乐部入库清单 spec_A.json（9 支 sbs + 1 张遮罩；按文件名约定加载，不注册 DK）。
.meta 模板 = 原皮 RoleF1040_104006 同名件。同时打印需要加进稀疏检出的路径。"""
import json, io, os

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.abspath(os.path.join(HERE, '..', 'A_俱乐部', 'payload'))
V = 'client/Assets/Res/Video/HeroClubVideo/'
M = 'client/Assets/Res/UI/Spirits/Club/images/mask/'
ACTIONS = ['idle', 'greet', 'reject', 'touch_head_low', 'touch_head_high', 'touch_hand_low', 'touch_hand_high', 'touch_body_low', 'touch_body_high']
spec, sparse = [], []
for a in ACTIONS:
    fn = f'RoleF1040_104010_{a}_sbs.mp4'
    spec.append({'src': os.path.join(A, fn).replace(os.sep, '/'), 'dst': V + fn, 'dk': None, 'ns': None,
                 'meta_tmpl': V + f'RoleF1040_104006_{a}_sbs.mp4.meta'})
spec.append({'src': os.path.join(A, 'RoleF1040_104010_mask.png').replace(os.sep, '/'), 'dst': M + 'RoleF1040_104010_mask.png', 'dk': None, 'ns': None,
             'meta_tmpl': M + 'RoleF1040_104006_mask.png.meta'})
assert sorted(os.listdir(A)) == sorted(os.path.basename(s['dst']) for s in spec), os.listdir(A)
for s in spec:
    sparse += ['/' + s['meta_tmpl'], '/' + s['dst'], '/' + s['dst'] + '.meta']
json.dump(spec, io.open(os.path.join(HERE, 'spec_A.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
io.open(os.path.join(HERE, 'sparse_A.txt'), 'w', encoding='utf-8', newline='\n').write('\n'.join(sparse) + '\n')
print(len(spec))
