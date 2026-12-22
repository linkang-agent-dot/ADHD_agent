import io, json, os
here = os.path.dirname(os.path.abspath(__file__))
B = os.path.normpath(os.path.join(here, '..', 'B_2D与UI', 'renamed'))
m = json.load(io.open(os.path.join(B, 'manifest.json'), encoding='utf-8'))
S = 'client/Assets/Res/UI/Spirits/'
def rule(p, dk):
    if '/Character Portraits/' in p: return 'Role', S + 'Role/Character Portraits/Img_C_H_43_Skin01.png.meta', False
    if '/Role/FullLength/' in p: return 'Role', S + 'Role/FullLength/Role_F_43_Skin01.png.meta', False
    if '/Role/HeroCard/' in p: return 'Role', S + 'Role/HeroCard/Role_C_43_Skin01.png.meta', False
    if '/VideoRes/HeroSkin/' in p: return 'Video', 'client/Assets/Res/Video/VideoRes/HeroSkin/honey_skin03_entrance_sbs.mp4.meta', False
    if p.endswith('BlackGoldSkinPack/FrostXmasPine_Dressing.mp4'): return 'Video', 'client/Assets/Res/Video/BlackGoldSkinPack/HoneyBlackGold_DressingAndCheer.mp4.meta', True
    if p.endswith('_Cover.png'): return 'Other', S + 'BlackGoldSkinPack/HoneyBlackGold_Cover.png.meta', True
    if p.endswith('_PopupFrame.png'): return 'Other', S + 'BlackGoldSkinPack/HoneyBlackGold_PopupFrame.png.meta', True
    raise SystemExit('no rule ' + p)
out = []
for it in m['items']:
    ns, tmpl, free = rule(it['repo_path'], it['dk'])
    out.append(dict(src=os.path.join(B, it['repo_path']), dst=it['repo_path'], dk=it['dk'], ns=ns, meta_tmpl=tmpl, dk_free=free))
assert len(out) == 24
json.dump(out, io.open(os.path.join(here, 'spec_B.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(out))
