"""第 0 步：按皮肤 ID / 主城 DK / prefab 路径建工作目录与 job.json，并判定这款主城能不能走本流程。

用法:
  python init_job.py 1042                       # Skin 表 ID
  python init_job.py DK_Homeland_AbyssGothic    # 主城模型 DK
  python init_job.py client/Assets/Res/Unit/WorldMap/Homeland/Homeland_AbyssGothic/Homeland_AbyssGothic.prefab
  可选 --workdir <目录>（默认 AIDocs/city-skin-video-shader/<SkinKey>）、--force 覆盖已有 job.json

判定：prefab 里用 X3/World/City 的主面片网格必须是 4 顶点面片（立绘式主城）：
  obj 面片（魔海四座 Homeland_Abyss*）或 Unity Mesh .asset 卡片（等级岛屿 Tier1~7 共用 homeland_card_quad.asset）。
3D FBX 主城（节日 / 活动主城多数如此）视频是平面画面、对应不回模型 UV，本流程不适用，直接退出。
prompt 段（subject / static_parts / effects / base.keep / base.variants）生成为 TODO，
由执行者看过原画后手写（写法见 SKILL.md「写 prompt」与 references/template-abyssgothic.md 里的原文）。
"""
import argparse
import re
import sys
from pathlib import Path

from _common import (CITY_SHADER_GUID, CITY_WATER_SHADER_GUID, CLIENT, EFFECT_DISPLAY_GUID, REPO, read_quad, rel,
                     save_job)

SKIN_TSV = REPO / "gdconfig/tsv/Skin__Skin.tsv"
PATH_MODEL = CLIENT / "Assets/Res/Config/DisplayKey/Path_Model.asset"


def skin_rows():
    lines = SKIN_TSV.read_text(encoding="utf-8").splitlines()
    hdr = None
    for ln in lines:
        cols = ln.split("\t")
        if hdr is None and "DK_Prefab" in cols and "ID" in cols:
            hdr = cols
            continue
        if hdr and cols and cols[0].isdigit():
            yield dict(zip(hdr, cols))


def dk_to_prefab(dk):
    t = PATH_MODEL.read_text(encoding="utf-8")
    m = re.search(r"- key: " + re.escape(dk) + r"\s*\n\s*objPath: (\S+)", t)
    if not m:
        sys.exit(f"Path_Model.asset 里找不到 {dk}")
    return CLIENT / m.group(1)


def guid_index(folder):
    idx = {}
    for meta in Path(folder).rglob("*.meta"):
        m = re.search(r"^guid: ([0-9a-f]{32})", meta.read_text(encoding="utf-8", errors="ignore"), re.M)
        if m:
            idx[m.group(1)] = meta.with_suffix("")
    return idx


def yaml_blocks(text):
    parts = re.split(r"^--- !u!(\d+) &(-?\d+)[^\n]*\n", text, flags=re.M)
    return [(parts[i], parts[i + 1], parts[i + 2]) for i in range(1, len(parts), 3)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("skin")
    ap.add_argument("--workdir")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()

    row = None
    if a.skin.isdigit():
        row = next((r for r in skin_rows() if r["ID"] == a.skin), None)
        if not row:
            sys.exit(f"Skin 表里没有 ID {a.skin}")
        prefab = dk_to_prefab(row["DK_Prefab"])
    elif a.skin.startswith("DK_"):
        row = next((r for r in skin_rows() if r.get("DK_Prefab") == a.skin), None)
        prefab = dk_to_prefab(a.skin)
    else:
        prefab = Path(a.skin) if Path(a.skin).is_absolute() else REPO / a.skin
        dk = None
        t = PATH_MODEL.read_text(encoding="utf-8")
        ap_ = prefab.resolve().relative_to(CLIENT.resolve()).as_posix()
        m = re.search(r"- key: (\S+)\s*\n\s*objPath: " + re.escape(ap_), t)
        if m:
            dk = m.group(1)
            row = next((r for r in skin_rows() if r.get("DK_Prefab") == dk), None)
    if not prefab.exists():
        sys.exit(f"prefab 不存在: {prefab}")

    homeland = CLIENT / "Assets/Res/Unit/WorldMap/Homeland"
    # 在整个 Homeland 目录里查 GUID：等级岛屿的水影材质放在别的皮肤目录（Homeland_Expd_01）下
    folder = homeland if homeland.resolve() in prefab.resolve().parents else prefab.parent
    idx = guid_index(folder)
    blocks = yaml_blocks(prefab.read_text(encoding="utf-8"))
    by_go = {}
    for cls, fid, body in blocks:
        go = re.search(r"m_GameObject: \{fileID: (-?\d+)\}", body)
        if go:
            by_go.setdefault(go.group(1), []).append((cls, fid, body))

    main_r = ripple_r = None
    fx_dk = None
    for cls, fid, body in blocks:
        if cls == "23":                                   # MeshRenderer
            mg = re.search(r"m_Materials:\s*\n\s*- \{fileID: 2100000, guid: ([0-9a-f]{32})", body)
            if not mg or mg.group(1) not in idx:
                continue
            mat = idx[mg.group(1)]
            sh = re.search(r"m_Shader: \{fileID: 4800000, guid: ([0-9a-f]{32})", mat.read_text(encoding="utf-8"))
            go = re.search(r"m_GameObject: \{fileID: (-?\d+)\}", body).group(1)
            mesh = None
            for c2, _, b2 in by_go.get(go, []):
                if c2 == "33":
                    mm = re.search(r"m_Mesh: \{fileID: (-?\d+), guid: ([0-9a-f]{32})", b2)
                    mesh = idx.get(mm.group(2)) if mm else None
            info = {"material": mat, "mesh": mesh, "renderer_fid": fid}
            if sh and sh.group(1) == CITY_SHADER_GUID:
                main_r = info
            elif sh and sh.group(1) == CITY_WATER_SHADER_GUID:
                ripple_r = info
        if cls == "114" and EFFECT_DISPLAY_GUID in body:
            m = re.search(r"displayKey:\s*\n\s*displayKey: (\S+)", body)
            fx_dk = m.group(1) if m else fx_dk

    if not main_r:
        sys.exit("prefab 里没有用 X3/World/City 的主面片 → 不是立绘式主城，本流程不适用")
    mesh = main_r["mesh"]
    if mesh is None or mesh.suffix.lower() not in (".obj", ".asset"):
        sys.exit(f"主面片网格是 {mesh}（FBX 等 3D 模型）→ 本流程不适用")
    nv = read_quad(mesh)["verts"]
    if nv != 4:
        sys.exit(f"主面片网格有 {nv} 个顶点，不是 4 顶点立绘面片 → 本流程不适用")
    tm = re.search(r"- _MainTex:\s*\n\s*m_Texture: \{fileID: 2800000, guid: ([0-9a-f]{32})",
                   main_r["material"].read_text(encoding="utf-8"))
    tex = idx.get(tm.group(1)) if tm else None
    if tex is None:
        sys.exit("主材质的 _MainTex 不在 prefab 目录内，手动在 job.json 填 src.texture")

    key = prefab.stem.replace("Homeland_", "")
    wd = Path(a.workdir) if a.workdir else REPO / "AIDocs/city-skin-video-shader" / key
    wd.mkdir(parents=True, exist_ok=True)
    if (wd / "job.json").exists() and not a.force:
        sys.exit(f"{wd / 'job.json'} 已存在（加 --force 覆盖）")

    job = {
        "skin_key": key,
        "skin_id": int(row["ID"]) if row else None,
        "skin_name": row.get("Name") if row else None,
        "homeland_dk": row.get("DK_Prefab") if row else None,
        "src": {"prefab": rel(prefab), "texture": rel(tex), "material": rel(main_r["material"]),
                "mesh": rel(mesh), "ripple_material": rel(ripple_r["material"]) if ripple_r else None,
                "fx_dk": fx_dk},
        "prompt": {
            "subject": "TODO 英文：画的是什么（如 gothic castle island）",
            "static_parts": "TODO 英文：必须一动不动的部件清单（城堡/墙/塔/房屋/岩石/树干…）",
            "effects": "TODO 英文：要动起来的效果逐条写（窗光呼吸、萤火、孢子上飘、雾、树叶…）",
        },
        "base": {
            "redraw": None,
            "keep": "TODO 英文：重画底座时必须保持不变的上半部（城堡、树、城墙…）",
            "variants": {"V1_cliffs": "TODO", "V2_reef": "TODO", "V3_shore": "TODO"},
            "chosen": None,
            "fit": None,
        },
        "video": {},
        "extract": {"out_lum": 0.015},
        "unity": {},
    }
    save_job(wd, job)
    print("OK", wd / "job.json")
    print(" prefab ", rel(prefab))
    print(" texture", rel(tex))
    print(" mesh   ", rel(mesh), "(4 顶点面片，适用)" + ("；注意：等级岛屿共用这块网格，脚本只会另建新网格，绝不改它" if mesh.suffix == ".asset" else ""))
    print(" fx_dk  ", fx_dk)
    print("下一步：看原画，填 job.json 的 prompt 与 base 段；判断原画是否「悬空」→ base.redraw = true/false")


if __name__ == "__main__":
    main()
