# -*- coding: utf-8 -*-
"""2026-08-28 周蒸馏：把窗口(REPEAT_LOG 第 759-1207 行, 449 条)合并进 LESSONS.md。"""
import re, sys, shutil
sys.stdout.reconfigure(encoding='utf-8')
P = r"C:\ADHD_agent\CodexMemory\errata\LESSONS.md"
shutil.copy(P, P + ".bak-20260828")
L = open(P, encoding='utf-8').read().splitlines()
assert len(L) == 84, len(L)

# ---- 1) 纯计数更新：行号(1-indexed) -> 新尾括号
TAILS = {
 11:"(×57；本周再犯 15)",
 12:"(×29；本周再犯 5)",
 13:"(×63；本周再犯 16，全卡第 4 高频)",
 14:"(×7；本周再犯 2)",
 18:"(×151；本周再犯 73——全卡第 1 高频，已硬拦截，lint 拦下 35 次仍在高频尝试)",
 19:"(×74；本周再犯 5)",
 20:"(×87；本周再犯 39，全卡第 2 高频；2026-08-28 新增硬拦截：表达式括号内嵌 git+分号)",
 21:"(×3；本周再犯 2，已硬拦截)",
 22:"(×22；本周再犯 10，已硬拦截)",
 23:"(×48；本周再犯 26——其中 9 条实为 rg 通配符坑被 errata_add 误挂到本行，看 REPEAT_LOG note)",
 24:"(×33；本周再犯 17，已硬拦截，lint 拦下 5 次)",
 30:"(×30；本周再犯 11)",
 31:"(×8；本周再犯 0)",
 35:"(×13；本周再犯 4)",
 36:"(×15；本周再犯 3)",
 40:"(×29；本周再犯 5)",
 41:"(×3；本周再犯 0)",
 42:"(×4；本周再犯 1)",
 48:"(×12；本周再犯 1)",
 55:"(×15；本周再犯 9)",
 56:"(×7；本周再犯 2)",
 57:"(×2；本周再犯 1)",
 58:"(×2；本周再犯 1)",
 62:"(×3；本周再犯 1)",
 68:"(×14；本周再犯 6)",
 72:"(×18；本周再犯 11，已硬拦截)",
 73:"(×9；本周再犯 2)",
 77:"(×6；本周再犯 0)",
 78:"(×42；本周再犯 20)",
 79:"(×26；本周再犯 12，ConvertFrom-Csv 已硬拦截)",
 80:"(×14；本周再犯 8；2026-08-21 纠正文案)",
 81:"(×24；本周再犯 14)",
 82:"(×44；本周再犯 22)",
 83:"(×34；本周再犯 21)",
 84:"(×5；本周再犯 0)",
}
tail_re = re.compile(r"\(×[^()]*\)\s*$")
for n, new in TAILS.items():
    old = L[n-1]
    assert tail_re.search(old), f"line {n} has no count tail: {old[:60]}"
    L[n-1] = tail_re.sub(new, old)

# ---- 2) 整行改写（含正文修订）
q = chr(39)
L[28] = ("- **rg 路径参数不展开通配符，且 `-g` 必须写在路径之前**："
         f"`rg <pattern> -g {q}*.md{q} <目录>`，禁 `rg pat C:\...\*.md`，也禁 `rg pat <目录> -g {q}*.md{q}`"
         "（-g 与 glob 会被当成文件参数，报 os error 2/123）。(×21；本周再犯 6，已硬拦截；2026-08-28 新增 -g 位置拦截)")
L[29] = L[29].replace("先 `rg --files` 按文件名缩圈",
                      f"先 `rg --files -g {q}*.ext{q} <窄目录>` 按文件名缩圈")
L[53] = L[53].replace("Seedance 先刷新模型列表再判 API 能力。",
    "Seedance 先刷新模型列表再判 API 能力；**git 子命令参数禁跨命令迁移**"
    "（`git restore` 无 `--sparse`，要用 `--ignore-skip-worktree-bits`；`git stash show` 不吃路径参数；"
    "`git lfs fetch` 不接裸分支名/不接 object id）；`jolt_verify.py`/`x3_gm.py`/`verify_transparency`/`unity_prefab_tree.py` "
    "**传 `--help` 会真跑或挂起**，别拿 --help 当探测手段。")
L[53] = L[53].replace("(×16；本周再犯 10，client.py 假接口已硬拦截)",
                      "(×54；本周再犯 45，全卡第 3 高频，client.py 假接口已硬拦截)")

# ---- 3) 新增规则行
INSERTS = {  # 插到该 1-indexed 行之后
 25: ["- **`exec_command` 的 `tty=true` 在本机必失败**：Windows 宿主无法创建统一 PTY，CreateProcessW 报 OS Error -1073283067，"
      "命令**根本没启动**（易误读成脚本报错）。一律走普通管道模式；需要交互式登录的改落成脚本文件或用专用入口。(×1；本周再犯 5，已硬拦截)"],
 76: ["- **Jenkins 构建禁匿名直触**：job/crumb 可匿名读，但 `buildWithParameters` 必须认证——带 crumb 直 POST 一律 403/Authentication required。"
      "唯一入口是 `jolt_verify.py <branch>`（走 172.20.110.33:8901 登录）；代理不可达就明确报「Jenkins 未触发」并以本地导表证据收口，"
      "**禁把旧 lastBuild 当本次成功**。(×1；本周再犯 6，已硬拦截)"],
 84: ["",
      "## 数据平台 / 运营后台",
      "",
      "- **Datain/Trino 账号 `full_access=false` 时只有 v1090 视图权限**：DESCRIBE 原始 `ods.`/`dl.`/`dim.` 表必 Access Denied。"
      "表名改 `v1090.<原schema>_<表名>`（`ods.user_login` → `v1090.ods_user_login`）走 `query_trino.py`；"
      "别传 `--datasource` 让工具自动拼成 `hive.v1090`（报 Schema does not exist），`search_tables` 也没有 `datasource` 参数。(×1；本周再犯 6，已硬拦截)",
      "- **iGame 环境不按 skill 默认值猜**：先解 auth JWT 的 `systemId`（101=prod / 7=dev / 44=beta）并结合目标服判定，"
      "凭证文件（`.igame-auth*.json` / `.igame-credentials-*.json`）**先验存在再执行**（复合命令里探测失败仍会往下跑成 FileNotFoundError）；"
      "接口名按 skill 文档核对，401/接口不存在先查环境与凭证再改调用。(×1；本周再犯 4)"],
}
for n in sorted(INSERTS, reverse=True):
    L[n:n] = INSERTS[n]

# ---- 4) 表头
L[5] = ("> 计数合并（2026-08-11 起）：errata 写入统一走 `scripts\errata_add.py`（机械判重），命中本卡规则的再犯记在 `errata\REPEAT_LOG.jsonl`，"
        "由周五 ClaudeCodexLessonsWeekly 蒸馏任务合并进本卡计数——手动 +1 不再是唯一路径。2026-08-14 合并 271 条，2026-08-21 合并 443 条，"
        "**2026-08-28 周蒸馏已合并 449 条**（窗口=REPEAT_LOG 第 759-1207 行；lesson 108 / lint 42 / errata 再犯 299）："
        "再犯逐条明细一律看 REPEAT_LOG，本卡只留总数。⚠️ errata_add 的机械判重会把新坑挂到措辞相近的旧条目上（本周实测约 1 成错挂），"
        "读高计数行时对一眼 note 再下结论。")
L[6] = ("> 硬拦截升级（2026-08-12 起）：本卡某规则**周再犯≥3 且可正则化 = 提示词管不住**，加进 `~\.codex\hooks\cmd_lint_gate.py` 的 RULES 表"
        "转为 PreToolUse 物理拦截（拦截即自动计数）；已升级：foreach管道 / rg通配符 / call_grfal假参数 / shell_command解构 / 直推dev / "
        "ConvertFrom-Csv读X3TSV / magick误用 / client.py假接口；**2026-08-21 新增**：magick误用、client.py假接口；"
        "**2026-08-28 新增**：exec tty=true、Jenkins匿名直触、Trino原表查询、PS表达式内嵌git、rg的-g位置。")

open(P, 'w', encoding='utf-8', newline='\n').write("\n".join(L) + "\n")
print("LESSONS.md 行数:", len(L))
