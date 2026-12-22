# -*- coding: utf-8 -*-
"""
Trino 查询小包装（X3 数仓）——查询 + 中文修复 + 表格化输出

为什么有这个：`skills\\ai-to-sql\\scripts\\query_trino.py` 吐的 JSON 里中文是
「UTF-8 字节被当 GBK 解读」的双重编码（显示成 鍦ｈ癁），每次查都要手写一段管道修，重复三次以上就固化。

用法:
    python trino_q.py --sql "SELECT ..."                 # 表格输出
    python trino_q.py --sql "..." --limit 500 --json     # 原始 JSON（已修中文）
    python trino_q.py --file q.sql                       # 从文件读 SQL
    python trino_q.py --sql "..." --bg out.json          # 长查询：自己重定向后台跑更合适

☠ 查 ods_user_asset 拥有人数的性能配方（实测三次超时才通）:
   ①精确 asset_id IN(...) 别用 LIKE  ②必带 partition_date 窄窗口
   ③别加 TRY_CAST(server_id) 服段条件（挡不住扫描还拖慢）
   ④仍可能超 120s ⇒ 用 Bash 的 run_in_background 跑
   详见 memory reference_x3_datain_asset_query
"""
import io, os, sys, json, argparse, subprocess

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

QUERY_TRINO = os.path.join("C:", os.sep, "ADHD_agent", "skills", "ai-to-sql", "scripts", "query_trino.py")


# 双重编码（UTF-8 字节被当 GBK 读）的典型特征字
_DBL = set("锟鍦銮閿鎴鐢氬瑙嗗鏄惧潃")


def fix_cn(x):
    """只在检测到双重编码特征时才还原，避免把正常中文改坏"""
    if not isinstance(x, str) or not any(c in _DBL for c in x):
        return x
    try:
        r = x.encode("gbk", "replace").decode("utf-8", "replace")
        return r if "�" not in r else x
    except Exception:
        return x


def run(sql, limit, datasource):
    """返回 (json_obj_or_None, 诊断串)。
    ☠ 编码：query_trino.py 的输出编码不稳定（GBK / UTF-8 / 双重编码都见过）——
    所以在 bytes 层试两种解码，选没有替换字符 U+FFFD 的那个。"""
    cmd = [sys.executable, QUERY_TRINO, "--sql", sql, "--limit", str(limit), "--datasource", datasource]
    p = subprocess.run(cmd, capture_output=True)
    raw = p.stdout
    best = None
    for enc in ("gbk", "utf-8"):
        try:
            t = raw.decode(enc)
        except Exception:
            continue
        try:
            j = json.loads(t)
        except Exception:
            continue
        if "�" not in t:
            return j, ""
        if best is None:
            best = j
    if best is not None:
        return best, "(编码有替换字符，中文可能不准)"
    return None, "returncode=%d stdout=%r stderr=%r" % (
        p.returncode, raw[:300], p.stderr.decode("utf-8", "replace")[:300])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sql")
    ap.add_argument("--file", help="从文件读 SQL")
    ap.add_argument("--limit", type=int, default=200)
    ap.add_argument("--datasource", default="TRINO_HF", choices=["TRINO_HF", "TRINO_AWS"])
    ap.add_argument("--json", action="store_true", help="输出修好中文的原始 JSON")
    a = ap.parse_args()

    sql = a.sql
    if a.file:
        sql = io.open(a.file, encoding="utf-8").read()
    if not sql:
        ap.error("需要 --sql 或 --file")

    j, diag = run(sql, a.limit, a.datasource)
    if j is None:
        print("[FAIL] 查询没返回可解析的 JSON")
        print(diag)
        return 1
    # 🔴 关键：把「查询失败」和「0 行」分开报 —— 502/超时会返回 {"error": ...}，
    #    早期版本把它显示成 "(0 rows)"，直接导致把失败误读成「没人拥有」的错误结论。
    if isinstance(j, dict) and j.get("error"):
        print("[FAIL] 服务端返回错误（不是 0 行！别当成没数据）：")
        print("  %s" % j["error"])
        print("  常见原因：查询太重被网关拒（502 Bad Gateway）/ 超时。")
        print("  对策：缩窄 partition_date、拆成小批 asset_id、去掉服段 TRY_CAST。")
        return 2
    if "columns" not in j and "data" not in j:
        print("[FAIL] 返回结构不认识（既无 columns 也无 data），原样输出：")
        print(json.dumps(j, ensure_ascii=False)[:800])
        return 3
    if diag:
        print("[WARN] %s" % diag)

    cols = j.get("columns", [])
    rows = [{k: fix_cn(v) for k, v in r.items()} for r in j.get("data", [])]

    if a.json:
        print(json.dumps({"columns": cols, "data": rows, "row_count": j.get("row_count")},
                         ensure_ascii=False, indent=2))
        if len(rows) >= a.limit:
            sys.stderr.write("[WARN] 行数达 --limit(%d)，可能被静默截断\n" % a.limit)
        return 0

    if not rows:
        print("(0 rows)")
        return 0


    def w(s):
        s = str(s)
        return sum(2 if ord(c) > 0x2E80 else 1 for c in s)   # 中文按 2 列宽

    widths = {c: max(w(c), max(w(r.get(c, "")) for r in rows)) for c in cols}
    def pad(s, n):
        return str(s) + " " * max(0, n - w(s))

    print("  ".join(pad(c, widths[c]) for c in cols))
    print("  ".join("-" * widths[c] for c in cols))
    for r in rows:
        print("  ".join(pad(r.get(c, ""), widths[c]) for c in cols))
    print("--- %s rows" % j.get("row_count"))
    # ☠ query_trino.py 会 rows[:limit] 静默截断（默认 100，本包装默认 200），
    #    截断后的结果看起来像"业务上真的只有这么多"（2026-09-18 按天差集时把 113 服看成 13 服）。
    if len(rows) >= a.limit:
        print("[WARN] 返回行数 %d 已达 --limit（%d）⇒ **极可能被静默截断**，"
              "加大 --limit 重跑再下结论。" % (len(rows), a.limit))
    return 0


if __name__ == "__main__":
    sys.exit(main())
