# -*- coding: utf-8 -*-
import io, json, os, re
B = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'B_UI小件')
m = json.load(io.open(os.path.join(B, 'manifest.json'), encoding='utf-8'))
SUP = {'samira': '101707', 'elysia': '104007'}
S = 'client/Assets/Res/UI/Spirits/'
def rule(dst):
    d, f = os.path.split(dst); stem, ext = os.path.splitext(f)
    if '/Role/Character Portraits/' in dst: return dst, 'DK_' + stem, 'Role', S + 'Role/Character Portraits/Img_C_H_47_Skin03.png.meta'
    if '/Role/FullLength/' in dst: return dst, 'DK_' + stem, 'Role', S + 'Role/FullLength/Role_F_47_Skin03.png.meta'
    if '/Role/HeroCard/' in dst: return dst, 'DK_' + stem, 'Role', S + 'Role/HeroCard/Role_C_47_Skin03.png.meta'
    mm = re.match(r'(samira|elysia)_skin(\d\d)_sbs$', stem)
    if mm and '/VideoRes/HeroSkin/' in dst:
        n = f'{mm.group(1)}_skin{mm.group(2)}_entrance_sbs'
        return f'{d}/{n}.mp4', 'DK_video_' + n, 'Video', 'client/Assets/Res/Video/VideoRes/HeroSkin/elina_skin03_entrance_sbs.mp4.meta'
    mm = re.match(r'RoleF(\d+)_(\d+)_interact_(drink|whisper|intimate)_sbs$', stem)
    if mm:
        ch = 'samira' if mm.group(1) == '1017' else 'elysia'
        assert SUP[ch] == mm.group(2)
        n = f'video_heroclub_{ch}_{mm.group(2)}_interact_{mm.group(3)}'
        return f'{d}/{n}.mp4', 'DK_' + n, 'Video', 'client/Assets/Res/Video/HeroClubVideo/video_heroclub_hopkins_103402_interact_drink.mp4.meta'
    if '/Spirits/Skin/' in dst:
        for pat, t in [('_locked_firstframe', 'img_heroclub_elina_104703_interact_drink_locked_firstframe'), ('_interact_frame_bg', 'img_heroclub_elina_104703_interact_frame_bg'),
                       ('img_heros_card_skin_bg_', 'img_heros_card_skin_bg_elina_104703'), ('img_heros_card_skin_frame_', 'img_heros_card_skin_frame_elina_104703'),
                       ('img_heros_card_skin_title_supreme_', 'img_heros_card_skin_title_supreme_elina')]:
            if pat in stem: return dst, 'DK_' + stem, 'UI', S + f'Skin/{t}.png.meta'
    if '/Personalise/AvatarFrame/' in dst: return dst, 'DK_' + stem, 'Item', S + 'Personalise/AvatarFrame/Img_Player_AvatarFrame_bf_elina_supreme.png.meta'
    if '/ActivityImg_Download/' in dst: return dst, 'DK_' + stem, 'Activity', S + 'ActivityImg_Download/img_Activity_bf_title_elina_radiant.png.meta'
    if '/HeroSupremeSet/' in dst: return dst, 'DK_' + stem, 'Item', S + 'HeroSupremeSet/img_hero_supremeset_icon_skin_elina.png.meta'
    if '/ItemIcons/NewExtra/' in dst: return dst, 'DK_' + stem, 'Item', S + 'ItemIcons/NewExtra/icon_global_halloweentitle_adina_radiant.png.meta'
    raise SystemExit('no rule: ' + dst)
out = []
for it in m['items']:
    dst, dk, ns, tmpl = rule(it['repo_path'])
    out.append(dict(src=os.path.normpath(it['renamed_copy']), dst=dst, dk=dk, ns=ns, meta_tmpl=tmpl))
assert len(out) == 68 and len(set(o['dst'] for o in out)) == 68
json.dump(out, io.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'spec_B.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(out))
