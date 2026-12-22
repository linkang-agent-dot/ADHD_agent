"""city-skin-video-shader 公共函数：路径、job.json、grfal 调用、色彩空间、相位相关。

工作目录（workdir）约定：AIDocs/city-skin-video-shader/<SkinKey>/，内含 job.json（由 init_job.py 生成）。
所有脚本第一个参数都是 workdir；job.json 里的路径一律存「仓库根相对路径」。
"""
import json
import os
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

import numpy as np

SCRIPTS = Path(__file__).resolve().parent
SKILL = SCRIPTS.parent
REPO = SKILL.parents[2]                      # .agents/skills/<name> → 仓库根
CLIENT = REPO / "client"
ASSETS = SKILL / "assets"

CITY_SHADER_GUID = "0e3b6aadcdbd1204099be8995893f24a"        # X3/World/City（主城立绘面片）
CITY_WATER_SHADER_GUID = "70a33510e7a120a4f86114da91f6cda4"  # X3/World/CityWater（水影面片）
VIDEOFX_SHADER_GUID = "492f9e7cd22c4f0ebd609e3c9183c77b"     # X3/World/CityVideoFx（client/Assets/Res/Shader/X3/World/）
EFFECT_DISPLAY_GUID = "2012b3f9080f44a78e36f4e9002a099b"     # EffectDisplay（主城粒子特效挂点）
OBJ_MESH_FILE_ID = "-2432090755550338912"                    # obj 里 `o default` 导入后的网格 fileID（同名即相同）

CANVAS_W, CANVAS_H = 1152, 1536      # 喂给 seadance25 的 3:4 画布
CANVAS_OFF_X, CANVAS_OFF_Y = 64, 232  # 1024x1204 立绘在画布里的左上角（上方多留给上飘的孢子）

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


# ---------------- 路径与 job ----------------
def rpath(p):
    """job 里存的仓库相对路径 → 绝对路径（已是绝对路径则原样返回）。"""
    p = Path(p)
    return p if p.is_absolute() else REPO / p


def rel(p):
    """存进 job / layout 的路径：仓库内存相对路径，仓库外（如临时自测目录）存绝对路径。"""
    p = Path(p).resolve()
    try:
        return p.relative_to(REPO.resolve()).as_posix()
    except ValueError:
        return p.as_posix()


def asset_path(p):
    """绝对路径 / 仓库相对路径 → Unity 资源路径 Assets/..."""
    return Path(rpath(p)).resolve().relative_to(CLIENT.resolve()).as_posix()


def load_job(workdir):
    wd = Path(workdir).resolve()
    f = wd / "job.json"
    if not f.exists():
        sys.exit(f"缺 {f}，先跑 init_job.py")
    return wd, json.loads(f.read_text(encoding="utf-8"))


def save_job(wd, job):
    """先写同目录临时文件再整体替换：并发的 gen_video 读 job.json 时不会读到写了一半的文件。
    Windows 上目标正被别的进程读着时 os.replace 会 PermissionError，短暂重试。"""
    f = Path(wd) / "job.json"
    tmp = f.with_name(f"job.json.{os.getpid()}.tmp")
    tmp.write_text(json.dumps(job, ensure_ascii=False, indent=2), encoding="utf-8")
    for i in range(50):
        try:
            os.replace(tmp, f)
            return
        except PermissionError:
            if i == 49:
                raise
            time.sleep(0.1)


# ---------------- grfal ----------------
def grfal_cli():
    env = os.environ.get("GRFAL_CALL")
    cands = [Path(env)] if env else []
    home = Path.home()
    cands += [home / ".claude/skills/grfal-api-full/scripts/call_grfal.py",
              home / ".claude/skills/grfal-api/scripts/call_grfal.py",
              home / ".agents/skills/grfal-api/scripts/call_grfal.py"]
    for c in cands:
        if c.exists():
            return str(c)
    sys.exit("找不到 grfal 的 call_grfal.py；装好 grfal-api 技能，或用环境变量 GRFAL_CALL 指定路径")


def flat_urls(obj):
    out, stack = [], [obj]
    while stack:
        x = stack.pop(0)
        if isinstance(x, list):
            stack[:0] = x
        elif isinstance(x, dict):
            stack[:0] = list(x.values())
        elif isinstance(x, str) and x.startswith("http"):
            out.append(x)
    return out


def grfal(tool, params, files=(), sync=True, timeout=600):
    """调 call_grfal.py；files = [(参数名, 本地路径)]，参考图走 --file（塞进 params 会撞命令行长度上限）。
    返回 (解析后的 json 或 None, 原始 stdout)。"""
    cmd = [sys.executable, "-X", "utf8", grfal_cli(), "--tool", tool,
           "--params", json.dumps(params, ensure_ascii=False), "--timeout", str(timeout)]
    if sync:
        cmd.append("--sync")
    for k, v in files:
        cmd += ["--file", f"{k}={v}"]
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace",
                       env=dict(os.environ, PYTHONIOENCODING="utf-8"))
    txt = p.stdout.strip()
    try:
        return json.loads(txt[txt.index("{"):]), txt
    except Exception:
        return None, txt + "\n" + p.stderr[-800:]


def grfal_check_task(task_id):
    p = subprocess.run([sys.executable, "-X", "utf8", grfal_cli(), "--check-task", task_id],
                       capture_output=True, text=True, encoding="utf-8", errors="replace",
                       env=dict(os.environ, PYTHONIOENCODING="utf-8"))
    txt = p.stdout.strip()
    try:
        return json.loads(txt[txt.index("{"):]), txt
    except Exception:
        return None, txt


def download(url, dst):
    dst = Path(dst)
    dst.parent.mkdir(parents=True, exist_ok=True)
    part = dst.with_name(dst.name + ".part")
    urllib.request.urlretrieve(url, part)
    part.replace(dst)
    return dst


# ---------------- 图像 ----------------
def srgb2lin(c):
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def lin2srgb(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)


def grad_img(gray):
    from scipy import ndimage
    g = np.hypot(ndimage.sobel(gray, 0), ndimage.sobel(gray, 1))
    return g / (g.mean() + 1e-6)


def phase_corr(a, b):
    """返回 (shift, peak)，使 b(x) ≈ a(x - shift)，shift 为 (dy, dx)，亚像素抛物线拟合。"""
    h, w = a.shape
    win = np.outer(np.hanning(h), np.hanning(w))
    fa, fb = np.fft.fft2(a * win), np.fft.fft2(b * win)
    r = fb * np.conj(fa)
    r = np.fft.ifft2(r / (np.abs(r) + 1e-9)).real
    iy, ix = np.unravel_index(np.argmax(r), r.shape)

    def sub(cm, c0, cp):
        den = cm - 2 * c0 + cp
        return 0.0 if abs(den) < 1e-12 else 0.5 * (cm - cp) / den

    dy = iy + sub(r[(iy - 1) % h, ix], r[iy, ix], r[(iy + 1) % h, ix])
    dx = ix + sub(r[iy, (ix - 1) % w], r[iy, ix], r[iy, (ix + 1) % w])
    dy = dy - h if dy > h / 2 else dy
    dx = dx - w if dx > w / 2 else dx
    return np.array([dy, dx]), float(r[iy, ix])


def read_quad(mesh_path):
    """读主面片网格（4 顶点），返回 Unity 坐标下 x↔u、y↔v 的线性关系 {"au","bu","av","bv"} 与顶点数。
    支持两种：obj（魔海四座；Unity 导入 obj 会把 x 取反，这里换算成 Unity 坐标）、
    Unity Mesh .asset（等级岛屿共用的 homeland_card_quad.asset；float32 顶点数据直接解 _typelessdata）。"""
    import re
    import struct
    p = Path(mesh_path)
    t = p.read_text(encoding="utf-8", errors="ignore")
    pts = []                                             # [(x_unity, y, u, v)]
    if p.suffix.lower() == ".obj":
        vs, vts = [], []
        for ln in t.splitlines():
            q = ln.split()
            if not q:
                continue
            if q[0] == "v":
                vs.append((-float(q[1]), float(q[2])))
            elif q[0] == "vt":
                vts.append((float(q[1]), float(q[2])))
            elif q[0] == "f":
                for c in q[1:]:
                    vi, ti = (int(x) - 1 for x in c.split("/")[:2])
                    pts.append((*vs[vi], *vts[ti]))
        n = len(vs)
    elif p.suffix.lower() == ".asset":
        n = int(re.search(r"m_VertexCount: (\d+)", t).group(1))
        chans = re.findall(r"- stream: (\d+)\s+offset: (\d+)\s+format: (\d+)\s+dimension: (\d+)", t)
        if len(chans) < 5 or any(int(c[2]) != 0 for c in chans if int(c[3]) > 0):
            raise SystemExit(f"{p.name} 的顶点格式不是全 float32，脚本不支持")
        stride = max(int(c[1]) + 4 * int(c[3]) for c in chans if int(c[3]) > 0)
        pos_off, uv_off = int(chans[0][1]), int(chans[4][1])     # 通道 0 = position，通道 4 = uv0
        data = bytes.fromhex(re.search(r"_typelessdata: ([0-9a-f]+)", t).group(1))
        for i in range(n):
            x, y = struct.unpack_from("<2f", data, i * stride + pos_off)
            u, v = struct.unpack_from("<2f", data, i * stride + uv_off)
            pts.append((x, y, u, v))
    else:
        raise SystemExit(f"不认识的网格格式: {p}")
    xs = sorted({(a[0], a[2]) for a in pts})
    ys = sorted({(a[1], a[3]) for a in pts})
    (x0, u0), (x1, u1) = xs[0], xs[-1]
    (y0, v0), (y1, v1) = ys[0], ys[-1]
    au, av = (u1 - u0) / (x1 - x0), (v1 - v0) / (y1 - y0)
    return {"au": au, "bu": u0 - au * x0, "av": av, "bv": v0 - av * y0, "verts": n}


def sea_patch():
    """游戏大地图海面样片（2026-12-03 本地 220 服截图裁的 300x200），用于把透明图垫在真实海色上自查。"""
    from PIL import Image
    return Image.open(ASSETS / "sea_patch.png").convert("RGB")


def wait_file(path, timeout=120):
    """等文件出现且大小稳定（Edge 无头截图 / Unity ScreenCapture 都是进程返回后才写盘）。"""
    p, last = Path(path), -1
    for _ in range(int(timeout / 0.5)):
        if p.exists() and p.stat().st_size == last and last > 0:
            return True
        last = p.stat().st_size if p.exists() else -1
        time.sleep(0.5)
    return False
