# -*- coding: utf-8 -*-
r"""X3 提单服列表体检 —— 剔死服 / 卡上限 / 出可直接粘进 iGame 的名单。

## 为什么（2026-09-09 周年庆踩出来的）
iGame 提单填的 `servers` **没有任何校验闸**，含已合并的死服照样提交成功、静默生效
（`ActvOnline.OpenServerList` 那条路有导表硬闸，这条没有）。
实证：周年庆 W1 三张跨服单用的 121 服列表里，有 **25 个是 08-03/08-10/08-20 就合掉的死服**，
比 09-04 提单早了 15~32 天，至今 status=7 还生效。
⇒ **历史单里的服列表不能照抄**，每次提单前都要拿当时的 `Server__Server.tsv` 重算。

## 用法
    # 从 gdconfig 取最新合服名单，检查一串服列表，并按上限过滤
    python x3_server_list_check.py --servers 1170,1270,... --max-id 2600     # 默认 --gd C:/x3-project
    （2026-09-23 默认仓已切 C:/x3-project；表路径 gdconfig/tsv/；禁用老仓 C:/x3/gdconfig 传进来会被拒 exit2）

    # 服列表放文件里（逗号或换行分隔都行）
    python x3_server_list_check.py --gd <x3-project worktree> --file srv.txt --max-id 2600

输出：死服清单（含合并去向与合服时间）/ 不在 Server 表的 / 过滤后的最终名单（逗号分隔，可直接粘）。
退出码：有死服或有未知服 = 2，干净 = 0。
"""
import argparse, csv, io, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import x3_repo_root as RR  # noqa: E402  共用仓根判定（拒老仓、gdconfig 自动回退仓根）

sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def load_servers(gd):
    """{id: (MergeTo, 合服时间, 名字)}；Server__Server.tsv 列 0=ID 1=Name 2=MergeTo 7=合服时间。"""
    path = os.path.join(RR.gdconfig_dir(gd), "tsv", "Server__Server.tsv")   # 拒老仓
    if not os.path.exists(path):
        sys.exit("[错误] 找不到 %s（--gd 要指向 x3-project 仓根/worktree 根）" % path)
    out = {}
    for r in csv.reader(io.open(path, encoding="utf-8"), delimiter="\t"):
        if r and r[0].isdigit():
            out[r[0]] = ((r[2] or "").strip(),
                         (r[7] if len(r) > 7 else "").strip(),
                         (r[1] if len(r) > 1 else "").strip())
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--gd", default=RR.DEFAULT_REPO, help="x3-project 仓根/worktree（默认 %(default)s）")
    ap.add_argument("--servers", help="逗号分隔的服列表")
    ap.add_argument("--file", help="服列表文件（逗号或换行分隔）")
    ap.add_argument("--max-id", type=int, help="只保留 <= 这个服号的（如 2600）")
    a = ap.parse_args()

    if a.file:
        raw = io.open(a.file, encoding="utf-8").read()
    elif a.servers:
        raw = a.servers
    else:
        sys.exit("[错误] --servers 或 --file 二选一")
    lst = [x.strip() for x in raw.replace("\n", ",").split(",") if x.strip()]

    srv = load_servers(a.gd)
    merged = {k: v for k, v in srv.items() if v[0]}
    print("Server 表共 %d 服，其中已合并 %d 个" % (len(srv), len(merged)))
    print("待检服列表 %d 个" % len(lst))

    dead = [s for s in lst if s in merged]
    unknown = [s for s in lst if s not in srv]
    print()
    print("① 已合并的死服：%s" % (len(dead) or "无"))
    for s in dead:
        mt, t, name = merged[s]
        print("     %-6s -> %-6s  合服时间 %-12s %s" % (s, mt, t[:10], name))
    print("② 不在 Server 表里的：%s" % (unknown or "无"))

    keep = [s for s in lst if s not in merged and s in srv]
    if a.max_id:
        over = [s for s in keep if int(s) > a.max_id]
        keep = [s for s in keep if int(s) <= a.max_id]
        print("③ 超过上限 %d 被剔除的：%s" % (a.max_id, over or "无"))

    print()
    print("=== 最终名单（%d 个，可直接粘进 iGame）===" % len(keep))
    print(",".join(keep))
    return 2 if (dead or unknown) else 0


if __name__ == "__main__":
    sys.exit(main())
