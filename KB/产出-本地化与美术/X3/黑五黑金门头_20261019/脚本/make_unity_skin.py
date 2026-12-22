"""生成一套门头的 Unity 资源（贴图/材质/道具FBX/预制体/地板/墙纸 + 全部 .meta），按 client/Assets 相对路径落到 <out> 下。
骨架做法：门/柱/墙 继续引用骨架 SkinNN 的 FBX（不改模型），只换材质贴图；道具 FBX 嵌套进 Door 预制体（同 Skin10 写法）；
地板/墙纸照 Floor_13 / Wallpaper_13 复制换贴图。
用法: python make_unity_skin.py <spec.json>
spec: {"assets": "C:/x3-project/client/Assets", "out": 输出根, "src_skin": "Skin06", "new_skin": "Skin14", "num": 14,
       "door_tex": png, "wall_tex": png, "props_tex": png, "props_fbx": fbx, "props_name": "Furniture_Door_Skin14_Props",
       "floor_tex": png, "wallpaper_tex": png}
"""
import json, os, re, shutil, sys, uuid
from PIL import Image

S = json.load(open(sys.argv[1], encoding='utf-8'))
A, OUT, SRC, NEW, N = S['assets'], S['out'], S['src_skin'], S['new_skin'], S['num']
new_guid = lambda: uuid.uuid4().hex
made = []


def guid_of(path):
    return re.search(r'guid: (\w+)', open(path + '.meta', encoding='utf-8').read()).group(1)


def write(rel, data, binary=False):
    p = os.path.join(OUT, rel); os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'wb' if binary else 'w', encoding=None if binary else 'utf-8', newline=None if binary else '\n').write(data)
    made.append(rel)


def meta_from(src_asset_path, rel, guid, edit=None):
    t = open(src_asset_path + '.meta', encoding='utf-8').read()
    t = re.sub(r'guid: \w+', 'guid: ' + guid, t, count=1)
    if edit: t = edit(t)
    write(rel + '.meta', t)


def folder_meta(rel):
    if os.path.exists(os.path.join(A, rel)) or (rel + '.meta') in made: return
    write(rel + '.meta', f'fileFormatVersion: 2\nguid: {new_guid()}\nfolderAsset: yes\nDefaultImporter:\n  externalObjects: {{}}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n')


def texture(src_png, rel, ref_tex, size=None):
    im = Image.open(src_png)
    if size: im = im.resize((size, size), Image.LANCZOS)
    p = os.path.join(OUT, rel); os.makedirs(os.path.dirname(p), exist_ok=True); im.save(p); made.append(rel)
    g = new_guid(); meta_from(os.path.join(A, ref_tex), rel, g); return g


def material(ref_mat, rel, tex_guid):
    t = open(os.path.join(A, ref_mat), encoding='utf-8').read()
    t = re.sub(r'(--- !u!21 &2100000\nMaterial:\n(?:  .*\n)*?  m_Name: ).*', r'\g<1>' + os.path.splitext(os.path.basename(rel))[0], t, count=1)  # 只改 Material 块；地板/墙纸 .mat 前面还有个 MonoBehaviour 也有 m_Name
    t = re.sub(r'(- _BaseMap:\s*\n\s*m_Texture: \{fileID: 2800000, guid: )\w+', r'\g<1>' + tex_guid, t)
    t = re.sub(r'(- _MainTex:\s*\n\s*m_Texture: \{fileID: 2800000, guid: )\w+', r'\g<1>' + tex_guid, t)
    write(rel, t); g = new_guid(); meta_from(os.path.join(A, ref_mat), rel, g); return g


M = f'Res/Furniture/Model/Furniture_Door_Wall_Column_{NEW}'
SM = f'Res/Furniture/Model/Furniture_Door_Wall_Column_{SRC}'
for d in (M, M + '/Fbx', M + '/Materials', M + '/Textures', f'Res/Furniture/Prefabs/Door/{NEW}'): folder_meta(d)

# 1) 门/墙柱/道具 贴图 + 材质
src_tex = [f for f in os.listdir(os.path.join(A, SM, 'Textures')) if f.endswith('.png')]
door_ref = SM + '/Textures/' + [f for f in src_tex if 'Door' in f][0]
wall_ref = SM + '/Textures/' + [f for f in src_tex if 'Wall' in f][0]
tg_door = texture(S['door_tex'], f'{M}/Textures/Furniture_Door_{NEW}.png', door_ref)
tg_wall = texture(S['wall_tex'], f'{M}/Textures/Furniture_Wall_Column_{NEW}.png', wall_ref)
tg_props = texture(S['props_tex'], f'{M}/Textures/{S["props_name"]}.png', door_ref, size=512)
remap = {}
for f in sorted(os.listdir(os.path.join(A, SM, 'Materials'))):
    if not f.endswith('.mat'): continue
    old = guid_of(os.path.join(A, SM, 'Materials', f))
    tex = tg_door if 'Door' in f else tg_wall
    remap[old] = material(f'{SM}/Materials/{f}', f'{M}/Materials/{f.replace(SRC, NEW)}', tex)
mg_props = material(f'{SM}/Materials/Furniture_Door_{SRC}.mat', f'{M}/Materials/{S["props_name"]}.mat', tg_props)

# 2) 道具 FBX：meta 照骨架门 FBX，externalObjects 把 FBX 里同名材质指到我们的材质
fbx_rel = f'{M}/Fbx/{S["props_name"]}.fbx'
write(fbx_rel, open(S['props_fbx'], 'rb').read(), binary=True)
g_fbx = new_guid()
src_fbx = [f for f in os.listdir(os.path.join(A, SM, 'Fbx')) if f.lower().endswith('.fbx') and 'Door' in f][0]
def fbx_edit(t):
    ext = (f'  externalObjects:\n  - first:\n      type: UnityEngine:Material\n      assembly: UnityEngine.CoreModule\n'
           f'      name: {S["props_name"]}\n    second: {{fileID: 2100000, guid: {mg_props}, type: 2}}\n')
    return re.sub(r'  externalObjects:\n(?:  - first:\n(?:      .*\n)+    second: .*\n)*', ext, t, count=1)
meta_from(os.path.join(A, SM, 'Fbx', src_fbx), fbx_rel, g_fbx, fbx_edit)

# 3) 预制体：复制骨架三件，材质 guid 重映射、改名；Door 里嵌道具 FBX
PD, SPD = f'Res/Furniture/Prefabs/Door/{NEW}', f'Res/Furniture/Prefabs/Door/{SRC}'
prefab_guids = {}
for f in sorted(os.listdir(os.path.join(A, SPD))):
    if not f.endswith('.prefab'): continue
    t = open(os.path.join(A, SPD, f), encoding='utf-8').read()
    for o, n in remap.items(): t = t.replace(o, n)
    t = t.replace(SRC, NEW)
    if 'Door' in f:
        root_tf = re.search(r'--- !u!4 &(\d+)\nTransform:\n(?:  .*\n)*?  m_Father: \{fileID: 0\}', t).group(1)
        inst, strip = '8812641300000000001', '8812641300000000002'
        t = re.sub(r'(--- !u!4 &' + root_tf + r'\nTransform:\n(?:  .*\n)*?  m_Children:\n(?:  - \{fileID: \d+\}\n)*)', r'\g<1>  - {fileID: ' + strip + '}\n', t, count=1)
        mods = ''.join(f'    - target: {{fileID: -8679921383154817045, guid: {g_fbx}, type: 3}}\n      propertyPath: {pp}\n      value: {v}\n      objectReference: {{fileID: 0}}\n'
                       for pp, v in [('m_LocalPosition.x', 0), ('m_LocalPosition.y', 0), ('m_LocalPosition.z', 0), ('m_LocalRotation.w', 1),
                                     ('m_LocalRotation.x', 0), ('m_LocalRotation.y', 0), ('m_LocalRotation.z', 0)])
        mods += f'    - target: {{fileID: 919132149155446097, guid: {g_fbx}, type: 3}}\n      propertyPath: m_Name\n      value: {S["props_name"]}\n      objectReference: {{fileID: 0}}\n'
        t += (f'--- !u!1001 &{inst}\nPrefabInstance:\n  m_ObjectHideFlags: 0\n  serializedVersion: 2\n  m_Modification:\n    serializedVersion: 3\n'
              f'    m_TransformParent: {{fileID: {root_tf}}}\n    m_Modifications:\n{mods}    m_RemovedComponents: []\n    m_RemovedGameObjects: []\n'
              f'    m_AddedGameObjects: []\n    m_AddedComponents: []\n  m_SourcePrefab: {{fileID: 100100000, guid: {g_fbx}, type: 3}}\n'
              f'--- !u!4 &{strip} stripped\nTransform:\n  m_CorrespondingSourceObject: {{fileID: -8679921383154817045, guid: {g_fbx}, type: 3}}\n'
              f'  m_PrefabInstance: {{fileID: {inst}}}\n  m_PrefabAsset: {{fileID: 0}}\n')
    rel = f'{PD}/{f.replace(SRC, NEW)}'; write(rel, t); g = new_guid(); meta_from(os.path.join(A, SPD, f), rel, g); prefab_guids[rel] = g

# 4) 地板 / 墙纸：照 13 号复制换贴图
FL = 'Res/Furniture/Prefabs/Floor'; WP = 'Res/Furniture/Prefabs/Wallpaper'
tg_floor = texture(S['floor_tex'], f'{FL}/Textures/Furniture_Floor_{N}.png', f'{FL}/Textures/Furniture_Floor_13.tga', size=1024)
mg_floor = material(f'{FL}/Materials/Floor13.mat', f'{FL}/Materials/Floor{N}.mat', tg_floor)
tg_wp = texture(S['wallpaper_tex'], f'{WP}/Textures/Furniture_wallpaper_Base_{N}.png', f'{WP}/Textures/Furniture_wallpaper_Base_13.tga', size=1024)
mg_wp = material(f'{WP}/Materials/Wallpaper013.mat', f'{WP}/Materials/Wallpaper0{N}.mat', tg_wp)
for rel_src, rel_dst, old_mat, new_mat in [(f'{FL}/FurnitureFloor_13.prefab', f'{FL}/FurnitureFloor_{N}.prefab', guid_of(os.path.join(A, FL, 'Materials/Floor13.mat')), mg_floor),
                                           (f'{WP}/Wallpaper_13.prefab', f'{WP}/Wallpaper_{N}.prefab', guid_of(os.path.join(A, WP, 'Materials/Wallpaper013.mat')), mg_wp)]:
    t = open(os.path.join(A, rel_src), encoding='utf-8').read()
    assert old_mat in t, (rel_src, '找不到 13 号材质引用')
    t = t.replace(old_mat, new_mat).replace('Floor_13', f'Floor_{N}').replace('Wallpaper_13', f'Wallpaper_{N}')
    write(rel_dst, t); g = new_guid(); meta_from(os.path.join(A, rel_src), rel_dst, g); prefab_guids[rel_dst] = g

json.dump({'files': made, 'prefabs': prefab_guids, 'props_fbx_guid': g_fbx}, open(os.path.join(OUT, '_manifest.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('files', len(made)); [print(' ', m) for m in made]
