# 在 origin/dev_festival_11 上用临时 index 拼提交（不检出、不碰主仓工作区）
import subprocess, os, sys
REPO = r"C:\x3-project"; BASE = "origin/dev_festival_11"; SHIP = "76821224313"; ST = r"D:\tmp_whale\stage"
IDX = r"D:\tmp_whale\tmp.index"
env = dict(os.environ, GIT_INDEX_FILE=IDX)
def git(*a, inp=None, e=None):
    r = subprocess.run(["git", "-C", REPO] + list(a), input=inp, capture_output=True, env=e or os.environ)
    if r.returncode: sys.exit("git %s failed: %s" % (a, r.stderr.decode(errors="replace")))
    return r.stdout.decode("utf-8", "replace")
base = git("rev-parse", BASE).strip(); print("base", base)
if os.path.exists(IDX): os.remove(IDX)
git("read-tree", base, e=env)
# 1) 搬运资源：324 新增 - 7 对撞 GUID 重复件
DROP = ["client/Assets/Res/Shader/Effect/FX_Fresnel.shader",
        "client/Assets/Res/Effect/JuneSkin2025/Common/Material/Glow_6009_rjn_1a.mat",
        "client/Assets/Res/Effect/JuneSkin2025/Common/Texture/Glow_6009_rjn.png",
        "client/Assets/Res/Effect/JuneSkin2025/Common/Texture/Mask_1003.png",
        "client/Assets/Res/Effect/JuneSkin2025/Common/Texture/Mask_912.png",
        "client/Assets/Res/Effect/JuneSkin2025/Common/Texture/Trail_1006_zq.png",
        "client/Assets/Res/Effect/JuneSkin2025/Common/Texture/P2_Cube_HDR.exr"]
drop = set(DROP) | {d + ".meta" for d in DROP}
paths = [l.strip() for l in open(r"D:\tmp_whale\paths.txt", encoding="utf-8") if l.strip()]
info = []
for l in git("ls-tree", "-r", "-z", SHIP, "--", "client/Assets/Res").split("\0"):
    if not l: continue
    meta, p = l.split("\t", 1)
    if p in paths and p not in drop: info.append(meta + "\t" + p)
assert len(info) == len(paths) - len(drop) == 310, (len(info), len(paths), len(drop))
# Shader/Effect 目录只剩 meta 时会留孤儿 folder meta：检查
orph = [i for i in info if i.endswith("client/Assets/Res/Shader/Effect.meta")]
print("orphan folder meta?", orph)
git("update-index", "--index-info", inp=("\n".join(info) + "\n").encode("utf-8"), e=env)
# 2) 本次改/新增的文件（hash-object --path 走 .gitattributes，png 自动转 LFS 指针并入本地 LFS 库）
CHG = []
for root, _, fs in os.walk(ST):
    for f in fs:
        full = os.path.join(root, f); rel = os.path.relpath(full, ST).replace(os.sep, "/")
        if rel.startswith("client/Assets/Res/Unit/WorldMap/Ship/JuneSuit2025/"): continue  # 已在第 1 步
        CHG.append((rel, full))
lines = []
for rel, full in sorted(CHG):
    sha = git("hash-object", "-w", "--path=" + rel, full).strip()
    lines.append("100644 %s\t%s" % (sha, rel)); print("  +", rel, sha[:10])
git("update-index", "--index-info", inp=("\n".join(lines) + "\n").encode("utf-8"), e=env)
tree = git("write-tree", e=env).strip()
msg = """X3NEW-船只套装：深海鲸歌（P2 深海节2025 鲸鱼船 JuneSkin2025）搬进 df11

- 资源：船版三档 prefab（76821224313）+ 依赖模型/特效（32e7104760e）；去掉 7 个与 df11 现有 P2 资源同 GUID 的重复件（P2CityEffect/FishingGame 已有，引用按 GUID 落到现有件）
- 配置：ShipSkin 31~36 / ShipSkinSuit 1002 / UnitConfigTroop 401028~401030 / Item 15173~15177（五部件永久道具，UseEffect=9）；数值照船只套装 1001 星际穿越 1:1
- DK：Model 3 + Item 图标 6（P2 原图 256），Display/Path 双写 + tableResInfo 白名单
- i18n：船皮/套装/道具 18 行 16 语
- 未做：投放位（钓鱼）、专属航迹（FxID 沿用 3001）、套装入口开关 ClientConst.HideSkinSuitEntrances 仍为 true"""
commit = git("commit-tree", tree, "-p", base, "-m", msg).strip()
print("tree", tree, "commit", commit)
print(git("diff", "--stat", base, commit).splitlines()[-1])
