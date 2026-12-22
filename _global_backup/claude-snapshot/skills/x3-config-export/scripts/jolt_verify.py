# -*- coding: utf-8 -*-
"""触发 Jenkins X3导配置 并自动验证构建结果。

用法: python jolt_verify.py <branch>

流程: jolt.exe 触发 -> 解析队列URL -> 轮询队列拿 build 号 -> 轮询构建到结束
     -> 打印 SUCCESS/FAILURE + 分支 + console 末尾关键行。

退出码: 0=SUCCESS, 2=FAILURE, 3=超时/无法判定, 1=触发异常。

☠☠ 2026-09-22 实摔：**手动触发默认会读到已废弃的老仓，导表等于白跑**
job 有个 `config_source` 参数（2026-09-18 加的双来源分流开关）：
    auto(默认) = 按 `repo` 参数自动判定 / old = 强制老仓 x3/gdconfig / new = 强制代码仓内 gdconfig
- **webhook 触发**（x3-project push 自动触发 dev/master/qa）带 `repo='x3/x3-project'`
  ⇒ auto 判成 **new**，读 `client_master/gdconfig`，正确。
- **jolt.exe 手动触发**（本脚本）命令里只有 `branch=`/`code_branch=`，**没有 `repo`**
  ⇒ auto 回落成 **old**，读 `git@git.tap4fun.com:x3/gdconfig.git`
  —— 那个仓 2026-09-22 已被用户明令禁用、内容停在 09-21，与真源已分叉 1789 行。
  实测 build #65：配置改动明明已合进 x3-project/dev_festival，导表却读老仓，产物里全是旧值。
- ⚠️ **`dev_festival` 等节日分支没有 webhook**（近 40 次构建里 branch=dev_festival 只有手动那一条）
  ⇒ 节日分支**只能手动导**，正好全中这个坑。

⇒ 本脚本会**默认附加 `config_source=new`**（真源已迁 x3-project 子树），
   要回老仓行为就显式传 `config_source=old`。
   ⚠️ **但 jolt.exe 是否真透传这个 kv 尚未验证**：它对不认识的参数静默忽略（先例：裸 `force` 被吞）。
   2026-09-22 带该参数触发过一次，jolt 输出为空、队列里没出现对应构建 ⇒ 大概率被吞。
   **别把它当已解决**；真正的修要么 CI 侧把 job 的 `config_source` 默认值改成 new、
   要么让 jolt 的触发命令带上 `repo`。判据 = 构建 parameters 里能看到 `config_source=new`。

## ✅ 真正能自己验的那条线：本地导表（这才是「改对了没」的判据）
产物归 CI，但**配置表本身对不对，靠本地跑一遍**（CLAUDE.md 合并铁律③）：

    cd C:\\x3-project\\gdconfig\\Tools\\table_exporter
    python ExportTable.py          # 读 ../../tsv，输出 ../../temp_dev（被 .gitignore，不提交）

- ☠ **别用 `export_table.bat`**：它会先跑 `scripts\\pull_if_behind.py` 自动 `git pull`，
  主仓常挂着几百个在途改动，不该让它动工作区；直接跑 .py。
- ☠ **别用 `python ExportTable.py | tail -40; echo $?`** 判成败——管道里 `$?` 是 `tail` 的退出码。
  要么不接管道，要么按下面的产物判据。
- ✅ **成功三签名**：`protoc 编译成功` / `generate localization bytes success.` / `MD5 values generated`
- ✅ **最硬的判据是解产物**（不开 Unity）：
      python <skill>\\scripts\\decode_protogen_reward.py <仓>\\gdconfig\\temp_dev\\ProtoGen\\Reward.bytes <RewardID...>
  非 Reward 表看 `temp_dev\\data\\<表名>Data.py`（纯文本，可直接 grep 字段值）。
  2026-09-22 实证：改完 `Reward 16104848` 后产物里 `15901348` 组确实含 `(8501001, 240)`。
"""
from __future__ import annotations
import sys, re, time, json, ssl, subprocess
import urllib.request

sys.stdout.reconfigure(encoding="utf-8")

import os

JOLT = r"C:\x3-project\Tools\Jolt\jolt.exe"
POLL_SEC = 15
# 排队/构建等待上限（分钟），可用环境变量覆盖：JOLT_QUEUE_MIN / JOLT_BUILD_MIN
QUEUE_POLLS = int(float(os.environ.get("JOLT_QUEUE_MIN", "40")) * 60 / POLL_SEC)
BUILD_POLLS = int(float(os.environ.get("JOLT_BUILD_MIN", "20")) * 60 / POLL_SEC)
JOB = "http://172.20.110.29:8080/job/X3%E5%AF%BC%E9%85%8D%E7%BD%AE/"
CTX = ssl.create_default_context()
CTX.check_hostname = False
CTX.verify_mode = ssl.CERT_NONE


def get_json(url: str):
    with urllib.request.urlopen(url, context=CTX, timeout=30) as r:
        return json.loads(r.read().decode("utf-8", "replace"))


def get_text(url: str) -> str:
    with urllib.request.urlopen(url, context=CTX, timeout=30) as r:
        return r.read().decode("utf-8", "replace")


def trigger(branch: str, extra=None, code_branch: str | None = None) -> str:
    """跑 jolt，返回原始输出(GBK 解码)。

    extra: 额外透传给 Jenkins buildWithParameters 的 kv 列表，如 ['skip_check=true']。
    用于列变化确认重导（CheckColumn.py 的 skip_check 开关）等需带外参数的场景。

    code_branch: **客户端仓(x3-project)的分支名**，默认跟 branch 同名。
    ☠ 2026-09-07 踩坑：job 是两段式——先在 gdconfig 里 checkout `branch`，
    再在 `/data/export_table/x3/client_master` 里 checkout `code_branch`，
    **client 侧找不到同名分支就 `exit -1`、整个构建 FAILURE**（报
    `client remote branch does not exist: <名>`），此时 gdconfig 侧其实已经切好了、
    导表压根没跑。两仓分支同名时无感（换皮活常这么开），**分支名不同就必须显式传**。
    """
    cb = code_branch or branch
    extra_str = (" " + " ".join(extra)) if extra else ""
    p = subprocess.Popen([JOLT], stdin=subprocess.PIPE,
                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    out, _ = p.communicate(f"excel branch={branch} code_branch={cb}{extra_str}\nexit\n".encode("utf-8"), timeout=600)
    try:
        return out.decode("gbk")
    except UnicodeDecodeError:
        return out.decode("utf-8", "replace")


def main():
    branch = sys.argv[1] if len(sys.argv) > 1 else "dev-summer-love-song"
    rest = sys.argv[2:]
    # 2026-09-14 踩坑：`jolt_verify.py --help` 会把 "--help" 当分支名真的触发一次 Jenkins 构建（branch=--help）。
    # 任何以 "-" 开头的首参一律当成看用法，不触发。
    if branch.startswith("-"):
        print(__doc__)
        print("示例: python jolt_verify.py feature/xxx --code-branch dev_festival")
        sys.exit(1)
    # --code-branch <名>：客户端仓分支名与配置仓不同时必须传（见 trigger() 注释）
    code_branch = None
    if "--code-branch" in rest:
        i = rest.index("--code-branch")
        code_branch = rest[i + 1]
        rest = rest[:i] + rest[i + 2:]
    # --trigger-only：只触发、打印队列项就退出，不做后面 10~20 分钟的轮询。
    # ☠ 2026-09-09 起加：Agent 侧跑本脚本常被外层 600s timeout 杀掉（exit 143、输出空），
    # 看着像失败其实 Jenkins 上构建好好地在跑，重跑只会多排一个构建、更容易撞 git push 竞争。
    # 用法 = `jolt_verify.py <分支> --trigger-only` 拿到 queue id，再自己按需轮询：
    #   GET http://172.20.110.29:8080/queue/item/<qid>/api/json      -> executable.number 拿 build 号
    #   GET <JOB>/<n>/api/json?tree=result,building,duration          -> 轮询到 building=false
    trigger_only = "--trigger-only" in rest
    if trigger_only:
        rest = [x for x in rest if x != "--trigger-only"]
    extra = rest  # 形如 skip_check=true，透传给 jolt excel 命令
    # ☠ 手动触发不带 repo => job 的 config_source=auto 会回落成 old、读已废弃的老仓（见模块 docstring）。
    #   真源已迁 x3-project/gdconfig 子树，所以默认补 new；显式传 config_source=xxx 时尊重调用方。
    if not any(str(x).startswith("config_source=") for x in extra):
        extra = list(extra) + ["config_source=new"]
        print("[i] 已附加 config_source=new（手动触发的 auto 会回落 old、读废弃老仓，见 docstring）。"
              "⚠️ **jolt.exe 是否真的透传这个 kv 尚未验证**——它对不认识的参数会静默忽略"
              "（先例：裸 `force` 被当无效参数吞掉）。判据=构建的 parameters 里出现 config_source=new，"
              "或 console 打出 `FLOW=new`；没出现就说明这条没生效，得让 CI 侧改 job 默认值。")
    print(f"[1/3] 触发导表 branch={branch} code_branch={code_branch or branch} "
          f"extra={extra or '-'} ...")
    text = trigger(branch, extra, code_branch)
    print(text.strip())

    m = re.search(r"/queue/item/(\d+)/", text)
    if not m:
        # 触发失败(已在队列/执行中) —— 退回看 lastBuild
        print("[!] 未拿到新队列项（可能已有构建在跑）。查 lastBuild 状态...")
        try:
            lb = get_json(JOB + "lastBuild/api/json?tree=number,result,building")
            print(f"    lastBuild #{lb.get('number')} building={lb.get('building')} result={lb.get('result')}")
        except Exception as e:
            print(f"    查询失败: {e}")
        return 3

    qid = m.group(1)
    if trigger_only:
        print(f"[trigger-only] 已入队，队列项 {qid}。"
              f"轮询：http://172.20.110.29:8080/queue/item/{qid}/api/json -> executable.number")
        return 0
    print(f"[2/3] 队列项 {qid}，等待分配 build 号 ...")
    build_url = None
    # 节日期这个 job 常年有别人的构建在跑，排队 20~30min 是常态 ⇒ 别只等 10min，
    # 否则脚本报「等待 build 号超时」而实际上任务好好地在队列里（2026-09-08 实证）。
    for _ in range(QUEUE_POLLS):  # 默认 ~40min 排队，可用 JOLT_QUEUE_MIN 覆盖
        try:
            q = get_json(f"http://172.20.110.29:8080/queue/item/{qid}/api/json")
        except Exception:
            time.sleep(POLL_SEC); continue
        if q.get("cancelled"):
            print("[x] 队列项被取消"); return 3
        ex = q.get("executable")
        if ex and ex.get("number"):
            build_url = ex["url"]
            print(f"    -> build #{ex['number']}  {build_url}")
            break
        time.sleep(POLL_SEC)
    if not build_url:
        print("[!] 等待 build 号超时"); return 3

    print("[3/3] 轮询构建 ...")
    result = None
    for _ in range(BUILD_POLLS):  # 默认 ~20min 构建，可用 JOLT_BUILD_MIN 覆盖
        try:
            b = get_json(build_url + "api/json?tree=number,result,building,duration")
        except Exception:
            time.sleep(POLL_SEC); continue
        if not b.get("building") and b.get("result"):
            result = b["result"]; break
        time.sleep(POLL_SEC)
    if result is None:
        print("[!] 构建轮询超时，去 Jenkins 看："+build_url); return 3

    # 取 console 末尾关键行 + 分支确认
    branch_line = finish_line = ""
    tail_lines = []
    diagnosis = ""
    try:
        lines = get_text(build_url + "consoleText").splitlines()
        tail_lines = [l.rstrip() for l in lines[-25:]]
        for l in lines:
            if "branch=" in l: branch_line = l.strip()
            if re.search(r"Finished|FAILURE|marked build", l): finish_line = l.strip()
        # ☠ 最常见的假 FAILURE：MR 已合、源分支被删（开 MR 带了 remove_source_branch），
        #    job 的 `git fetch origin $CONFIG_BRANCH` 拉不到 ref 就挂。console 里**搜不到任何
        #    error/exception**，只有最后 3 行是线索 ⇒ 这里直接给出结论和改跑法，别让人去 grep error。
        joined = "\n".join(lines[-40:])
        m2 = re.search(r"Couldn't find remote ref (\S+)", joined)
        if m2:
            gone = m2.group(1)
            m3 = re.search(r"Merge branch '%s' into '(\S+?)'" % re.escape(gone), joined)
            tgt = m3.group(1) if m3 else "<目标分支>"
            diagnosis = (
                f"🔎 不是配置问题：分支 `{gone}` 在远端已不存在 —— 它的 MR 已经被合进 `{tgt}`，"
                f"源分支随之删除（开 MR 带了 remove_source_branch）。\n"
                f"   改在目标分支上重跑即可（配置已经在里面了）：\n"
                f"     python jolt_verify.py {tgt}"
                + (f" --code-branch {code_branch}" if code_branch else "")
            )
    except Exception:
        pass

    # bytes 有没有真推到 client 仓（2026-09-10 加）
    # ☠ 「构建 SUCCESS」≠「玩家/工程拿到新 bytes」：job 导完 bytes 后还有一段
    #    git commit → git lfs push → git push origin HEAD:<code_branch>，那段挂了照样可能 SUCCESS
    #    （2026-09-09 月影华裳就出现过 SUCCESS 但 dev_festival 缺导表产物、只能手动补提交）。
    #    所以把 push 的 sha 区间抓出来当收据，别只看 Finished: SUCCESS。
    push_line = lfs_line = commit_line = ""
    try:
        for l in lines:
            s = l.strip()
            if re.search(r"^\s*[0-9a-f]{7,40}\.\.[0-9a-f]{7,40}\s+HEAD ->", s): push_line = s
            elif "Uploading LFS objects" in s and "100%" in s: lfs_line = s
            elif re.match(r"^\[\S+ [0-9a-f]{7,40}\]", s): commit_line = s
    except Exception:
        pass

    print("\n" + "=" * 48)
    print(f"构建结果: {result}")
    if branch_line: print(f"分支: {branch_line}")
    if finish_line: print(f"结尾: {finish_line}")
    print("构建URL: " + build_url)
    if result == "SUCCESS":
        if push_line:
            print("-" * 48)
            print(f"✅ bytes 已推 client 仓: {push_line}")
            if lfs_line: print(f"   LFS: {lfs_line}")
            if commit_line: print(f"   commit: {commit_line[:110]}")
            print("   ⚠️ 该 commit 的 message 是拿 gdconfig 累积 commit log 拼的，"
                  "首条是这批积压里最早那个案子的名字，跟本次内容无关——判归属看上面的 sha 区间。")
        else:
            print("-" * 48)
            print("🔴 构建 SUCCESS 但 console 里**没找到 `<sha>..<sha> HEAD ->` 推送行** —— "
                  "bytes 可能没进 client 仓。\n"
                  "   去 client 仓核：git log origin/<code_branch> -3 -- "
                  "client/Assets/Res/Config/ProtoGen\n"
                  "   若确实缺，按 memory reference_x3_tsv_export_migration「加列必须连导表产物一起提交」手动补提交。")
    if result != "SUCCESS":
        if diagnosis:
            print("-" * 48)
            print(diagnosis)
        # FAILURE 的真报错常常只在末尾几行、且不含 error/exception 字样 ⇒ 一律把尾巴打出来
        if tail_lines:
            print("-" * 48)
            print("console 末尾 25 行：")
            for l in tail_lines:
                print("  " + l[:200])
    print("=" * 48)
    return 0 if result == "SUCCESS" else 2


if __name__ == "__main__":
    sys.exit(main())
