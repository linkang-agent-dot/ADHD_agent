"""按规格文档「定号结果」把临时代号产物一次性复制成仓内命名，写到新目录 renamed/（原目录不改名）。
renamed/ 下按仓内相对路径（client/Assets/Res/...）摆放，manifest.json 记录 源→目标、规格、对应配置列、DK 建议名。"""
import os, json, shutil, hashlib, subprocess
from PIL import Image

BS = chr(92)
B = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))).replace(BS, '/')
OUT = B + '/renamed'
MAP = {  # 临时代号: (SkinID, 2D 后缀, 视频代号)
    'LS': (104305, '43_Skin05', 'frost_skin05'),
    'LN': (104504, '45_Skin04', 'luna_skin04'),
    'YM': (104206, '42_Skin06', 'nightrose_skin06'),
    'FA': (103003, '30_Skin03', 'fletcher_skin03'),
    'FB': (103004, '30_Skin04', 'fletcher_skin04'),
}
RES = 'client/Assets/Res'

def spec(p):
    if p.endswith('.png'):
        im = Image.open(p); return {'size': list(im.size), 'mode': im.mode}
    o = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_type,codec_name,profile,width,height,r_frame_rate,bit_rate,pix_fmt:format=duration',
                        '-of', 'json', p], capture_output=True, text=True).stdout
    d = json.loads(o); v = [s for s in d['streams'] if s['codec_type'] == 'video'][0]
    return {'size': [v['width'], v['height']], 'fps': v['r_frame_rate'], 'codec': v['codec_name'] + ' ' + v.get('profile', ''),
            'pix_fmt': v['pix_fmt'], 'bitrate': v.get('bit_rate'), 'duration': d['format']['duration'],
            'audio_streams': sum(1 for s in d['streams'] if s['codec_type'] == 'audio')}

def md5(p): return hashlib.md5(open(p, 'rb').read()).hexdigest()

items = []
def add(src, rel, column, dk):
    src = f'{B}/{src}'
    if not os.path.exists(src):
        items.append({'src': src, 'missing': True, 'repo_path': rel}); return
    dst = f'{OUT}/{rel}'; os.makedirs(os.path.dirname(dst), exist_ok=True); shutil.copyfile(src, dst)
    items.append({'src': src.replace(B + '/', ''), 'repo_path': rel, 'column': column, 'dk': dk, 'md5': md5(dst), **spec(dst)})

for code, (sid, suf, vcode) in MAP.items():
    w = '308x420' if code in ('FA', 'FB') else '306x418'
    add(f'{code}/{code}_Img_C_H_256x256.png', f'{RES}/UI/Spirits/Role/Character Portraits/Img_C_H_{suf}.png',
        f'HeroSkin[{sid}].DK_HeadIcon；Item[5{sid}].DK_Icon 复用同一 DK', f'DK_Img_C_H_{suf}')
    add(f'{code}/{code}_Role_F_1024x1536.png', f'{RES}/UI/Spirits/Role/FullLength/Role_F_{suf}.png', f'HeroSkin[{sid}].DK_Fullbody', f'DK_Role_F_{suf}')
    add(f'{code}/{code}_Role_C_{w}.png', f'{RES}/UI/Spirits/Role/HeroCard/Role_C_{suf}.png', f'HeroSkin[{sid}].DK_HeroCard', f'DK_Role_C_{suf}')
    add(f'{code}/{code}_entrance_sbs.mp4', f'{RES}/Video/VideoRes/HeroSkin/{vcode}_entrance_sbs.mp4', f'HeroSkin[{sid}].DK_Video', f'DK_video_{vcode}_entrance_sbs')

add('C_凌霜换装礼包/LS_pack_video_608x1080_24fps.mp4', f'{RES}/Video/BlackGoldSkinPack/FrostXmasPine_Dressing.mp4', 'Pack.RoleImg', 'DK_video_skin_pack_frost_xmaspine')
add('C_凌霜换装礼包/LS_pack_cover_608x1080.png', f'{RES}/UI/Spirits/BlackGoldSkinPack/FrostXmasPine_Cover.png', 'Pack.MainBg', 'DK_img_skin_pack_frost_xmaspine_cover')
add('C_凌霜换装礼包/LS_pack_popup_frame_983x1600.png', f'{RES}/UI/Spirits/BlackGoldSkinPack/FrostXmasPine_PopupFrame.png', 'Pack.BottomBg', 'DK_img_skin_pack_frost_xmaspine_frame')
add('C_凌霜换装礼包/LS_chroma_transition_sbs.mp4', f'{RES}/Video/VideoRes/HeroSkin/frost_skin05_chroma_transition_sbs.mp4', 'HeroSkinChroma[104305].TransitionVideoDK', 'DK_video_frost_skin05_chroma_transition_sbs')

json.dump({'note': '仓内命名副本；.meta 未生成（进仓时由 Unity/配置 agent 生成或照现役同类 .meta 拷贝改 guid）', 'items': items},
          open(OUT + '/manifest.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(sum(1 for i in items if not i.get('missing')), 'copied;', [i['repo_path'] for i in items if i.get('missing')], 'missing')
