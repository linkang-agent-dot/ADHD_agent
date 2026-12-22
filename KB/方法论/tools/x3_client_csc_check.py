r"""x3_client_csc_check.py — 不开/不碰 Unity 编辑器，用 Roslyn csc 单独编 X3 客户端某个程序集验 C# 改动有没有编译错

用法：python x3_client_csc_check.py GameMainLogic [--filter DigKeys] [--src-root <wt>/client] [--add <新目录或.cs>]...
  <程序集名> = client 根目录下的 <名>.csproj（Unity 生成）；DigKeys/UI 等业务代码在 GameMainLogic，不在 Assembly-CSharp（那个只有 2 个文件）。
  --filter 只打印路径含该词的错误（其余只给计数）。

原理：读 csproj 的 Compile/DefineConstants/LangVersion/AllowUnsafeBlocks/Reference HintPath/Analyzer；
ProjectReference 一律换成 Unity 已编好的 Library/ScriptAssemblies/<名>.dll；用 dotnet SDK 自带 Roslyn（sdk/<ver>/Roslyn/bincore/csc.dll）编成临时 dll。

坑（2026-09-14 挖孔主界面案实测）：
- `dotnet build` 整包会卡在 Framework.SDK 的 Firebase 缺引用，走不通，所以才单编。
- AllowUnsafeBlocks 在 csproj 里是 `True`（大写），忘了 -unsafe 会出 24 个 CS0227 假错。
- 预编 dll 可能比源码旧 → 出一批与你无关的 CS0117（如 HudTypes 缺成员）；判据=错误文件是否在你改的目录，用 --filter 看。
- 2026-11-23：HudTypes/mErrCodeIndexName 由 CodeAnalyzer 生成；必须加载 csproj 的真实 Analyzer，不能把缺生成成员过滤成通过。生成源码保存在临时输出目录 generated/。
- ☠ **新建的 .cs 会静默漏编**（2026-09-15 至尊皮肤分享案踩到）：csproj 的 Compile 是 Unity 生成的**显式文件清单**，
  Editor 没重新生成过工程时新文件不在里面 → 它根本没参与编译，却照样报 `errors=0`，误判成"改动没问题"。
  ⇒ 本工具已自动兜底：扫 csproj 已覆盖目录下的 .cs，把不在清单里的**自动补进编译**并打印 `autoadd=[...]`，
  看到这行就知道哪些文件是靠兜底才编上的。`--no-autoadd` 可关掉（想严格复现 Unity 当前工程状态时用）。
- ☠ **2026-09-15 修掉的两个假绿灯**（此前版本报的"编译通过"不可信，用它验过的案子建议重跑）：
  ① `<Reference HintPath>` 在 csproj 里是**相对 client 根**的，csc 的 cwd 不在那儿 → 349 个引用有 100 个加载不到，
     吐 100 条 `error CS0006 未能找到元数据文件`；② 错误过滤原本用 `": error "` 子串，而这类全局错误**行首没有文件名前缀**
     （长这样 `error CS0006: ...`），一条都匹配不到 → 打印 `errors=0`。两个 bug 叠起来 = **一片红报全绿**。
     现已改成绝对路径 + 正则 `error [A-Z]+\d+`，并单独打印 `missing_ref_dll=N` 提示 csproj 与磁盘不同步。
- 已知漏网：命名空间二义（CS0104，如 TFW.EventTriggerType vs UnityEngine.EventSystems.EventTriggerType）单编不一定报，Unity 真编译才报；本工具只兜缺符号/语法，最终以 Editor.log 为准。
- 判 Unity 有没有吃进外部改动：看 %LOCALAPPDATA%\Unity\Editor\Editor.log 里有没有 `Start importing <你的文件>`，以及 Library/ScriptAssemblies/<程序集>.dll 的 mtime。
"""
import os, re, subprocess, sys

ROOT = r"C:\x3-project\client"
# --src-root <worktree>\client：源码从 worktree 读（csproj/引用 dll/ScriptAssemblies 仍取主仓，worktree 没有 Library）。
# 2026-11-02 远航赛买满提示：改动在独立 worktree，主仓挂着别的分支，不加这个就编的是主仓旧源码 = 假绿。
SRC_ROOT = sys.argv[sys.argv.index("--src-root") + 1] if "--src-root" in sys.argv else ROOT


def find_csc():
    out = subprocess.run(["dotnet", "--list-sdks"], capture_output=True, text=True).stdout.strip().splitlines()
    ver, path = re.match(r"^(\S+) \[(.*)\]$", out[-1]).groups()
    csc = os.path.join(path, ver, "Roslyn", "bincore", "csc.dll")
    if not os.path.exists(csc):
        sys.exit("csc.dll not found: " + csc)
    return csc


def collect_missing_sources(srcs):
    """找出「csproj 已覆盖的目录」里存在、但不在 Compile 清单中的 .cs —— 多半是刚新建还没被 Unity 收进工程的文件。

    只扫 csproj 自己已经有文件的目录，不递归到别处，避免跨 asmdef 把别的程序集的源码卷进来。
    """
    have = {os.path.normcase(os.path.join(SRC_ROOT, s)) for s in srcs}
    dirs = {os.path.dirname(os.path.join(SRC_ROOT, s)) for s in srcs}
    extra = []
    for d in dirs:
        try:
            names = os.listdir(d)
        except OSError:
            continue
        for n in names:
            if not n.endswith(".cs"):
                continue
            full = os.path.join(d, n)
            if os.path.normcase(full) not in have:
                extra.append(os.path.relpath(full, SRC_ROOT))
    return sorted(extra)


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    name = sys.argv[1]
    flt = sys.argv[sys.argv.index("--filter") + 1] if "--filter" in sys.argv else None
    proj = open(os.path.join(ROOT, name + ".csproj"), encoding="utf-8").read()
    srcs = re.findall(r'<Compile Include="([^"]+)"', proj)
    if SRC_ROOT != ROOT:
        # 主仓 csproj 是主仓当前分支生成的：worktree 分支没有的文件剔掉（否则一片 CS2001），worktree 有、清单没有的靠 autoadd 补
        gone = [s for s in srcs if not os.path.exists(os.path.join(SRC_ROOT, s))]
        srcs = [s for s in srcs if s not in set(gone)]
        print(f"src-root={SRC_ROOT} dropped_not_in_worktree={len(gone)}")
    autoadd = [] if "--no-autoadd" in sys.argv else collect_missing_sources(srcs)
    # --add <文件或目录>（可多次，相对 SRC_ROOT 或绝对）：新建目录里的 .cs 不在 csproj 已覆盖目录内，autoadd 扫不到，会静默漏编（11-10 网页活动宿主案）
    for i, arg in enumerate(sys.argv):
        if arg != "--add" or i + 1 >= len(sys.argv):
            continue
        target = sys.argv[i + 1] if os.path.isabs(sys.argv[i + 1]) else os.path.join(SRC_ROOT, sys.argv[i + 1])
        files = [target] if target.endswith(".cs") else [os.path.join(d, n) for d, _, ns in os.walk(target) for n in ns if n.endswith(".cs")]
        for f in files:
            rel = os.path.relpath(f, SRC_ROOT)
            if rel not in srcs and rel not in autoadd:
                autoadd.append(rel)
    srcs += autoadd
    defs = re.search(r"<DefineConstants>([^<]*)</DefineConstants>", proj).group(1)
    m = re.search(r"<LangVersion>([^<]*)</LangVersion>", proj)
    lang = m.group(1) if m else "9.0"
    unsafe = re.search(r"<AllowUnsafeBlocks>\s*true", proj, re.I) is not None
    refs = [h if os.path.isabs(h) else os.path.join(ROOT, h)
            for h in re.findall(r'<Reference Include="[^"]+">\s*<HintPath>([^<]+)</HintPath>', proj)]
    sa = os.path.join(ROOT, "Library", "ScriptAssemblies")
    missing = []
    for pr in re.findall(r'<ProjectReference Include="([^"]+)"', proj):
        dll = os.path.join(sa, os.path.splitext(os.path.basename(pr))[0] + ".dll")
        (refs.append(dll) if os.path.exists(dll) else missing.append(dll))
    analyzers = [h if os.path.isabs(h) else os.path.join(ROOT, h)
                 for h in re.findall(r'<Analyzer Include="([^"]+)"', proj)]
    for path in analyzers:
        if not os.path.isfile(path):
            sys.exit("missing analyzer: " + path)
    print(f"analyzers={len(analyzers)} {analyzers}")
    out = os.path.join(os.environ.get("TEMP", "."), "x3_csc_check")
    os.makedirs(out, exist_ok=True)
    rsp = os.path.join(out, name + ".rsp")
    with open(rsp, "w", encoding="utf-8") as f:
        f.write(f'-target:library -out:"{os.path.join(out, name + ".dll")}" -nologo -warn:0\n')
        f.write(f"-define:{defs.replace(';', ',')}\n-langversion:{lang}\n-nostdlib+\n")
        if unsafe:
            f.write("-unsafe\n")
        generated = os.path.join(out, "generated")
        os.makedirs(generated, exist_ok=True)
        f.write(f'-generatedfilesout:"{generated}"\n')
        for analyzer in analyzers:
            f.write(f'-analyzer:"{analyzer}"\n')
        for r in refs:
            f.write(f'-reference:"{r}"\n')
        for s in srcs:
            f.write(f'"{os.path.join(SRC_ROOT, s)}"\n')
    print(f"sources={len(srcs)} refs={len(refs)} unsafe={unsafe} missing_project_dlls={missing}")
    if autoadd:
        print(f"autoadd={len(autoadd)} (csproj 里没有、被自动补进来的新文件 —— Unity 重新生成工程后它们才会进 csproj):")
        for a in autoadd:
            print("  + " + a)
    r = subprocess.run(["dotnet", find_csc(), "@" + rsp], capture_output=True, text=True, encoding="utf-8", errors="replace")
    errs = [l for l in (r.stdout + "\n" + r.stderr).splitlines() if re.search(r"\berror [A-Z]+\d+", l)]
    missing_refs = [x for x in refs if not os.path.exists(x)]
    print(f"exit={r.returncode} errors={len(errs)}"
          + (f" WARN missing_ref_dll={len(missing_refs)}(csproj 与磁盘不同步，会带出一片假 CS0006)" if missing_refs else ""))
    for l in errs:
        if flt is None or flt in l:
            print(l.encode("gbk", "replace").decode("gbk"))
    if flt:
        print(f"errors matching '{flt}': {sum(flt in l for l in errs)} / others: {sum(flt not in l for l in errs)}")
    sys.exit(1 if any((flt is None or flt in l) for l in errs) else 0)


if __name__ == "__main__":
    main()
