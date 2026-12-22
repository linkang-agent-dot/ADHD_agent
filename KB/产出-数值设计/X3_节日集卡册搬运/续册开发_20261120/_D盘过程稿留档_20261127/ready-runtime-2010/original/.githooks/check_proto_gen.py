#!/usr/bin/env python3
"""协议生成代码一致性检查：提交的协议 .cs 必须 == 生成器对当前 .proto 的输出。

为什么要有这道闸（2026-09-23 事故）：09-01 生成器改版后，仍有分支带着旧生成器产物；
git 文本合并不报冲突，新旧两套注册块叠在同一文件里，57 条 Hotfix 消息只在客户端分支
注册、服务端漏注册（事故静态分析，未起服实测；修复 44c1e108b53），服务端解码失败时静默丢弃。合并无冲突、编译不报错、客户端正常 —— 没有任何环节
能发现。另有手改生成 .cs 未重新生成的案例（mecha.cs 字段顺序）。

判据只有一条：把源（index / 指定 ref）里的 .proto 导到临时目录，用 ProtogenCli 重新生成，
与源里提交的产物逐文件比对。**不自己解析生成代码的结构** —— 事故调查中手写比对脚本
两度误判（没模拟 #if/#else、没识别 nameof 参数），生成器本身才是唯一可信的判据。
生成器是幂等的：MESSAGE_VERSION 只在 MD5 变化时 +1（ProtogenCore.WriteMessageVersion），
所以干净的提交重新生成必然 0 差异（2026-09-23 实测 origin/master 0 差异）。

输出路径不写死，从源里的 ProtobufConfig.cs / GameConfig.cs 解析 —— 改输出目录后
闸门不会静默失效。

用法：
  --staged                 以 index 为源，只在暂存区命中相关路径时检查（pre-commit）
  --range A..B             以 B 为源，只在 A..B 改动命中相关路径时检查（post-merge）
  --ref REF --all          以 REF 为源，无条件检查（CI / 手工全量）
  --report-only            不一致也返回 0（只打印）

⚠️ 生成器本身取自**工作区**（dotnet run 编译的是当前检出的 ProtogenCli 与其 link 的源文件），
所以 --ref / --range 只对「当前检出的版本」有意义；拿它回放历史提交会把历次生成器改版全算成
不一致（2026-09-23 实测回放 475f8f67cd9 报 229 个文件，大半是生成器版本差）。
--staged 同理：生成器源码只暂存了一部分时，用的是工作区版本而非暂存区版本。

退出码：0 一致 / 未命中 / 闸自身不可用；1 不一致。
"""

import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile

TAG = "[proto-gen]"

GAME_CONFIG = "client/Assets/TFWConfig/GameConfig.cs"
PROTOBUF_CONFIG = "client/Assets/TFWConfig/ProtobufConfig.cs"
PROTOGEN_CORE = "client/Assets/TFWCore/Editor/ProtogenCore.cs"
PROTOGEN_CLI = "server/Tools/ProtogenCli/ProtogenCli.csproj"
CLIENT = "client/"

OUTPUT_DIR_KEYS = ("FirstPackFrameworkProtoCSFileDir", "FrameworkProtoCSFileDir", "ProtoCSFileDir", "HotfixProtoCSFileDir")

# 只可能来自旧生成器（09-01 前）的注册行；新生成器只输出 Reg(...)，兼容层里的
# RegisterType(metaName, ...) 不带引号字面量，不会误中。
LEGACY_REGISTER = 'ProtoBuf.PType.RegisterType("cspb'


def git(*args, check=True):
    r = subprocess.run(["git", *args], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if check and r.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} 失败: {r.stderr.decode('utf-8', 'replace').strip()}")
    return r.stdout


class Source:
    """统一读取 index（ref=None）或某个 commit 的文件。"""

    def __init__(self, ref):
        self.ref = ref
        if ref is None:
            out = git("ls-files", "-z", "--", "client/")
        else:
            out = git("ls-tree", "-r", "-z", "--name-only", ref, "--", "client/")
        self.files = set(p for p in out.decode("utf-8").split("\0") if p)

    def read(self, path):
        obj = f":{path}" if self.ref is None else f"{self.ref}:{path}"
        return git("show", obj)

    def list_dir(self, directory, suffix):
        prefix = directory.rstrip("/") + "/"
        return sorted(p for p in self.files if p.startswith(prefix) and "/" not in p[len(prefix):] and p.endswith(suffix))


def parse_consts(text, known):
    """解析 `public static readonly string X = $"{A.B.C}..."` 形式的常量，按已知常量展开插值。"""
    result = {}
    for name, value in re.findall(r'static\s+readonly\s+string\s+(\w+)\s*=\s*\$?"([^"]*)"\s*;', text):
        def expand(m):
            key = m.group(1).split(".")[-1]
            return result.get(key, known.get(key, m.group(0)))
        result[name] = re.sub(r"\{([\w\.]+)\}", expand, value)
    return result


def resolve_paths(src):
    game = parse_consts(src.read(GAME_CONFIG).decode("utf-8-sig"), {})
    proto = parse_consts(src.read(PROTOBUF_CONFIG).decode("utf-8-sig"), game)
    missing = [k for k in OUTPUT_DIR_KEYS + ("ProtoDefinitionFileDir", "VersionPath") if k not in proto or "{" in proto[k]]
    if missing:
        raise RuntimeError(f"无法从 {PROTOBUF_CONFIG} 解析路径常量: {', '.join(missing)}")
    return {
        "proto_dir": CLIENT + proto["ProtoDefinitionFileDir"].rstrip("/"),
        "output_dirs": [CLIENT + proto[k].rstrip("/") for k in OUTPUT_DIR_KEYS],
        "version": CLIENT + proto["VersionPath"],
    }


def is_generator_source(path):
    return (path in (GAME_CONFIG, PROTOBUF_CONFIG, PROTOGEN_CORE)
            or path.startswith("server/Tools/ProtogenCli/")
            or (path.startswith("client/Packages/com.tfw.protobuf") and "/Protobuf/Editor/" in path))


def version_message_lines_changed(diff_args):
    """VersionControl.cs 也被导表改（TABLE_DATA_VERSION），只有 MESSAGE_* 行变了才算协议改动。"""
    out = git("diff", "-U0", *diff_args).decode("utf-8", "replace")
    return any(line[:1] in "+-" and "MESSAGE_" in line and not line.startswith(("+++", "---")) for line in out.splitlines())


def triggered(paths, changed, diff_args):
    proto_prefix = paths["proto_dir"] + "/"
    out_prefixes = [d + "/" for d in paths["output_dirs"]]
    for p in changed:
        if is_generator_source(p):
            return True
        if p.startswith(proto_prefix) and "/" not in p[len(proto_prefix):] and (p.endswith(".proto") or p.endswith("msgid.def")):
            return True
        if any(p.startswith(pre) and "/" not in p[len(pre):] and p.endswith(".cs") for pre in out_prefixes):
            return True
        if p == paths["version"] and version_message_lines_changed([*diff_args, "--", p]):
            return True
    return False


def normalize(data):
    if data.startswith(b"\xef\xbb\xbf"):
        data = data[3:]
    return data.replace(b"\r\n", b"\n")


def legacy_residue(src, paths):
    hits = {}
    for d in paths["output_dirs"]:
        for p in src.list_dir(d, ".cs"):
            n = src.read(p).count(LEGACY_REGISTER.encode("utf-8"))
            if n:
                hits[p] = n
    return hits


def regenerate(src, paths, root, tmp):
    for p in src.list_dir(paths["proto_dir"], ".proto") + [paths["version"]]:
        dst = os.path.join(tmp, p[len(CLIENT):])
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        with open(dst, "wb") as f:
            f.write(src.read(p))
    cmd = ["dotnet", "run", "--project", os.path.join(root, PROTOGEN_CLI), "-v", "q", "--", tmp]
    r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=600)
    if r.returncode != 0:
        tail = "\n".join(r.stdout.decode("utf-8", "replace").splitlines()[-15:])
        raise RuntimeError(f"ProtogenCli 运行失败（退出码 {r.returncode}）:\n{tail}")


def compare(src, paths, tmp):
    """双向比对：内容不一致 / 生成了但没提交 / 提交了但生成器不产出（孤儿）。"""
    problems = []
    for d in paths["output_dirs"]:
        local = os.path.join(tmp, d[len(CLIENT):])
        generated = sorted(f for f in os.listdir(local) if f.endswith(".cs")) if os.path.isdir(local) else []
        committed = {p.rsplit("/", 1)[1]: p for p in src.list_dir(d, ".cs")}
        for name in generated:
            path = f"{d}/{name}"
            with open(os.path.join(local, name), "rb") as f:
                data = f.read()
            if name not in committed:
                problems.append(("未提交", path))
            elif normalize(src.read(path)) != normalize(data):
                problems.append(("不一致", path))
        for name, path in committed.items():
            if name not in generated:
                problems.append(("孤儿", path))
    for path in (paths["proto_dir"] + "/msgid.def", paths["version"]):
        local = os.path.join(tmp, path[len(CLIENT):])
        if not os.path.isfile(local):
            continue
        with open(local, "rb") as f:
            data = f.read()
        if path not in src.files:
            problems.append(("未提交", path))
        elif normalize(src.read(path)) != normalize(data):
            problems.append(("不一致", path))
    return problems


def print_fix(report_only):
    print(f"{TAG} 修复：cd server && make g，然后把协议目录与 VersionControl.cs 整体 git add（协议 .cs 禁止手改、禁止采信 git 文本合并结果）。", file=sys.stderr)
    if not report_only:
        print(f"{TAG} 绕过（不建议，这类问题只在服务端静默丢包，不报错）：SKIP_PROTO_GEN_CHECK=1", file=sys.stderr)


def main():
    ap = argparse.ArgumentParser()
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--staged", action="store_true")
    mode.add_argument("--range")
    mode.add_argument("--ref")
    ap.add_argument("--all", action="store_true", help="不看改动范围，无条件检查")
    ap.add_argument("--report-only", action="store_true")
    ap.add_argument("--quiet-ok", action="store_true")
    args = ap.parse_args()

    root = git("rev-parse", "--show-toplevel").decode("utf-8").strip()
    os.chdir(root)

    if args.staged:
        ref, diff_args = None, ["--cached"]
    elif args.range:
        ref, diff_args = args.range.split("..", 1)[1] or "HEAD", [args.range]
    else:
        ref, diff_args = args.ref, None

    src = Source(ref)
    try:
        paths = resolve_paths(src)
    except (RuntimeError, KeyError) as e:
        print(f"{TAG} ⚠️ 本闸未运行：{e}", file=sys.stderr)
        return 0

    if not args.all:
        if diff_args is None:
            print(f"{TAG} --ref 需配合 --all", file=sys.stderr)
            return 0
        changed = git("diff", "--name-only", *diff_args).decode("utf-8").splitlines()
        if not triggered(paths, changed, diff_args):
            return 0

    fail_code = 0 if args.report_only else 1

    # 合并中途手工跑（git-smart-merge §3.5）时 index 可能还有冲突项：它们没有 stage 0，
    # `git show :path` 读不到，下面会直接抛异常。hook 路径到不了这里（有冲突时 git 不让 commit）。
    if ref is None:
        watched = (paths["proto_dir"] + "/", paths["version"], *(d + "/" for d in paths["output_dirs"]))
        unmerged = sorted({line.split("\t", 1)[1] for line in git("ls-files", "-u", "--", "client/").decode("utf-8").splitlines()
                           if "\t" in line and line.split("\t", 1)[1].startswith(watched)})
        if unmerged:
            print(f"{TAG} ❌ 暂存区有 {len(unmerged)} 个协议相关文件仍处于冲突状态，先解决（产物任选一侧占位后 make g）再检查：", file=sys.stderr)
            for p in unmerged:
                print(f"    {p}", file=sys.stderr)
            return fail_code

    residue = legacy_residue(src, paths)

    if shutil.which("dotnet") is None:
        print(f"{TAG} ⚠️ 未找到 dotnet，只跑了降级检查（旧式注册残留）。完整校验需要 .NET 8 SDK。", file=sys.stderr)
        if residue:
            print(f"{TAG} ❌ 发现旧生成器残留 {sum(residue.values())} 行（{LEGACY_REGISTER}...）：", file=sys.stderr)
            for p, n in sorted(residue.items()):
                print(f"    {n:5d}  {p}", file=sys.stderr)
            print_fix(args.report_only)
            return fail_code
        return 0

    tmp = tempfile.mkdtemp(prefix="x3_protogen_")
    try:
        try:
            regenerate(src, paths, root, tmp)
        except (RuntimeError, subprocess.TimeoutExpired, OSError) as e:
            # 生成器自身坏了不算提交者的问题，放行；但残留是确定性证据，照样拦。
            print(f"{TAG} ⚠️ 完整校验未完成：{e}", file=sys.stderr)
            if residue:
                print(f"{TAG} ❌ 但发现旧生成器残留 {sum(residue.values())} 行，见 {', '.join(sorted(residue))}", file=sys.stderr)
                print_fix(args.report_only)
                return fail_code
            return 0
        problems = compare(src, paths, tmp)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    if not problems:
        if not args.quiet_ok:
            print(f"{TAG} ✓ 协议生成代码与生成器输出一致", file=sys.stderr)
        return 0

    where = "暂存区" if ref is None else ref
    print(f"{TAG} ❌ {where}里的协议生成代码与生成器输出不一致（{len(problems)} 个文件）：", file=sys.stderr)
    for kind, p in problems:
        print(f"    [{kind}] {p}", file=sys.stderr)
    if residue:
        print(f"{TAG}    其中含旧生成器残留注册 {sum(residue.values())} 行 —— 典型成因是 git 文本合并把新旧两套注册块叠在一起。", file=sys.stderr)
    print_fix(args.report_only)
    return fail_code


if __name__ == "__main__":
    sys.exit(main())
