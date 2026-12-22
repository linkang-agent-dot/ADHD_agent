# -*- coding: utf-8 -*-
"""X3 客户端 C# 离线编译检查：不开 / 不碰 Unity，判断「几份改过的 .cs」会不会让 GameMainLogic 编不过。

做法：读 client/GameMainLogic.csproj（Unity 生成的）拿源文件、DefineConstants、引用 dll，补上 Unity 自带
Mono 4.7.1-api 基础库，用 dotnet SDK 自带的 Roslyn csc 编两次——原样一次、把指定文件替换成你的版本一次——
比对两次的报错集合。本机 Library 里的 dll 常比源码旧，基线本来就有几十个报错，所以只看「新增」的。

用法:
  python x3_offline_csc_check.py <替换文件1.cs> [<替换文件2.cs> ...] [--client C:\\x3-project\\client]
  替换文件按「文件名」匹配 csproj 里的源文件（同名多处会报错退出）。
退出码: 0 = 没有新增报错；1 = 有新增报错（会打印）；2 = 参数/环境问题。

注意:
- 基线 = 当前工作区（可能不在你目标分支、带别人未提交改动）。你的文件若和工作区同名文件内容差别大
  （例如别人在同文件加了子类要用的方法），要先把对方改动手动并进你的测试副本，否则会报出假新增。
- 只查编译，不查运行时效果。
"""
import argparse, glob, os, re, subprocess, sys, tempfile

UNITY_API = r"C:\Program Files\Unity\Hub\Editor\2022.3.61f1c1\Editor\Data\MonoBleedingEdge\lib\mono\4.7.1-api"


def find_csc():
    sdks = sorted(glob.glob(r"C:\Program Files\dotnet\sdk\*\Roslyn\bincore\csc.dll"))
    return sdks[-1] if sdks else None


def build_rsp(client, out_dir):
    t = open(os.path.join(client, "GameMainLogic.csproj"), encoding="utf-8-sig").read()
    ab = lambda p: p if os.path.isabs(p) else os.path.normpath(os.path.join(client, p))
    srcs = [ab(x) for x in re.findall(r'<Compile Include="([^"]+)"', t)]
    refs = [ab(h) for h in re.findall(r"<HintPath>([^<]+)</HintPath>", t)]
    for pr in re.findall(r'<ProjectReference Include="([^"]+)"', t):
        refs.append(os.path.join(client, "Library", "ScriptAssemblies", os.path.splitext(os.path.basename(pr))[0] + ".dll"))
    refs = [r for r in refs if os.path.exists(r)]
    have = {os.path.basename(r).lower() for r in refs}
    for d in (UNITY_API, os.path.join(UNITY_API, "Facades")):
        for p in glob.glob(os.path.join(d, "*.dll")):
            if os.path.basename(p).lower() not in have:
                refs.append(p)
    defs = re.search(r"<DefineConstants>([^<]+)", t).group(1)
    hdr = "-nologo -target:library -nostdlib+ -langversion:9.0 -unsafe+ -warn:0\n-define:%s\n" % defs
    hdr += "".join('-r:"%s"\n' % r for r in refs)
    hdr += "".join('-analyzer:"%s"\n' % ab(a) for a in re.findall(r'<Analyzer Include="([^"]+)"', t))
    return hdr, srcs


def errors(log):
    out = set()
    for line in open(log, encoding="gbk", errors="replace"):
        if ": error" in line:
            out.add(re.sub(r"\(\d+,\d+\)", "", line.strip()))
    return out


def norm(e, repl):
    for path, name in repl.items():
        e = e.replace(path, "<" + name + ">")
    return e


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="*")
    ap.add_argument("--add", nargs="+", default=[], help="新增的 .cs 文件或目录（递归收 *.cs），只进 patched 编译")
    ap.add_argument("--client", default=r"C:\x3-project\client")
    a = ap.parse_args()
    csc = find_csc()
    if not csc or not os.path.isdir(UNITY_API):
        print("找不到 dotnet SDK 的 csc.dll 或 Unity Mono 4.7.1-api：", csc, UNITY_API); sys.exit(2)
    work = tempfile.mkdtemp(prefix="x3csc_")
    hdr, srcs = build_rsp(a.client, work)
    if not a.files and not a.add:
        print("至少给一个替换文件或 --add"); sys.exit(2)
    patched = list(srcs); repl = {}
    for f in a.files:
        name = os.path.basename(f)
        idx = [i for i, s in enumerate(srcs) if os.path.basename(s) == name]
        if len(idx) != 1:
            print("csproj 里同名源文件不是唯一一个：", name, len(idx)); sys.exit(2)
        repl[srcs[idx[0]]] = name; repl[os.path.abspath(f)] = name
        patched[idx[0]] = os.path.abspath(f)
    for item in a.add:
        adds = sorted(glob.glob(os.path.join(item, "**", "*.cs"), recursive=True)) if os.path.isdir(item) else [item]
        for f in adds:
            name = os.path.basename(f)
            repl[os.path.abspath(f)] = name
            patched.append(os.path.abspath(f))
        print("--add 追加 %d 个文件: %s" % (len(adds), item))
    logs = {}
    for tag, lst in (("base", srcs), ("patched", patched)):
        rsp = os.path.join(work, tag + ".rsp")
        open(rsp, "w", encoding="utf-8").write(hdr + '-out:"%s"\n' % os.path.join(work, tag + ".dll") + "".join('"%s"\n' % s for s in lst))
        log = os.path.join(work, tag + ".log")
        with open(log, "wb") as fo:
            subprocess.run(["dotnet", csc, "@" + rsp], stdout=fo, stderr=subprocess.STDOUT)
        logs[tag] = {norm(e, repl) for e in errors(log)}
        print("%s: %d 个报错" % (tag, len(logs[tag])))
    new = sorted(logs["patched"] - logs["base"])
    print("新增报错 %d 个%s" % (len(new), "" if new else "（通过）"))
    for e in new[:50]:
        print("  ", e)
    print("日志目录：", work)
    sys.exit(1 if new else 0)


if __name__ == "__main__":
    main()
