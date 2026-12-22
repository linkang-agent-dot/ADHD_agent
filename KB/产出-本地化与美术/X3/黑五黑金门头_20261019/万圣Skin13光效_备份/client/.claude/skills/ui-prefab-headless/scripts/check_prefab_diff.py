#!/usr/bin/env python3
"""审 prefab diff 对**既有** prefab 做了什么 —— 两个能力，一次输出。

  ① 高危专项：新增的**组件禁用**（`m_Enabled→0`）—— 已三次让线上元素消失，单独醒目列出
  ② 节点清单：本次触及的**所有既有节点**及其被改属性 —— 覆盖全部副作用形态

②是「审 diff 归三堆」的可执行版本：它不判断改得对不对，只回答**「这是不是你要改的节点」**。
所以不需要为每种形态写语义规则 —— 位置错位、`m_Material` 被换、层级变动都在内。
这很关键，因为语义规则对多数形态无效：`m_AnchoredPosition` 近半年有大量正常改动，
`m_Text` 覆写成空在本工程是**常态**（运行时由 languageKey 驱动），都无法当信号；
只有 `m_Enabled` 语义足够明确，才配得上①的专项待遇（三者的量级对比与复核命令见
references/prefab-diff-check.md §1）。

聚合把成本压到可接受：`cf5d27d007c` 的 **47978 行 diff → 5 个条目**（2026-08-27 基线；
复核 `git show cf5d27d007c -- '*.prefab' | grep -c '^[+-]'`）；近三月抽样 120 个提交，
清单条目数**中位数 0、95% 不超过 5 条**。实测能完整复现 X3NEW-2739 当初靠人工
排查才发现的「3 条与需求无关的覆写」。

为什么需要它 —— 同一类事故已发生三次，每次都让线上 UI 元素凭空消失：

    2026-08-05  cf5d27d007c  UIManufacture   → UIResource/TxtCount 数字全丢
    2026-08-14  dfd3aad4412  UITownMain      → Root/Tips 倒计时线上不显示 11 天
    2026-08-26  9ebe941ff9e  UIIdleWeaponList → Title 标题消失

三次都不是「改错了」，是**改动作用域大于意图**：毒药 1~5 行，混在几十到四万行
diff 里，commit message 一个字没提。08-25 已往 SKILL.md 加过一条「审 diff 归三堆」
的文字规则，**08-26 照犯** —— 所以这次不加规则，加断言。

定位：**提醒器，不是判定器。** 禁用组件本身完全合法，全仓存量很大（复核命令与当期
基线见 references/prefab-diff-check.md §3），合法与否取决于意图，脚本判不了。它只保证一件事：
**新增的禁用不会无声通过**。命中后由人确认，确认是有意的就在 commit message 里写一句。

用法:
    python check_prefab_diff.py                # 查暂存区（提交前自检）
    python check_prefab_diff.py HEAD           # 查最近一次提交
    python check_prefab_diff.py abc123         # 查指定提交
    python check_prefab_diff.py dev..HEAD      # 查分支区间
    python check_prefab_diff.py --verbose            # 展开被折叠的布局/逻辑组件
    python check_prefab_diff.py --include-new        # 连新建 prefab 内的禁用一起查
    python check_prefab_diff.py --include-isactive   # 连节点隐藏(m_IsActive)一起查

退出码: 0 = 无命中; 1 = 有命中待确认; 2 = 执行出错
"""

import argparse
import re
import subprocess
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

RE_FILE = re.compile(r"^\+\+\+ b/(.+)$")
RE_TARGET = re.compile(r"^\+\s*- target: \{fileID: (-?\d+), guid: ([0-9a-f]{32})")
RE_PROP = re.compile(r"^\+\s*propertyPath: (m_Enabled|m_IsActive)$")
RE_PROP_ANY = re.compile(r"^\+\s*propertyPath: (\w[\w.]*)$")
# 只匹配上下文行（行首一个空格）的 m_GameObject —— 它出现在上下文里说明这个组件块
# 本来就在文件中，块内的 +/- 属性行就是对既有节点的修改。整块新增的节点其
# m_GameObject 也是 '+' 行，因此天然不会被计入。
RE_CTX_GAMEOBJECT = re.compile(r"^ \s*m_GameObject: \{fileID: (-?\d+)\}")
RE_ANY_PROP_LINE = re.compile(r"^[+-]\s*(m_\w+):")
RE_VALUE0 = re.compile(r"^\+\s*value: 0$")
RE_DEL_ENABLED1 = re.compile(r"^-\s*m_Enabled: 1$")
RE_ADD_ENABLED0 = re.compile(r"^\+\s*m_Enabled: 0$")
# re.M 是必需的：这两个既用于 .match(单行) 也用于 .search(多行块)，
# 缺了它 ^ 只匹配整块开头，源 prefab 里的节点名就永远解析不出来。
RE_GAMEOBJECT = re.compile(r"^[ +-]?\s*m_GameObject: \{fileID: (-?\d+)\}", re.M)
RE_SCRIPT = re.compile(r"^[ +-]?\s*m_Script: \{fileID: \d+, guid: ([0-9a-f]{32})", re.M)


def run(cmd):
    return subprocess.run(
        cmd, capture_output=True, text=True, encoding="utf-8", errors="replace"
    ).stdout


def repo_root():
    out = run(["git", "rev-parse", "--show-toplevel"]).strip()
    if not out:
        sys.exit("[错误] 不在 git 仓库内")
    return Path(out)


def get_diff(rev):
    if rev is None:
        return run(["git", "diff", "--cached", "--", "*.prefab"])
    if ".." in rev:
        return run(["git", "diff", rev, "--", "*.prefab"])
    return run(["git", "show", rev, "--", "*.prefab"])


class Resolver:
    """把 YAML 里的 fileID / guid 还原成人能读的节点名与组件名。

    这一步是脚本相对人工审 diff 的核心增量：手工把
    `target: {fileID: 933309230295179567, guid: 7388b29f...}` 查成
    「UIResource 里的 TxtCount 的 TFWText」要好几轮 grep。
    """

    def __init__(self, root, rev=None):
        self.root = root
        # 查历史提交时必须读**那个版本**的 prefab：节点可能后来被删/改名，
        # 拿工作区当前版本去解析会静默解析不出名字，只剩一串 fileID。
        self.rev = rev
        self._guid_path = {}
        self._blocks = {}

    def path_by_guid(self, guid):
        if guid in self._guid_path:
            return self._guid_path[guid]

        def grep(rev):
            args = ["git", "-C", str(self.root), "grep", "-l", f"guid: {guid}"]
            if rev:
                args.append(rev)
            args += ["--", "*.meta"]
            out = run(args).strip()
            if not out:
                return None
            first = out.splitlines()[0]
            # 带 rev 时 git grep 的输出是 "<rev>:<path>"
            if rev and first.startswith(rev + ":"):
                first = first[len(rev) + 1:]
            return first[: -len(".meta")]

        # 查历史提交时，源 prefab 可能早已删除/改名，工作区里根本找不到这个 guid
        # （提交越久远，解析不出的条目占比越高）。先按该版本查，再回退工作区。
        self._guid_path[guid] = grep(self.rev) or (grep(None) if self.rev else None)
        return self._guid_path[guid]

    def _load(self, rel):
        """把 prefab 切成 fileID -> 块文本。"""
        if rel in self._blocks:
            return self._blocks[rel]
        if self.rev:
            text = run(["git", "-C", str(self.root), "show", f"{self.rev}:{rel}"])
        else:
            f = self.root / rel
            text = f.read_text(encoding="utf-8", errors="replace") if f.exists() else ""
        blocks = {}
        if text:
            cur = None
            buf = []
            for line in text.splitlines():
                m = re.match(r"^--- !u!\d+ &(-?\d+)", line)
                if m:
                    if cur:
                        blocks[cur] = "\n".join(buf)
                    cur, buf = m.group(1), []
                else:
                    buf.append(line)
            if cur:
                blocks[cur] = "\n".join(buf)
        self._blocks[rel] = blocks
        return blocks

    def node_name(self, rel, file_id):
        """fileID 可能指向 GameObject 本身，也可能指向挂在其上的组件。"""
        blocks = self._load(rel)
        blk = blocks.get(str(file_id))
        if blk is None:
            return None, None
        comp = None
        m = RE_SCRIPT.search(blk)
        if m:
            comp = self.script_name(m.group(1))
        m = re.search(r"^\s*m_Name: (.*)$", blk, re.M)
        if m and m.group(1).strip():
            return m.group(1).strip(), comp
        m = RE_GAMEOBJECT.search(blk)
        if m:
            go = blocks.get(m.group(1))
            if go:
                m2 = re.search(r"^\s*m_Name: (.*)$", go, re.M)
                if m2:
                    return m2.group(1).strip(), comp
        return None, comp

    def script_name(self, guid):
        p = self.path_by_guid(guid)
        return Path(p).stem if p else f"guid:{guid[:8]}…"


def scan(diff_text, include_isactive):
    """返回命中列表。

    形态 A: 嵌套 prefab 实例上新增 propertyPath: m_Enabled / value: 0
    形态 B: 组件被 -m_Enabled: 1 / +m_Enabled: 0 配对改掉
    形态 C: 新增 propertyPath: m_IsActive / value: 0（默认不报，噪音大）

    纯新增块里的 `+m_Enabled: 0` 是新建组件默认禁用，合法，不报 —— 形态 B 要求
    必须与一条 `-m_Enabled: 1` 配对，这一条就把新建组件排除掉了。
    """
    hits = []
    nodes = {}          # (file, 形态, id…) -> 该节点本次被改的属性名集合
    cur_file = None
    cur_is_new = False
    last_target = None
    last_ctx_go = None
    pend_prop = None
    prev_line = ""
    pend_del = False
    lines = diff_text.splitlines()

    for i, line in enumerate(lines):
        m = RE_FILE.match(line)
        if m:
            cur_file = m.group(1)
            # 新建 prefab 里怎么配都是设计意图，不存在「误改既有元素」——三起事故
            # 的 prefab 全是既有文件（新建=0），过滤掉新建是零漏报的降噪。
            cur_is_new = prev_line.strip() == "--- /dev/null"
            last_target, pend_prop, pend_del, last_ctx_go = None, None, False, None
            prev_line = line
            continue

        m = RE_TARGET.match(line)
        if m:
            last_target = (m.group(1), m.group(2))

        # ---- 节点级清单（覆盖所有形态，不只禁用）----
        # 4.7 万行的 diff 按节点聚合只剩 4 个条目（实测 cf5d27d007c），所以这份清单
        # 是「审 diff 归三堆」的可执行版本：不判断改得对不对，只回答「这是不是你要改的节点」。
        if not cur_is_new:
            mg = RE_CTX_GAMEOBJECT.match(line)
            if mg:
                last_ctx_go = mg.group(1)
            mpa = RE_PROP_ANY.match(line)
            if mpa and last_target:
                nodes.setdefault((cur_file, "A") + last_target, set()).add(mpa.group(1))
            elif not mpa and last_ctx_go:
                mp = RE_ANY_PROP_LINE.match(line)
                if mp:
                    nodes.setdefault((cur_file, "B", last_ctx_go), set()).add(mp.group(1))

        m = RE_PROP.match(line)
        if m:
            pend_prop = m.group(1)
            pend_del = False
            prev_line = line
            continue

        if pend_prop and RE_VALUE0.match(line):
            kind = pend_prop
            if kind == "m_Enabled" or include_isactive:
                hits.append(
                    {
                        "form": "A" if kind == "m_Enabled" else "C",
                        "file": cur_file,
                        "new_file": cur_is_new,
                        "target": last_target,
                        "kind": kind,
                    }
                )
            pend_prop = None
            prev_line = line
            continue
        pend_prop = None

        if RE_DEL_ENABLED1.match(line):
            # 真配对：前一行是上下文行（空格开头）。前一行也是 `-` 说明处在整块删除
            # 中间，那多半是删除块尾巴撞上新增块头部的假配对。
            pend_del = prev_line.startswith(" ") or prev_line.startswith("@@")
            prev_line = line
            continue

        if pend_del and RE_ADD_ENABLED0.match(line):
            go_id = None
            script_guid = None
            for j in range(i - 1, max(i - 8, -1), -1):
                mm = RE_GAMEOBJECT.match(lines[j])
                if mm:
                    go_id = mm.group(1)
                    break
            for j in range(i + 1, min(i + 8, len(lines))):
                mm = RE_SCRIPT.match(lines[j])
                if mm:
                    script_guid = mm.group(1)
                    break
            hits.append(
                {
                    "form": "B",
                    "file": cur_file,
                    "new_file": cur_is_new,
                    "gameobject": go_id,
                    "script": script_guid,
                    "kind": "m_Enabled",
                }
            )
            pend_del = False
            prev_line = line
            continue

        pend_del = False
        prev_line = line

    return hits, nodes


# 禁用「看得见的组件」才会让界面凭空少东西 —— 三起事故禁的全是 TFWText。
# 禁 LayoutGroup / ScrollRectFilter 这类布局与逻辑组件是常规手法（改手动摆位等），
# 折叠成一行即可，不值得逐条打断。解析不出组件名时保守按高信号处理。
#
# 试过但**实测无效**的判据，别再走一遍：「孤立性」—— 即「该 target 在本次 diff 里
# 只有 m_Enabled 一条改动、没有配套排版改动」。两起事故确实都是孤立的（各 1 条），
# 但抽 6 个合法的形态 A 提交对照，propertyPath 总数是 2/1/1/1/2/2 —— 合法改动里
# 同样有孤立的禁用，区分不开。
VISIBLE_HINTS = ("Text", "Image", "Outline", "Gradient", "Shadow", "Mask",
                 "Color", "Graphic", "Particle", "Spine")


def is_visible(comp):
    return True if not comp else any(k in comp for k in VISIBLE_HINTS)


def describe(h, res):
    """把一条命中翻译成 (标签, 人读得懂的描述, 组件名)。"""
    if h["form"] in ("A", "C") and h.get("target"):
        fid, guid = h["target"]
        comp = None
        desc = ""
        if res:
            src = res.path_by_guid(guid)
            if src:
                name, comp = res.node_name(src, fid)
                desc = f"嵌套 {Path(src).stem} 里的 {name or fid}" + (f" 的 {comp}" if comp else "")
        if not desc:
            desc = f"嵌套实例 target fileID {fid}"
        return ("禁用组件" if h["form"] == "A" else "隐藏节点"), desc, comp

    name = comp = None
    if res and h.get("gameobject"):
        name, _ = res.node_name(h["file"], h["gameobject"])
    if res and h.get("script"):
        comp = res.script_name(h["script"])
    desc = f"{name or h.get('gameobject')}" + (f" 的 {comp}" if comp else "")
    return "禁用组件", desc, comp


def describe_node(key, res):
    """节点清单里的一行：把 (file, 形态, id…) 翻译成人读得懂的名字。"""
    if key[1] == "A":
        fid, guid = key[2], key[3]
        if res:
            src = res.path_by_guid(guid)
            if src:
                name, comp = res.node_name(src, fid)
                if name:
                    return f"嵌套 {Path(src).stem} 里的 {name}" + (f" 的 {comp}" if comp else "")
        return f"嵌套实例 target fileID {fid}"
    go = key[2]
    if res:
        name, _ = res.node_name(key[0], go)
        if name:
            return name
    return f"节点 fileID {go}"


def print_node_list(nodes, reported, res):
    """列出本次触及的既有节点。

    这是「审 diff 归三堆」的可执行版本 —— 不判断改得对不对，只回答「这是不是你要
    改的节点」。因此它覆盖**所有**副作用形态（位置错位、sprite 换、层级变），而不像
    禁用检测那样依赖语义规则。**聚合效果与抽样数据见本文件头部 docstring，此处不复制副本**；
    只补一条本函数特有的：cf5d27d007c 那笔 diff 聚合后，落到本清单的只有 3 个条目
    （另有 1 高危 + 1 折叠）。
    """
    rest = {k: v for k, v in nodes.items() if k not in reported}
    if not rest:
        return
    print(f"[清单] 本次另触及 {len(rest)} 个既有节点（新增节点不计）"
          "—— 认不出来的就是工具副作用，查清楚再决定：\n")
    for key in sorted(rest, key=lambda k: (k[0], str(k[2]))):
        props = sorted(rest[key])
        shown = ", ".join(props[:4]) + (f" …共 {len(props)} 项" if len(props) > 4 else "")
        print(f"  · {describe_node(key, res)}")
        print(f"      {shown}")
        print(f"      {key[0]}\n")


def main():
    ap = argparse.ArgumentParser(description="检出 prefab diff 里对既有 prefab 的改动（禁用组件 + 节点清单）")
    ap.add_argument("rev", nargs="?", default=None, help="提交或区间；缺省查暂存区")
    ap.add_argument("--include-isactive", action="store_true",
                    help="连 m_IsActive=0 一起报（隐藏节点多为正常业务，默认不报）")
    ap.add_argument("--no-resolve", action="store_true", help="不把 fileID/guid 解析成名字（更快）")
    ap.add_argument("--include-new", action="store_true",
                    help="连新建 prefab 内的禁用一起报（默认不报：新建件怎么配都是设计意图）")
    ap.add_argument("--verbose", action="store_true", help="展开被折叠的布局 / 逻辑组件明细")
    args = ap.parse_args()

    root = repo_root()
    diff = get_diff(args.rev)
    if not diff.strip():
        print("[通过] 该范围内没有 prefab 改动。")
        return 0

    hits, nodes = scan(diff, args.include_isactive)
    rev_for_read = args.rev.split("..")[-1] if args.rev and ".." in args.rev else args.rev
    n_new = sum(1 for h in hits if h.get("new_file"))
    if not args.include_new:
        hits = [h for h in hits if not h.get("new_file")]
    tail = f"（另略过 {n_new} 处新建 prefab 内的禁用 —— 新建件怎么配都是设计意图）" if n_new and not args.include_new else ""

    if not hits and not nodes:
        print("[通过] prefab diff 里没有对既有 prefab 节点的改动。" + tail)
        return 0

    res = None if args.no_resolve else Resolver(root, rev_for_read)
    rows = [(h,) + describe(h, res) for h in hits]
    high = [r for r in rows if is_visible(r[3])]
    low = [r for r in rows if not is_visible(r[3])]

    if high:
        print(f"[待确认] {len(high)} 处禁用了**看得见的组件** —— 界面上会少东西，逐条确认：\n")
        for h, label, desc, comp in high:
            # 组件名没解析出来时是「保守列出」而非「确认可见」，标注清楚，
            # 免得读者把兜底当成结论。
            note = "" if comp else "  ← 组件名未解析（源 prefab 已删/改名？），保守列出"
            print(f"  [{h['form']}] {label}: {desc}{note}")
            print(f"      {h['file']}\n")

    if low:
        comps = sorted({r[3] for r in low if r[3]})
        print(f"[提示] 另有 {len(low)} 处禁用的是布局 / 逻辑组件（{', '.join(comps) or '未解析'}），"
              "通常是常规手法，已折叠。要看细节加 --verbose\n")
        if args.verbose:
            for h, label, desc, _ in low:
                print(f"  [{h['form']}] {label}: {desc}\n      {h['file']}")
            print()

    reported = set()
    for h in hits:
        if h["form"] in ("A", "C") and h.get("target"):
            reported.add((h["file"], "A") + tuple(h["target"]))
        elif h.get("gameobject"):
            reported.add((h["file"], "B", h["gameobject"]))
    print_node_list(nodes, reported, res)

    if not high:
        print("没有可见组件被禁用；其余改动见上方清单，按通过处理。" + tail)
        return 0

    print("确认要点 —— 答得上来就继续，不用改任何东西：")
    print("  1. 这个禁用是需求要求的吗？说不出需求依据 = 工具副作用，撤掉")
    print("  2. 确认有意 → 在 commit message 里写明禁用了什么、为什么，本条到此为止")
    print("  3. ⚠ 别用「这节点看着本来就不可见」否掉它 —— 若它是运行时克隆的模板")
    print("     （如 UIResource 的 Item），模板自身零尺寸/inactive 是正常的，但")
    print("     rect 会被布局重排、m_Enabled 不会：Instantiate 原样复制禁用状态，")
    print("     而刷新代码通常只设 .text 不重置 .enabled → 每个克隆体都不渲染。")
    # 盲区声明放在**检出输出**里，不放 docstring —— hook 自动跑时没人会打开脚本文件，
    # 而 exit 0 的输出被 hook 静默吞掉，所以这是唯一保证被读到的时刻。
    print("\n本脚本看不到的两类（**别把「本脚本通过」当成作用域没问题**）：")
    print("  · **代码层作用域** —— 如 UIHUDMapWidgets.EnableWidget(false) 空参数时关掉全部")
    print("    HUD 挂件，那在 .cs 里、不在 prefab diff 里，本脚本永远不报")
    print("  · **分支存量** —— 只看本次 diff。已躺在你分支上的坏覆盖不会报（当前若未合入")
    print("    dev 的 TxtCount 修复，那条覆盖就仍在分支上而本脚本沉默）")
    print("\n（本脚本无阻断力，只负责让『对既有节点的改动』不会无声通过。）" + tail)
    return 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        sys.exit(2)
