# -*- coding: utf-8 -*-
r"""X3 配置引用完整性检查（利用 tsv 第3行声明的外键目标表，无数字巧合误报）

背景：tsv merge driver 遇 col0 撞号会自动换号并改引用方；后续一次与「换号前基线」的合并
可能只把引用方那一行合回旧值 ⇒ 引用指向了别人的内容，导表**不报任何错**。
（2026-09-08 实证：船只技能战令-A组 指到了周年巡游-W4海盗礼包。详见 memory
 workflow_x3_config_merge_truth.md「第四层」）

tsv 结构：row0=导出标记(cs/c) row1=类型 row2=**外键目标表名** row3..5=注释/表头 row6+=数据

用法：
  # 全仓扫：所有外键有没有指向不存在的行
  python x3_ref_integrity_check.py --table Pack          # 默认 --repo C:\x3-project
  （2026-09-23 默认仓已切 C:/x3-project；表路径 gdconfig/tsv/；禁用老仓 C:/x3/gdconfig 传进来会被拒 exit2）
  # 只盯 Pack 表：谁引用它 / 哪些是孤儿 / 有没有除id外完全相同的重复行
  python x3_ref_integrity_check.py --repo <repo> --table Pack --orphan --dup
  # 盯几个具体 id，并打印「引用方 -> 被引用行的名字」供肉眼比对（换号后必做）
  python x3_ref_integrity_check.py --repo <repo> --table Pack --ids 130070,130074 --show
退出码：1 = 有 DANGLING（引用了不存在的行）
"""
import argparse, os, sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import x3_repo_root as RR  # noqa: E402  共用仓根判定（拒老仓、gdconfig 自动回退仓根）
FK_ROW, DATA_ROW = 2, 6

# 有些表的 col0 只是「保证不重复的行号」，外键实际指向另一列（如 Reward 的组 id 在 col1）。
# 这里登记 key 列覆盖；命令行 --key-col Table=Col 可临时追加。
KEY_COL = {"Reward": 1}


def load(path):
    with open(path, "rb") as f:
        txt = f.read().decode("utf-8", "replace")
    return [l.split("\t") for l in txt.replace("\r\n", "\n").split("\n") if l.strip()]


def table_name(fn):
    b = os.path.basename(fn)[:-4]
    return b.split("__", 1)[1] if "__" in b else b


def name_of(row):
    """取一行里最像'名字'的列：优先 col2（X3 惯例是备注名），否则第一个含非 ASCII 的列"""
    for c in row[1:9]:
        if c and any(ord(ch) > 127 for ch in c):
            return c
    return row[2] if len(row) > 2 else ""


def dead_window_report(ids, refs, horizon_days):
    """撤配/还原类改动的连坐检查：谁被挂在了一个永不开启的 TimeCycle 上。

    背景（2026-09-15 TC1516 事故）：把一行 TimeCycle 还原成 2099 占位，会让所有
    ShowTime/TimeController 指向它的行「静默永久隐藏/不触发」，导表和 DANGLING 都不报错
    —— 引用是合法的，只是那扇门永远不开。

    除了列出来，还按「引用方表」做横切普查：同表 31 个引用里只有 3 个指向 2099，
    那 3 个就是唯一异类 ⇒ 是意外连坐，而不是「指向 2099 = 故意关掉」的既有惯例。
    """
    import datetime
    tc = ids.get("TimeCycle")
    if not tc:
        print("\n⚠ --dead-window: 仓库里没找到 TimeCycle 表，跳过")
        return
    today = datetime.date.today()

    def never_opens(row):
        # TimeCycle: col4=TriggerType(1=绝对日期 2=开服相对天数) col5=StartTime
        # 只判绝对日期行；相对天数行（"20d 00:00:00"）对每个服都会到，不算永不开启
        if len(row) <= 5 or row[4].strip() != "1":
            return None
        try:
            d = datetime.datetime.strptime(row[5].strip()[:10], "%Y-%m-%d").date()
        except ValueError:
            return None
        return d if (d - today).days > horizon_days else None

    hits, census = [], {}
    for (tgt, v), src in refs.items():
        if tgt != "TimeCycle":
            continue
        row = tc.get(v)
        for t, rid, c in src:
            census.setdefault(t, [0, 0])
            census[t][1] += 1
            if row is None:
                continue
            d = never_opens(row)
            if d:
                census[t][0] += 1
                srow = ids.get(t, {}).get(rid)
                hits.append((t, name_of(srow) if srow else "", rid, c, v, d, name_of(row)))

    print("\n=== 指向「永不开启」TimeCycle 的引用 %d 条（>%d 天后才开 = 实际永久隐藏/不触发）"
          % (len(hits), horizon_days))
    for t, nm, rid, c, v, d, tcnm in sorted(hits):
        print("   %-36s row=%-10s col%-3d -> TC.%-8s start=%s  %s"
              % ("%s[%s]" % (t, nm[:18]), rid, c, v, d, tcnm[:36]))

    print("\n=== 横切普查：该表有几条 TimeCycle 引用挂在永不开启的行上 / 共几条")
    for t in sorted(census, key=lambda x: (-census[x][0], x)):
        bad, tot = census[t]
        flag = "  <- 唯一异类，重点看" if 0 < bad <= 3 and bad < tot * 0.2 else ""
        print("   %-36s %3d / %-4d%s" % (t, bad, tot, flag))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=RR.DEFAULT_REPO, help="x3-project 仓根/worktree（默认 %(default)s）")
    ap.add_argument("--table", help="只关注这张目标表（如 Pack）")
    ap.add_argument("--ids", help="逗号分隔，只关注这些 id")
    ap.add_argument("--orphan", action="store_true", help="报无人引用的行")
    ap.add_argument("--dup", action="store_true", help="报除 col0 外逐列相同的重复行")
    ap.add_argument("--show", action="store_true", help="打印 引用方 -> 被引用行名字")
    ap.add_argument("--all-tables", action="store_true",
                    help="全仓扫（best-effort，噪音大：KEY_COL 未登记的表会整片误报，别当结论）")
    ap.add_argument("--dead-window", action="store_true",
                    help="报「引用指向永不开启的 TimeCycle」(2099 占位等)，并按引用方表横切普查抓唯一异类。"
                         "配 --table TimeCycle 且不要带 --ids")
    ap.add_argument("--dead-window-days", type=int, default=365,
                    help="StartTime 距今超过这么多天即视为'永不开启'（默认 365）")
    ap.add_argument("--key-col", action="append", default=[],
                    help="覆盖某表的主键列，如 Reward=1（col0 只是行号时用）")
    a = ap.parse_args()

    for kv in a.key_col:
        t, c = kv.split("=")
        KEY_COL[t] = int(c)

    if not a.table and not a.all_tables:
        print("用法：默认必须 --table <目标表>（精确可信）。")
        print("     全仓 best-effort 扫描请显式加 --all-tables —— 注意 KEY_COL 只登记了 Reward，")
        print("     其余「col0 不是主键」的表会整片报 DANGLING，那是工具的假阳性不是配置问题。")
        return 2

    tdir = os.path.join(RR.gdconfig_dir(a.repo), "tsv")   # 拒老仓
    files = [os.path.join(tdir, f) for f in os.listdir(tdir) if f.endswith(".tsv")]
    rows, ids = {}, {}
    for p in files:
        r = load(p)
        if len(r) <= DATA_ROW:
            continue
        t = table_name(p)
        rows[t] = r
        # 只认 col0 是纯整数的行；表头下方还有若干枚举/注释行会混进来
        kc = KEY_COL.get(t, 0)
        ids[t] = {x[kc]: x for x in r[DATA_ROW:] if len(x) > kc and x[kc].isdigit()}

    focus = set(a.ids.split(",")) if a.ids else None
    dangling, refs = [], {}
    for p in files:
        r = rows.get(table_name(p))
        if not r or len(r) <= FK_ROW:
            continue
        fk = r[FK_ROW]
        for col, tgt in enumerate(fk):
            tgt = tgt.strip()
            if not tgt or tgt not in ids:
                continue
            if a.table and tgt != a.table:
                continue
            for row in r[DATA_ROW:]:
                if col >= len(row) or not row[col]:
                    continue
                for v in row[col].replace(",", "|").split("|"):
                    v = v.strip()
                    if not v or not v.lstrip("-").isdigit():
                        continue
                    if v in ("0", "-1"):        # 空引用惯例值
                        continue
                    if focus and v not in focus:
                        continue
                    refs.setdefault((tgt, v), []).append((table_name(p), row[0], col))
                    if v not in ids[tgt]:
                        dangling.append((table_name(p), row[0], col, tgt, v))

    # 某个目标表若"绝大多数引用都不存在"，几乎必然是它的主键列不是 col0，而不是真断链
    per_tgt_bad, per_tgt_all = {}, {}
    for _, _, _, tgt, _ in dangling:
        per_tgt_bad[tgt] = per_tgt_bad.get(tgt, 0) + 1
    for (tgt, _v), src in refs.items():
        per_tgt_all[tgt] = per_tgt_all.get(tgt, 0) + len(src)
    suspect = {t for t, n in per_tgt_bad.items() if n > 20 and n / max(per_tgt_all.get(t, 1), 1) > 0.5}
    for t in sorted(suspect):
        print("⚠ 目标表 %s 的引用 %d/%d 都指不到 —— 几乎肯定是它的主键列不是 col0，"
              "用 --key-col %s=<列号> 指定后重跑（已从下面的 DANGLING 里剔除）"
              % (t, per_tgt_bad[t], per_tgt_all.get(t, 0), t))
    dangling = [d for d in dangling if d[3] not in suspect]

    if dangling:
        print("🔴 DANGLING（引用了不存在的行）%d 条" % len(dangling))
        for t, rid, c, tgt, v in dangling[:80]:
            print("   %-42s row=%-10s col%-3d -> %s.%s 不存在" % (t, rid, c, tgt, v))
    else:
        print("✅ DANGLING: 无")

    if a.show:
        print("\n=== 引用方 -> 被引用行 (肉眼比对名字/价格是否对得上)")
        for (tgt, v), src in sorted(refs.items(), key=lambda x: x[0][1]):
            nm = name_of(ids[tgt][v]) if v in ids[tgt] else "🔴不存在"
            for t, rid, c in src:
                srow = ids.get(t, {}).get(rid)
                print("   %-40s row=%-8s col%-3d -> %s.%-9s %s"
                      % ("%s[%s]" % (t, (name_of(srow)[:22] if srow else "")), rid, c, tgt, v, nm[:40]))

    if a.dead_window:
        dead_window_report(ids, refs, a.dead_window_days)

    if a.orphan and a.table:
        used = {v for (tg, v) in refs if tg == a.table}
        orp = [i for i in ids[a.table] if i not in used and (not focus or i in focus)]
        if not focus:
            print("\n⚠ --orphan 不配 --ids 时噪音极大：很多行是被代码/商城动态引用的，"
                  "不在 tsv 外键里。只在'换号审计'场景配 --ids 用。")
        print("\n=== %s 无人引用 %d 行（换号后出现 = 引用方没跟上，不是'预留'）" % (a.table, len(orp)))
        for i in sorted(orp)[:80]:
            print("   %-10s %s" % (i, name_of(ids[a.table][i])[:50]))

    if a.dup and a.table:
        seen, dups = {}, []
        for i, row in ids[a.table].items():
            k = tuple(row[1:])
            if k in seen:
                dups.append((seen[k], i, name_of(row)))
            else:
                seen[k] = i
        print("\n=== %s 除 col0 外逐列相同的重复行 %d 组" % (a.table, len(dups)))
        for x, y, nm in dups[:60]:
            print("   %-10s == %-10s  %s" % (x, y, nm[:50]))

    return 1 if dangling else 0


if __name__ == "__main__":
    sys.exit(main())
