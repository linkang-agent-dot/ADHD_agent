"""第 6 步：把一个变体的提取结果生成为 Unity 资源（全部新增在原 prefab 目录下的 VideoFx/，不改任何现网资源）。

用法: python to_unity.py <workdir> <变体> [--res full|1x|2x] [--dest <目录>]
  --res   1x = 差分版（标准，默认）；2x 超 2048 上限不入工程；full = 整帧版（extract_full.py，12-04 进游戏太糊被否，保留）
  --dest  调试用：写到别的目录（不碰 client）
整帧版生成：<名>.png + <名>_p2.png（序列帧两页，无损 PNG；旧 .jpg 会被接过 GUID 后删除，sRGB、开 mipmap、ASTC 按 meta.astc（两页 8x8）、上限 2048）、
  <名>_mask.png（R 轮廓 / G 动态区，线性、开 mipmap）、
  .obj / .mat（开 _FXFULL_ON，不引用原画：按资源规约不留僵尸贴图引用）/ .prefab；不再拷 _base.png。
生成（<名> = <原prefab名>_VideoFx_<变体>）：
  <名>.png        序列帧图集（无损；导入设置：线性、关 mip、Clamp、Android/iOS ASTC 6x6）
  <名>_base.png   重画底座后的立绘（仅 --base 变体；优先用 fit 的 pngquant 版；导入设置抄原立绘，边缘改 Clamp）
  <名>.obj        加宽面片（仅当动态范围超出原立绘时；外扩的浪花/孢子不被切；切线 None；原网格不动）
  <名>.mat        X3/World/CityVideoFx 材质（One/OneMinusSrcAlpha 预乘；队列/深度写抄原材质；剔除固定关闭，面片朝向无关）
  <名>.prefab     复制原 prefab：根节点改名、主面片换网格与材质、删 EffectRoot 上的 EffectDisplay（粒子特效）、
                  重画底座的变体关掉水影渲染（浪花已在动态层里）
shader：只检查工程里的 X3_World_CityVideoFx.shader 在且 GUID 对（shader 只在工程里维护一份）。
重跑时沿用已存在 .meta 里的 GUID（不会让引用失效）。结果写回 job.unity.<变体>。
之后：unity_preview.py import <workdir> <变体>（先停 Play）。
"""
import argparse
import json
import re
import shutil
import uuid
from pathlib import Path

from PIL import Image

from _common import (ASSETS, CLIENT, EFFECT_DISPLAY_GUID, OBJ_MESH_FILE_ID, VIDEOFX_SHADER_GUID, asset_path, load_job,
                     read_quad, rel, rpath, save_job)

SHADER_DST = CLIENT / "Assets/Res/Shader/X3/World/X3_World_CityVideoFx.shader"


def guid_of(meta_path):
    m = re.search(r"^guid: ([0-9a-f]{32})", Path(meta_path).read_text(encoding="utf-8"), re.M)
    return m.group(1) if m else None


def keep_or_new_guid(dst):
    meta = Path(str(dst) + ".meta")
    return guid_of(meta) if meta.exists() else uuid.uuid4().hex


def write_meta(dst, text):
    Path(str(dst) + ".meta").write_text(text, encoding="utf-8", newline="\n")


def take_over(dest, stem, ext):
    """换格式时把旧扩展名文件的 GUID 接过来、删掉旧文件：材质引用不断，工程里不留孤儿图。
    整帧（.png/.jpg 序列帧页）↔ 差分（.png 光效图集）来回切都走这里。"""
    dst = dest / f"{stem}{ext}"
    for other in (".png", ".jpg"):
        old = dest / f"{stem}{other}"
        if other != ext and Path(str(old) + ".meta").exists():
            g_old = guid_of(str(old) + ".meta")
            old.unlink(missing_ok=True)
            Path(str(old) + ".meta").unlink()
            if not Path(str(dst) + ".meta").exists():
                return dst, g_old
    return dst, keep_or_new_guid(dst)


def drop_stale(*paths):
    """删掉另一种模式留下、本模式材质不再引用的资源（连 .meta）：整帧版的 _p2 / _mask，差分版的 _base。"""
    gone = []
    for p in paths:
        for f in (p, Path(str(p) + ".meta")):
            if f.exists():
                f.unlink()
                gone.append(f.name)
    return gone


def meta_from(src_meta, guid, wrap_clamp=False, tangent_none=False):
    t = Path(src_meta).read_text(encoding="utf-8")
    t = re.sub(r"^guid: [0-9a-f]{32}", "guid: " + guid, t, count=1, flags=re.M)
    if wrap_clamp:
        t = re.sub(r"(\n    wrapU: )0", r"\g<1>1", t, count=1)
        t = re.sub(r"(\n    wrapV: )0", r"\g<1>1", t, count=1)
    if tangent_none:
        t = re.sub(r"tangentImportMode: \d", "tangentImportMode: 4", t)    # 资源规约：切线默认 None
    return t


def ensure_shader():
    """shader 只有一份：工程里的 client/Assets/Res/Shader/X3/World/X3_World_CityVideoFx.shader（GUID 固定）。"""
    meta = Path(str(SHADER_DST) + ".meta")
    if not SHADER_DST.exists() or not meta.exists():
        raise SystemExit(f"缺 {SHADER_DST}：这个 shader 已随技能一起提交在工程里，先 git 拉齐再跑")
    if guid_of(meta) != VIDEOFX_SHADER_GUID:
        raise SystemExit(f"{meta} 的 GUID 不是 {VIDEOFX_SHADER_GUID}，人工核对")
    return "ok"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("workdir")
    ap.add_argument("variant")
    ap.add_argument("--res", default="1x", choices=["full", "1x", "2x"])  # 1x = 差分（标准）；full = 整帧（12-04 被否，保留）
    ap.add_argument("--dest")
    a = ap.parse_args()
    wd, job = load_job(a.workdir)
    vrec = job.get("video", {}).get(a.variant)
    if not vrec:
        raise SystemExit(f"job.video 里没有 {a.variant}")
    od = wd / "out" / f"{a.variant}_{a.res}"
    meta = json.loads((od / "meta.json").read_text(encoding="utf-8"))
    full = meta.get("mode") == "full"
    src = job["src"]
    prefab_src = rpath(src["prefab"])
    dest = Path(a.dest) if a.dest else prefab_src.parent / "VideoFx"
    dest.mkdir(parents=True, exist_ok=True)
    name = f"{prefab_src.stem}_VideoFx_{a.variant}"
    shader_state = "skipped(--dest)" if a.dest else ensure_shader()

    # 1) 立绘（整帧版不画原画，不拷）
    if full:
        base_dst, g_base = None, None
        stale = drop_stale(dest / f"{name}_base.png")    # 差分版的原画底图，整帧材质不引用
        if stale:
            print("删差分版残留：", ", ".join(stale))
    elif vrec.get("base"):
        fit = job["base"]["fit"]
        bsrc = rpath(fit.get("out_q") or fit["out"])
        base_dst = dest / f"{name}_base.png"
        g_base = keep_or_new_guid(base_dst)
        shutil.copyfile(bsrc, base_dst)
        write_meta(base_dst, meta_from(str(rpath(src["texture"])) + ".meta", g_base, wrap_clamp=True))
    else:
        base_dst, g_base = None, guid_of(str(rpath(src["texture"])) + ".meta")

    # 2) 图集
    tmpl = (ASSETS / "fx_atlas.png.meta.tmpl").read_text(encoding="utf-8")
    # 导入上限按图集最长边取（2x 档是 2048x4096）：写死 2048 时 Unity 会把 2x 图集整体缩成 1024x2048，反比 1x 更糊
    max_size = max(2048, 1 << (max(int(meta["atlas_w"]), int(meta["atlas_h"])) - 1).bit_length())
    mask_dst, g_mask, atlas2_dst, g_fx2 = None, None, None, None
    if full:
        # 整帧：序列帧 JPG 原样拷（已按质量 92 压过，重存会二次损失）；sRGB、开 mipmap（3D 场景贴图，缩远不闪）
        on = lambda t_: t_.replace("    enableMipMap: 0\n", "    enableMipMap: 1\n")
        blk = {"6x6": "50", "8x8": "51"}[meta.get("astc", "6x6")]          # TextureImporterFormat：50 = ASTC 6x6，51 = 8x8
        page_meta = (on(tmpl).replace("    sRGBTexture: 0\n", "    sRGBTexture: 1\n")
                     .replace("    textureFormat: 50\n", f"    textureFormat: {blk}\n").replace("{{MAXSIZE}}", "2048"))
        afiles = meta.get("atlas_files", ["atlas.jpg"])
        ext = Path(afiles[0]).suffix                     # .png（无损，默认）/ .jpg（旧）
        if len(afiles) > 2:
            # shader 的 SampleFullFrame 只有 _FxTex / _FxTex2 两页；第 3 页起的帧会拿越界格号去采第 2 页，画面错且不报错
            raise SystemExit(f"整帧图集 {len(afiles)} 页，shader 只支持 2 页：extract_full 降 --fps / 缩循环 / 关 --native 后重提")

        atlas_dst, g_fx = take_over(dest, name, ext)
        shutil.copyfile(od / afiles[0], atlas_dst)
        write_meta(atlas_dst, page_meta.replace("{{GUID}}", g_fx))
        if len(afiles) > 1:
            atlas2_dst, g_fx2 = take_over(dest, f"{name}_p2", ext)
            shutil.copyfile(od / afiles[1], atlas2_dst)
            write_meta(atlas2_dst, page_meta.replace("{{GUID}}", g_fx2))
        mask_dst = dest / f"{name}_mask.png"
        g_mask = keep_or_new_guid(mask_dst)
        shutil.copyfile(od / meta.get("mask_file", "mask.png"), mask_dst)
        write_meta(mask_dst, on(tmpl).replace("{{GUID}}", g_mask).replace("{{MAXSIZE}}", "1024"))
    else:
        # 从整帧版切回差分：主图集接管旧 .jpg 的 GUID（DK → prefab → 材质引用不断），整帧版的第二页与轮廓图删掉
        atlas_dst, g_fx = take_over(dest, name, ".png")
        stale = drop_stale(*(dest / f"{name}_p2{e}" for e in (".png", ".jpg")), dest / f"{name}_mask.png")
        if stale:
            print("删整帧版残留：", ", ".join(stale))
        Image.open(od / "atlas.png").save(atlas_dst, "PNG", optimize=True, compress_level=9)
        write_meta(atlas_dst, tmpl.replace("{{GUID}}", g_fx).replace("{{MAXSIZE}}", str(max_size)))

    # 3) 面片：动态范围（crop）超出原立绘就加宽
    q = read_quad(rpath(src["mesh"]))                 # Unity 坐标下的 x↔u、y↔v
    ox, oy = meta["src_off"]
    sw, sh = meta["src_size"]
    x0, y0, x1, y1 = meta["crop_canvas_px"]
    u_min, u_max = min(0.0, (x0 - ox) / sw), max(1.0, (x1 - ox) / sw)
    v_min, v_max = min(0.0, 1 - (y1 - oy) / sh), max(1.0, 1 - (y0 - oy) / sh)
    obj_dst, g_mesh = None, guid_of(str(rpath(src["mesh"])) + ".meta")
    if (u_min, u_max, v_min, v_max) != (0.0, 1.0, 0.0, 1.0):
        X = lambda u: -(u - q["bu"]) / q["au"]          # 写 obj 文件坐标：Unity 导入 obj 会把 x 取反
        Y = lambda v: (v - q["bv"]) / q["av"]
        obj_dst = dest / f"{name}.obj"
        g_mesh = keep_or_new_guid(obj_dst)
        obj_dst.write_text(
            "o default\n"
            f"v {X(u_min):.6f} {Y(v_min):.6f} 0\nv {X(u_max):.6f} {Y(v_min):.6f} 0\n"
            f"v {X(u_max):.6f} {Y(v_max):.6f} 0\nv {X(u_min):.6f} {Y(v_max):.6f} 0\n"
            f"vt {u_min:.6f} {v_min:.6f}\nvt {u_max:.6f} {v_min:.6f}\nvt {u_max:.6f} {v_max:.6f}\nvt {u_min:.6f} {v_max:.6f}\n"
            "f 1/1 2/2 3/3\nf 1/1 3/3 4/4\n", encoding="utf-8", newline="\n")
        write_meta(obj_dst, (ASSETS / "quad.obj.meta.tmpl").read_text(encoding="utf-8").replace("{{GUID}}", g_mesh))

    # 4) 材质：原画 UV(u,v) → 裁剪区坐标 q = (u*A + B, v*C + D)
    A, B = sw / (x1 - x0), (ox - x0) / (x1 - x0)
    C, D = -sh / (y1 - y0), (oy + sh - y0) / (y1 - y0)
    smat = rpath(src["material"]).read_text(encoding="utf-8")
    grab = lambda key, dft: (re.search(rf"    - {key}: ([-\d.]+)", smat) or [None, dft])[1]
    queue = re.search(r"m_CustomRenderQueue: (-?\d+)", smat).group(1)
    mat_dst = dest / f"{name}.mat"
    g_mat = keep_or_new_guid(mat_dst)
    t = (ASSETS / "videofx.mat.tmpl").read_text(encoding="utf-8")
    tex_ref = lambda g: f"{{fileID: 2800000, guid: {g}, type: 3}}" if g else "{fileID: 0}"
    dyn = meta.get("dyn_lum", [0.012, 0.035])
    for k, v in {"NAME": name, "QUEUE": queue, "FX_GUID": g_fx, "BASE_TEX": tex_ref(g_base), "CULL": 0,
                 "KEYWORDS": "\n  - _FXFULL_ON" if full else " []", "MASK_TEX": tex_ref(g_mask),
                 "FX2_TEX": tex_ref(g_fx2), "PAGE_FRAMES": meta.get("page_frames", 10000) if g_fx2 else 10000,
                 "FULL": 1 if full else 0, "PAD": meta.get("pad", 0), "DYN0": dyn[0], "DYN1": dyn[1],
                 "ZWRITE": grab("_ZWrite", "0"), "FPS": meta["fps"], "FRAMES": meta["frames"],
                 "PHASE": f"{meta['frames'] / meta['fps']:.4f}", "CROP_A": f"{A:.6f}", "CROP_B": f"{B:.6f}",
                 "CROP_C": f"{C:.6f}", "CROP_D": f"{D:.6f}", "FRAME_W": meta["frame_w"], "FRAME_H": meta["frame_h"],
                 "ATLAS_W": meta["atlas_w"], "ATLAS_H": meta["atlas_h"], "COLS": meta["cols"], "ROWS": meta["rows"],
                 "CELL_W": meta["cell_w"], "CELL_H": meta["cell_h"]}.items():
        t = t.replace("{{" + k + "}}", str(v))
    assert "{{" not in t
    mat_dst.write_text(t, encoding="utf-8", newline="\n")
    write_meta(mat_dst, f"fileFormatVersion: 2\nguid: {g_mat}\nNativeFormatImporter:\n  externalObjects: {{}}\n"
                        "  mainObjectFileID: 2100000\n  userData:\n  assetBundleName:\n  assetBundleVariant:\n")

    # 5) prefab
    s = prefab_src.read_text(encoding="utf-8")
    g_src_mat, g_src_mesh = guid_of(str(rpath(src["material"])) + ".meta"), guid_of(str(rpath(src["mesh"])) + ".meta")
    assert s.count(f"guid: {g_src_mat}") == 1, "原 prefab 里主材质引用不唯一"
    s = s.replace(f"guid: {g_src_mat}", f"guid: {g_mat}")
    if obj_dst:                                          # 换成新 obj：整条引用替换（.asset 网格的 fileID 是 4300000，obj 不同）
        mesh_refs = re.findall(r"m_Mesh: \{fileID: -?\d+, guid: " + g_src_mesh + r", type: \d\}", s)
        assert len(mesh_refs) == 1, "原 prefab 里主网格引用不唯一"
        s = s.replace(mesh_refs[0], f"m_Mesh: {{fileID: {OBJ_MESH_FILE_ID}, guid: {g_mesh}, type: 3}}")
    blocks = re.split(r"(?=^--- !u!)", s, flags=re.M)
    root_go = None
    for b in blocks:
        if b.startswith("--- !u!4 ") and "m_Father: {fileID: 0}" in b:
            root_go = re.search(r"m_GameObject: \{fileID: (-?\d+)\}", b).group(1)
    removed, ripple_off = [], False
    g_ripple = guid_of(str(rpath(src["ripple_material"])) + ".meta") if src.get("ripple_material") else None
    out = []
    for b in blocks:
        if b.startswith("--- !u!114 ") and EFFECT_DISPLAY_GUID in b:
            removed.append(re.match(r"--- !u!114 &(-?\d+)", b).group(1))
            continue
        if root_go and b.startswith(f"--- !u!1 &{root_go}\n"):
            b = re.sub(r"(\n  m_Name: )[^\n]*", r"\g<1>" + name, b, count=1)
        if vrec.get("base") and g_ripple and b.startswith("--- !u!23 ") and f"guid: {g_ripple}" in b:
            b = b.replace("\n  m_Enabled: 1\n", "\n  m_Enabled: 0\n", 1)
            ripple_off = True
        out.append(b)
    s = "".join(out)
    for fid in removed:
        s = s.replace(f"  - component: {{fileID: {fid}}}\n", "")
    prefab_dst = dest / f"{name}.prefab"
    g_prefab = keep_or_new_guid(prefab_dst)
    prefab_dst.write_text(s, encoding="utf-8", newline="\n")
    write_meta(prefab_dst, f"fileFormatVersion: 2\nguid: {g_prefab}\nPrefabImporter:\n  externalObjects: {{}}\n"
                           "  userData:\n  assetBundleName:\n  assetBundleVariant:\n")

    files = [p for p in (base_dst, atlas_dst, atlas2_dst, mask_dst, obj_dst, mat_dst, prefab_dst) if p]
    rec = {"res": a.res, "prefab": rel(prefab_dst), "guids": {"base": g_base, "atlas": g_fx, "atlas2": g_fx2, "mask": g_mask,
                                                              "mesh": g_mesh, "material": g_mat, "prefab": g_prefab},
           "files": [rel(p) for p in files], "shader": shader_state, "effect_display_removed": len(removed),
           "ripple_disabled": ripple_off, "quad_uv": [u_min, u_max, v_min, v_max]}
    if not a.dest:
        rec["prefab_asset_path"] = asset_path(prefab_dst)
        job.setdefault("unity", {})[a.variant] = rec
        save_job(wd, job)
    print(json.dumps(rec, ensure_ascii=False, indent=1))
    print("下一步：unity_preview.py stop（如在 Play）→ unity_preview.py import <workdir> <变体> → play → apply")


if __name__ == "__main__":
    main()
