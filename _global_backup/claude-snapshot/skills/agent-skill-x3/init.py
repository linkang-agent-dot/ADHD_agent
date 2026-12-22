"""agent_skill 仓库首次进入流程。

跑 `python init.py` 一次即可生成仓库根 .env，所有 skill 共用。

执行顺序：
  1) 已有根 .env → 默认跳过（--force 强制覆盖）
  2) 自动扫描已知散布配置（qa/jira-*/.env、gd/*/config.json 等）→ 抽取已有字段
  3) 自动探测本地路径（X2_CLIENT_PATH 等）
  4) 仍缺失字段交互式询问
  5) 写入根 .env

设计原则：散布配置的迁移是"读不动"——不修改也不删除原文件，只把值搬到根 .env。
"""

from __future__ import annotations

import getpass
import json
import os
import re
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple


# ---------------------------------------------------------------- 仓库根定位

REPO_ROOT = Path(__file__).resolve().parent
ENV_FILE = REPO_ROOT / ".env"
ENV_EXAMPLE = REPO_ROOT / ".env.example"


# ---------------------------------------------------------------- 字段定义

class Field:
    """单个 .env 字段的元信息。"""

    def __init__(
        self,
        key: str,
        prompt: str,
        default: Optional[str] = None,
        secret: bool = False,
        required: bool = False,
        validator=None,
    ):
        self.key = key
        self.prompt = prompt
        self.default = default
        self.secret = secret
        self.required = required
        self.validator = validator


# 字段顺序就是写入 .env 的顺序，分组用 GROUP_HEADER 占位
GROUP_HEADER = "__group__"

FIELDS: List = [
    (GROUP_HEADER, "Jira"),
    Field("JIRA_URL", "Jira 地址", default="https://jira.tap4fun.com/", required=True),
    Field("JIRA_PERSONAL_TOKEN", "Jira Personal Token (PAT)", secret=True, required=True),
    Field("JIRA_USER", "你的 Jira 用户名（git config user.name 通常即是）", required=True),
    Field("JIRA_PROJECT", "默认 Jira 项目 key", default="X2"),

    (GROUP_HEADER, "本地代码仓库路径"),
    Field("X2_CLIENT_PATH", "Unity 客户端工程根（含 Assets/P2/Editor/DisplayKey）"),
    Field("X2_I18N_TSV_DIR", "i18n cn.tsv 所在目录（一般是 X2_CLIENT_PATH/Assets/P2/Config/fo/i18n）"),
    Field("X2GDCONF_PATH", "x2gdconf 仓库根（如已克隆）"),

    (GROUP_HEADER, "GSheet ID"),
    Field("GSHEET_I18N_ID", "1011_x2_i18n 主表 ID", default="1YGVYGjiDxJ2Rx3MEUv4o-xIEzLuG6NL5wW06bisZSyg"),
    Field("GSHEET_BUG_REPORT_ID", "Bug 报告表 ID（jira-bug-creator 用）"),
    Field("GSHEET_BUG_REPORT_WORKSHEET_ID", "Bug 报告 sheet 的 worksheet ID"),

    (GROUP_HEADER, "Datain"),
    Field("DATAIN_API_KEY", "Datain API Key", secret=True),
    Field("DATAIN_API_ENDPOINT", "Datain 查询端点", default="https://datain-api.tap4fun.com/public_api/api/game/data/query"),
    Field("DATAIN_RERANK_URL", "Datain rerank URL"),
    Field("DATAIN_RERANK_MODEL", "Datain rerank 模型", default="bge-reranker-v2-m3"),
    Field("DATAIN_API_KEY_ALT", "Datain 备用 Key（多账号才需要，可留空）", secret=True),

    (GROUP_HEADER, "jira-bug-creator skill 私有"),
    Field("LEADER_PLANNER", "策划组 leader（用户名）"),
    Field("LEADER_UIUX", "UI/UX 组 leader"),
    Field("LEADER_CLIENT", "客户端组 leader"),
    Field("LEADER_SERVER", "服务端组 leader"),
    Field("LEADER_ART", "美术组 leader"),
    Field("DEFAULT_TEST_ASSIGNEE", "默认测试负责人"),
    Field("DEFAULT_REPRODUCE_RATE", "默认复现率", default="Always"),
    Field("JIRA_FIELD_RELATED_FUNCTION", "Jira 自定义字段：关联功能", default="customfield_12901"),
    Field("JIRA_FIELD_BUG_LEVEL", "Jira 自定义字段：Bug 等级", default="customfield_10205"),
    Field("JIRA_FIELD_REPRODUCE_RATE", "Jira 自定义字段：复现率", default="customfield_10028"),
    Field("JIRA_FIELD_EXPECTED_RESULT", "Jira 自定义字段：期望结果", default="customfield_10206"),
    Field("JIRA_FIELD_ACTUAL_RESULT", "Jira 自定义字段：实际结果", default="customfield_10207"),

    (GROUP_HEADER, "x3-svr-hotfix skill（线上服务器热更）"),
    # igame 网关凭据：按环境三套。获取方式：F12 → localStorage.getItem('ark_token')
    Field("X3_IGAME_TOKEN_BETA", "igame beta token（igame-qa.tap4fun.com）", secret=True),
    Field("X3_IGAME_CLIENTID_BETA", "igame beta clientId"),
    Field("X3_IGAME_TOKEN_GOLD", "igame gold token（igame.tap4fun.com，与 beta 不同）", secret=True),
    Field("X3_IGAME_CLIENTID_GOLD", "igame gold clientId"),
    Field("X3_IGAME_TOKEN_DEV", "igame dev token（可选，一般不用于热更）", secret=True),
    Field("X3_IGAME_CLIENTID_DEV", "igame dev clientId（可选）"),
    Field("X3_PROJECT_PATH", "x3-project 本地 clone 路径（改动范围 diff 用）"),
    Field("X3_KADMIN_WEB_TOKEN", "kadmin 前端登录态 token（task-log 用；F12 → localStorage.getItem('token')）", secret=True),
    Field("X3_OOPS_COOKIE", "oops 平台 session cookie（oops-recap 用；F12 → oops.tap4fun.com 的 poker-uid + poker-uid.sig 拼串）", secret=True),
]


# ---------------------------------------------------------------- 散布配置迁移

def _parse_dotenv(path: Path) -> Dict[str, str]:
    out: Dict[str, str] = {}
    if not path.exists():
        return out
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, _, v = line.partition("=")
        v = v.strip()
        if len(v) >= 2 and v[0] == v[-1] and v[0] in ('"', "'"):
            v = v[1:-1]
        out[k.strip()] = v
    return out


def _parse_json(path: Path) -> Dict:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {}


def migrate_from_legacy() -> Tuple[Dict[str, str], List[str]]:
    """从已知散布配置位置抽取字段，返回 (values, source_log)。

    每条 source_log 是给用户看的"我从哪里读到了什么"的解释。
    """
    values: Dict[str, str] = {}
    log: List[str] = []

    # 1) qa/jira-integration/.env.jira
    p = REPO_ROOT / "qa" / "jira-integration" / ".env.jira"
    d = _parse_dotenv(p)
    if d:
        log.append(f"  ✓ {p.relative_to(REPO_ROOT)}")
        for k in ("JIRA_URL", "JIRA_PERSONAL_TOKEN"):
            if k in d:
                values[k] = d[k]

    # 2) qa/jira-bug-creator/.env
    p = REPO_ROOT / "qa" / "jira-bug-creator" / ".env"
    d = _parse_dotenv(p)
    if d:
        log.append(f"  ✓ {p.relative_to(REPO_ROOT)}")
        for k in ("JIRA_URL", "JIRA_PERSONAL_TOKEN", "JIRA_PROJECT",
                  "LEADER_PLANNER", "LEADER_UIUX", "LEADER_CLIENT",
                  "LEADER_SERVER", "LEADER_ART", "DEFAULT_TEST_ASSIGNEE",
                  "DEFAULT_REPRODUCE_RATE", "JIRA_FIELD_RELATED_FUNCTION",
                  "JIRA_FIELD_BUG_LEVEL", "JIRA_FIELD_REPRODUCE_RATE",
                  "JIRA_FIELD_EXPECTED_RESULT", "JIRA_FIELD_ACTUAL_RESULT"):
            if k in d and k not in values:
                values[k] = d[k]
        # 字段重命名: SHEET_SPREADSHEET_ID → GSHEET_BUG_REPORT_ID
        if "SHEET_SPREADSHEET_ID" in d:
            values["GSHEET_BUG_REPORT_ID"] = d["SHEET_SPREADSHEET_ID"]
        if "SHEET_WORKSHEET_ID" in d:
            values["GSHEET_BUG_REPORT_WORKSHEET_ID"] = d["SHEET_WORKSHEET_ID"]

    # 3) gd/config-sync-dispatcher/.local-user-config.json
    p = REPO_ROOT / "gd" / "config-sync-dispatcher" / ".local-user-config.json"
    d = _parse_json(p)
    if d:
        log.append(f"  ✓ {p.relative_to(REPO_ROOT)}")
        if "gdconf_local_path" in d:
            values["X2GDCONF_PATH"] = d["gdconf_local_path"]

    # 4) gd/x2-dk-manager/.local-user-config.json
    p = REPO_ROOT / "gd" / "x2-dk-manager" / ".local-user-config.json"
    d = _parse_json(p)
    if d:
        log.append(f"  ✓ {p.relative_to(REPO_ROOT)}")
        if "unity_client_path" in d:
            values["X2_CLIENT_PATH"] = d["unity_client_path"]

    # 5) gd/datain-query/config.json
    p = REPO_ROOT / "gd" / "datain-query" / "config.json"
    d = _parse_json(p)
    if d:
        log.append(f"  ✓ {p.relative_to(REPO_ROOT)}")
        for src, dst in [("api_key", "DATAIN_API_KEY"),
                         ("api_endpoint", "DATAIN_API_ENDPOINT"),
                         ("rerank_url", "DATAIN_RERANK_URL"),
                         ("rerank_model", "DATAIN_RERANK_MODEL")]:
            if src in d:
                values[dst] = str(d[src])

    # 6) gd/new-server-monitor/user_config.json (备用 datain key)
    p = REPO_ROOT / "gd" / "new-server-monitor" / "user_config.json"
    d = _parse_json(p)
    if d:
        log.append(f"  ✓ {p.relative_to(REPO_ROOT)}")
        if "datain_api_key" in d and "DATAIN_API_KEY" in values:
            # 主 key 已有 → 这条作为备用
            if d["datain_api_key"] != values["DATAIN_API_KEY"]:
                values["DATAIN_API_KEY_ALT"] = d["datain_api_key"]
        elif "datain_api_key" in d:
            values["DATAIN_API_KEY"] = d["datain_api_key"]

    # 7) gd/i18n-repackage 脚本里硬编码的 SPREADSHEET_ID
    for script_name in ("phase1_scan.py", "phase3_write.py"):
        p = REPO_ROOT / "gd" / "i18n-repackage" / "scripts" / script_name
        if p.exists():
            content = p.read_text(encoding="utf-8")
            m = re.search(r'SPREADSHEET_ID\s*=\s*["\']([\w-]+)["\']', content)
            if m and "GSHEET_I18N_ID" not in values:
                values["GSHEET_I18N_ID"] = m.group(1)
                log.append(f"  ✓ {p.relative_to(REPO_ROOT)} (硬编码 SPREADSHEET_ID)")
                break

    # 8) ~/.igame-credentials.json → X3_IGAME_TOKEN_* / X3_IGAME_CLIENTID_*
    #    (x3-svr-hotfix skill 早期版本用这个 json 存 igame 凭据,已废弃改走 .env)
    p = Path.home() / ".igame-credentials.json"
    d = _parse_json(p)
    if d:
        log.append(f"  ✓ {p} (legacy igame 凭据)")
        # 早期版本约定:顶层 token/clientId 视为 beta;gold 段单独放
        if "token" in d and "X3_IGAME_TOKEN_BETA" not in values:
            values["X3_IGAME_TOKEN_BETA"] = d["token"]
        if "clientId" in d and "X3_IGAME_CLIENTID_BETA" not in values:
            values["X3_IGAME_CLIENTID_BETA"] = d["clientId"]
        g = d.get("gold") or {}
        if g.get("token") and "X3_IGAME_TOKEN_GOLD" not in values:
            values["X3_IGAME_TOKEN_GOLD"] = g["token"]
        if g.get("clientId") and "X3_IGAME_CLIENTID_GOLD" not in values:
            values["X3_IGAME_CLIENTID_GOLD"] = g["clientId"]

    # 9) git config user.name → JIRA_USER 默认猜测
    if "JIRA_USER" not in values:
        try:
            import subprocess
            r = subprocess.run(["git", "config", "user.name"],
                               capture_output=True, text=True, cwd=str(REPO_ROOT))
            if r.returncode == 0 and r.stdout.strip():
                values["JIRA_USER"] = r.stdout.strip()
                log.append(f"  ✓ git config user.name → JIRA_USER")
        except Exception:
            pass

    return values, log


# ---------------------------------------------------------------- 自动探测路径

def detect_x2_client(existing: Optional[str]) -> Optional[str]:
    """探测 Unity 客户端工程路径（含 Assets/P2/Editor/DisplayKey）。"""
    marker = Path("Assets") / "P2" / "Editor" / "DisplayKey"

    def is_valid(p: str) -> bool:
        return bool(p) and (Path(p) / marker).is_dir()

    if existing and is_valid(existing):
        return existing
    candidates = [
        r"E:\x2client\client", r"D:\x2client\client", r"C:\x2client\client",
        r"D:\UGit\x2client\client", r"C:\UGit\x2client\client", r"E:\UGit\x2client\client",
        r"D:\Git\x2client\client", r"C:\Git\x2client\client",
        r"D:\Projects\x2client\client", r"C:\Projects\x2client\client",
    ]
    for c in candidates:
        if is_valid(c):
            return c
    return None


def detect_i18n_tsv_dir(client_path: Optional[str]) -> Optional[str]:
    if not client_path:
        return None
    p = Path(client_path) / "Assets" / "P2" / "Config" / "fo" / "i18n"
    return str(p) if p.is_dir() else None


def detect_x2gdconf(existing: Optional[str]) -> Optional[str]:
    """探测 x2gdconf 仓库路径。"""
    def is_valid(p: str) -> bool:
        return bool(p) and (Path(p) / ".git").exists()

    if existing and is_valid(existing):
        return existing
    candidates = [
        Path.home() / "x2gdconf",
        Path(r"D:\x2gdconf"),
        Path(r"C:\x2gdconf"),
        Path(r"E:\x2gdconf"),
    ]
    for c in candidates:
        if is_valid(str(c)):
            return str(c)
    return None


def detect_x3_project(existing: Optional[str]) -> Optional[str]:
    """探测 x3-project 仓库路径(.git 存在 + 有 server/ 目录)。"""
    def is_valid(p: str) -> bool:
        return bool(p) and (Path(p) / ".git").exists() and (Path(p) / "server").is_dir()

    if existing and is_valid(existing):
        return existing
    candidates = [
        Path(r"E:\x3-project"), Path(r"D:\x3-project"), Path(r"C:\x3-project"),
        Path.home() / "x3-project",
    ]
    for c in candidates:
        if is_valid(str(c)):
            return str(c)
    return None


def auto_detect(values: Dict[str, str]) -> List[str]:
    log: List[str] = []
    p = detect_x2_client(values.get("X2_CLIENT_PATH"))
    if p and p != values.get("X2_CLIENT_PATH"):
        values["X2_CLIENT_PATH"] = p
        log.append(f"  ✓ X2_CLIENT_PATH = {p}")
    p = detect_i18n_tsv_dir(values.get("X2_CLIENT_PATH"))
    if p and p != values.get("X2_I18N_TSV_DIR"):
        values["X2_I18N_TSV_DIR"] = p
        log.append(f"  ✓ X2_I18N_TSV_DIR = {p}")
    p = detect_x2gdconf(values.get("X2GDCONF_PATH"))
    if p and p != values.get("X2GDCONF_PATH"):
        values["X2GDCONF_PATH"] = p
        log.append(f"  ✓ X2GDCONF_PATH = {p}")
    p = detect_x3_project(values.get("X3_PROJECT_PATH"))
    if p and p != values.get("X3_PROJECT_PATH"):
        values["X3_PROJECT_PATH"] = p
        log.append(f"  ✓ X3_PROJECT_PATH = {p}")
    return log


# ---------------------------------------------------------------- 交互式询问

def ask(field: Field, current: Optional[str]) -> str:
    """询问单个字段；current 是已有值（迁移/探测来的），用户回车即接受。"""
    label = field.prompt
    hint = ""
    if current:
        # 已有值：脱敏显示后让用户回车确认
        if field.secret:
            hint = f" [已有: {current[:4]}***{current[-2:] if len(current) > 6 else ''}]"
        else:
            hint = f" [已有: {current}]"
    elif field.default:
        hint = f" [默认: {field.default}]"

    while True:
        try:
            if field.secret and not current:
                val = getpass.getpass(f"  {field.key} - {label}{hint}: ").strip()
            else:
                val = input(f"  {field.key} - {label}{hint}: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\n[!] 已取消。")
            sys.exit(1)

        if not val:
            val = current or field.default or ""

        if field.required and not val:
            print(f"      [!] {field.key} 是必填项")
            continue
        if field.validator and val:
            err = field.validator(val)
            if err:
                print(f"      [!] {err}")
                continue
        return val


# ---------------------------------------------------------------- 写入 .env

def write_env(values: Dict[str, str]) -> None:
    lines = ["# agent_skill 用户配置（init.py 生成）",
             "# 不要提交到 git（已在 .gitignore）",
             ""]
    for item in FIELDS:
        if isinstance(item, tuple) and item[0] == GROUP_HEADER:
            lines.append(f"# ===================== {item[1]} =====================")
            continue
        v = values.get(item.key, "")
        lines.append(f"{item.key}={v}")
    lines.append("")
    ENV_FILE.write_text("\n".join(lines), encoding="utf-8")


# ---------------------------------------------------------------- 主流程

def main() -> int:
    force = "--force" in sys.argv
    quiet = "--quiet" in sys.argv  # 仅迁移+探测，不交互

    print(f"[init] 仓库根: {REPO_ROOT}")

    if ENV_FILE.exists() and not force:
        print(f"[init] {ENV_FILE.name} 已存在，跳过。")
        print(f"       如需重新初始化：python init.py --force")
        return 0

    if not ENV_EXAMPLE.exists():
        print(f"[init] [!] 缺少模板 {ENV_EXAMPLE.name}，无法初始化。")
        return 1

    print(f"\n[1/4] 从已有散布配置迁移字段...")
    values, log = migrate_from_legacy()
    if log:
        for line in log:
            print(line)
    else:
        print("  (没有找到散布配置，全量交互配置)")

    print(f"\n[2/4] 自动探测本地路径...")
    detect_log = auto_detect(values)
    if detect_log:
        for line in detect_log:
            print(line)
    else:
        print("  (未自动探测到路径，等用户输入)")

    if quiet:
        print(f"\n[3/4] --quiet 模式：跳过交互。")
    else:
        print(f"\n[3/4] 缺失字段交互询问（直接回车 = 接受方括号内的现值/默认值）...")
        for item in FIELDS:
            if isinstance(item, tuple):
                print(f"\n--- {item[1]} ---")
                continue
            values[item.key] = ask(item, values.get(item.key))

    print(f"\n[4/4] 写入 {ENV_FILE.name}...")
    write_env(values)
    print(f"  ✓ {ENV_FILE}")

    print(f"\n完成。后续 skill 都会自动读这个文件。")
    print(f"如要看当前内容（脱敏）：python scripts/lib/user_env.py")
    return 0


if __name__ == "__main__":
    sys.exit(main())
