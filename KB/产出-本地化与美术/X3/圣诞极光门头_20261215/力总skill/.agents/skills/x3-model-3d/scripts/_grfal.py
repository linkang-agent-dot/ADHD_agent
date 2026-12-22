# -*- coding: utf-8 -*-
"""GRFal 调用公共件：定位 call_grfal.py、同步调用、从返回里收 URL、下载。

定位顺序：环境变量 GRFAL_CALL_SCRIPT → 用户级技能目录（~/.claude/skills、~/.agents/skills、~/.codex/skills）
下的 grfal-api-full / grfal-api 的 scripts/call_grfal.py。都找不到就报错，不猜路径。
"""
import json
import os
import subprocess
import sys
import urllib.request
from pathlib import Path


def grfal_script():
    configured = os.environ.get("GRFAL_CALL_SCRIPT")
    if configured:
        p = Path(configured).expanduser()
        if not p.is_file():
            raise SystemExit("GRFAL_CALL_SCRIPT 指向的文件不存在: %s" % p)
        return str(p.resolve())
    home = Path.home()
    roots = [Path(os.environ.get("CLAUDE_CONFIG_DIR") or home / ".claude") / "skills", home / ".agents" / "skills",
             Path(os.environ.get("CODEX_HOME") or home / ".codex") / "skills"]
    for root in roots:
        for name in ("grfal-api-full", "grfal-api"):
            p = root / name / "scripts" / "call_grfal.py"
            if p.is_file():
                return str(p.resolve())
    raise SystemExit("找不到 call_grfal.py：装 grfal-api 技能，或设环境变量 GRFAL_CALL_SCRIPT 指向它")


def call(tool, params, files=(), timeout=3600):
    """同步调用一个 GRFal 工具。files = [(参数名, 本地路径), ...]，由 call_grfal 上传后填进对应参数。"""
    cmd = [sys.executable, grfal_script(), "--tool", tool, "--params", json.dumps(params), "--sync", "--timeout", str(timeout)]
    for k, f in files:
        cmd += ["--file", k + "=" + f]
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="ignore",
                       env=dict(os.environ, PYTHONIOENCODING="utf-8"))
    txt = p.stdout.strip()
    try:
        return json.loads(txt[txt.index("{"):])
    except Exception:
        return {"error": txt[-800:] + p.stderr[-800:]}


def urls(j):
    """按出现顺序收集返回 result 里的全部 http 链接。"""
    out = []

    def walk(x):
        if isinstance(x, str) and x.startswith("http"):
            out.append(x)
        elif isinstance(x, list):
            for y in x:
                walk(y)
        elif isinstance(x, dict):
            for y in x.values():
                walk(y)

    walk(j.get("result"))
    return out


def download(url, dst):
    os.makedirs(os.path.dirname(os.path.abspath(dst)), exist_ok=True)
    urllib.request.urlretrieve(url, dst)
    return dst


def ext_of(url, default=".bin"):
    return os.path.splitext(url.split("?")[0])[1] or default
