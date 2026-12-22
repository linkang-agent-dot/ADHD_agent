# -*- coding: utf-8 -*-
"""GPT 审查专用窗口的取单工具：列出还没被 GPT 审过、且改到代码/逻辑文件的 X3 MR，并导出代码部分的 diff。
用法（python -X utf8）：
  x3_gpt_review_queue.py list  [--author linkang]      # 待审 MR：iid / 目标分支 / 标题 / 代码文件数
  x3_gpt_review_queue.py diff  <iid> [--out 文件]       # 只导出代码/逻辑文件的 diff（不用 checkout，走 GitLab API）
  x3_gpt_review_queue.py done  <iid> <结论 阻断|通过>   # 记为已审（按 MR 当前 head sha 记，一个 MR 只审一次）
为什么：用户 2026-11-23 定「GPT 审查很简单，就是 MR 的时候审一次，专门开个窗口审，GPT 只审代码、逻辑类内容」。
配置表 tsv / 美术 / 多语言不归 GPT 审（配置由 Claude 审）。入口文档：KB/方法论/多模型协同/README_落地方案.md
"""
import argparse, json, os, sys, urllib.request, urllib.parse
API = "https://git.tap4fun.com/api/v4"; PROJ = urllib.parse.quote("x3/x3-project", safe="")
STATE = os.path.expanduser("~/.x3-gpt-review-done.json")
CODE_EXT = (".cs", ".proto", ".lua", ".py", ".go", ".java", ".ts", ".js", ".shader", ".hlsl")
SKIP_PARTS = ("/gdconfig/", "/Gen/", "/Generated/", "/ProtoGen/", "/i18n/", "/Localization/")

def get(path):
    req = urllib.request.Request(API + path, headers={"PRIVATE-TOKEN": os.environ["GITLAB_TAP4FUN_TOKEN"]})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode("utf-8"))

def load():
    try:
        return json.load(open(STATE, encoding="utf-8")) if os.path.exists(STATE) else {}
    except ValueError:
        return {}

def is_code(p):
    p2 = "/" + p
    return p.endswith(CODE_EXT) and not any(s in p2 for s in SKIP_PARTS)

def code_changes(iid):
    ch = get(f"/projects/{PROJ}/merge_requests/{iid}/changes?access_raw_diffs=true")
    return ch, [c for c in ch.get("changes", []) if is_code(c["new_path"]) or is_code(c["old_path"])]

def main():
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest="cmd", required=True)
    l = sub.add_parser("list"); l.add_argument("--author", default="linkang")
    d = sub.add_parser("diff"); d.add_argument("iid", type=int); d.add_argument("--out")
    k = sub.add_parser("done"); k.add_argument("iid", type=int); k.add_argument("verdict", choices=["阻断", "通过"])
    a = ap.parse_args(); st = load()
    if a.cmd == "list":
        mrs = get(f"/projects/{PROJ}/merge_requests?state=opened&author_username={a.author}&per_page=100")
        n = 0
        for mr in mrs:
            if str(mr["iid"]) in st:  # 一个 MR 只审一次
                continue
            _, cc = code_changes(mr["iid"])
            if not cc:
                continue
            n += 1
            print(f"!{mr['iid']}\t{mr['target_branch']}\t{len(cc)}个代码文件\t{mr['title'][:80]}")
        print(f"待审 {n} 个")
    elif a.cmd == "diff":
        ch, cc = code_changes(a.iid)
        txt = f"# !{a.iid} {ch['title']}\n# {ch['source_branch']} -> {ch['target_branch']}  head={ch.get('sha')}\n"
        for c in cc:
            txt += f"\n--- {c['old_path']}\n+++ {c['new_path']}\n{c['diff']}"
        if a.out:
            open(a.out, "w", encoding="utf-8").write(txt); print(f"写入 {a.out}，{len(cc)} 个代码文件")
        else:
            sys.stdout.write(txt)
    elif a.cmd == "done":
        mr = get(f"/projects/{PROJ}/merge_requests/{a.iid}")
        st[str(a.iid)] = {"sha": mr.get("sha"), "verdict": a.verdict}
        json.dump(st, open(STATE, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(f"!{a.iid} 记为已审：{a.verdict}")

if __name__ == "__main__":
    main()
