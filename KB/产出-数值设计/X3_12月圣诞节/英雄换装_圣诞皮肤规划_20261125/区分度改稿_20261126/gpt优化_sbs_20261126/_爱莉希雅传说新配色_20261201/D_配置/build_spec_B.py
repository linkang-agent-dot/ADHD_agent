# -*- coding: utf-8 -*-
"""由 B 的 renamed/manifest.json 生成入库清单 spec_B.json（喂给返场目录的 place_and_register_dk.py）。"""
import json, io, os

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.abspath(os.path.join(HERE, '..', 'B_2D与UI', 'renamed'))
m = json.load(io.open(os.path.join(B, 'manifest.json'), encoding='utf-8'))
R = 'client/Assets/Res/'
TM = {  # DK -> (DK 库分类, .meta 模板 = 现役同槽位件)
    'DK_Img_C_H_40_Skin10': ('Role', R + 'UI/Spirits/Role/Character Portraits/Img_C_H_40_Skin06.png.meta'),
    'DK_Role_F_40_Skin10': ('Role', R + 'UI/Spirits/Role/FullLength/Role_F_40_Skin06.png.meta'),
    'DK_Role_C_40_Skin10': ('Role', R + 'UI/Spirits/Role/HeroCard/Role_C_40_Skin06.png.meta'),
    'DK_video_elysia_skin10_entrance_sbs': ('Video', R + 'Video/VideoRes/HeroSkin/elysia_skin06_entrance_sbs.mp4.meta'),
    'DK_video_skin_pack_elysia_icesilver': ('Video', R + 'Video/BlackGoldSkinPack/HoneyBlackGold_DressingAndCheer.mp4.meta'),
    'DK_img_skin_pack_elysia_icesilver_cover': ('Other', R + 'UI/Spirits/BlackGoldSkinPack/HoneyBlackGold_Cover.png.meta'),
}
spec = []
for it in m['items']:
    ns, t = TM[it['dk']]
    spec.append({'src': os.path.join(B, it['repo_path']).replace(os.sep, '/'), 'dst': it['repo_path'], 'dk': it['dk'], 'ns': ns,
                 'meta_tmpl': t, 'dk_free': 'skin_pack' in it['dk']})
json.dump(spec, io.open(os.path.join(HERE, 'spec_B.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(spec))
