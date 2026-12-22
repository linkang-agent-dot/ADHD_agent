"""周蒸馏第 3.5 步：把窗口内非 lint 条目按 note 关键词分桶（看 note 不看 key）。

用法: python scripts/note_bucket.py <冻结快照.jsonl> --from N [--show 桶名,桶名|all]
  N = checkpoint 的 merged_through_line 原值（从 N+1 行起算，与 gate_audit.py 一致）。
输出: 去重条数（同日同 note 只计 1）+ 各桶计数 + 指定桶的逐条明细（行号 / kind / note 前 80 字）。
桶是按顺序首个命中归属的粗分，只用来缩小人工复看范围；数字写进报告时标「约」。
新工具/新坑成簇时（如 2026-11-20 的 AWM），在 BUCKETS 里加一行即可。
本文件刻意不含反斜杠字面量（工具层会吃掉双反斜杠）。
"""
import json, re, sys, collections

BUCKETS = [
    ('agents_dead_path', r'AGENTS|Codex项目memory|Codex知识库|Codex镜像|Codex memory|旧Codex'),
    ('awm', r'(?i)awm'),
    ('gui_gate_noise', r'GUI|gui_sop'),
    ('inline_py_quote', r'(内联|内嵌|塞进|-c参数).*(Python|引号|括号)|Python.*(括号|引号)|括号(错配|多写|缺失|错误)|引号(未闭合|被|导致|跨层)'),
    ('apply_patch', r'锚点|apply_patch|补丁|hunk'),
    ('encoding', r'(?i)utf-?8|gbk|编码|ffprobe'),
    ('sparse', r'(?i)sparse|稀疏'),
    ('tsv', r'(?i)tsv|主键'),
    ('shape', r'(?i)json|形状|list|dict|null|空值|为空|字段|顶层|数组|KeyError|序列化'),
    ('path_guess', r'猜|未验证|未核|不存在|恢复后|恢复上下文|压缩恢复|死路径|PATH|路径|文件名|目录'),
    ('unity', r'(?i)unity|桥接|play|域重载'),
    ('media', r'(?i)grfal|视频|seadance|SBS|GIF|返图'),
    ('git', r'(?i)git|MR|commit|提交'),
]


def main():
    a = sys.argv[1:]
    if not a or '--from' not in a:
        print(__doc__); sys.exit(2)
    snap = a[0]
    start = int(a[a.index('--from') + 1])
    show = a[a.index('--show') + 1].split(',') if '--show' in a else ['path_guess', 'other']
    lines = open(snap, encoding='utf-8').read().splitlines()
    seen, cnt, rows, dup = set(), collections.Counter(), collections.defaultdict(list), 0
    for i, x in enumerate(lines[start:], start=start + 1):
        r = json.loads(x)
        if r.get('kind') == 'lint':
            continue
        n = r.get('note', '')
        k = (r.get('date'), n)
        if k in seen:
            dup += 1; continue
        seen.add(k)
        for name, pat in BUCKETS:
            if re.search(pat, n):
                break
        else:
            name = 'other'
        cnt[name] += 1
        rows[name].append((i, r.get('kind', '?')[0], n[:80]))
    sys.stdout.reconfigure(encoding='utf-8')
    print('窗口第 %d 行起；同日同 note 去重 %d 条；非 lint 去重后 %d 条' % (start + 1, dup, sum(cnt.values())))
    for k, v in cnt.most_common():
        print('  %-18s %d' % (k, v))
    for k in (cnt if show == ['all'] else show):
        print('\n== ' + k)
        for t in rows.get(k, []):
            print(*t)


if __name__ == '__main__':
    main()
