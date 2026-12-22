# -*- coding: utf-8 -*-
"""审查台账验收：行数没被删、每行结论合法、证据不是空话。不过 = 审查没完成，不许交给用户。
用法：python verify_ledger.py <build_review 的产出目录>
"""
import csv, io, json, os, re, sys
try:
    sys.stdout.reconfigure(encoding='utf-8')
except Exception:
    pass

csv.field_size_limit(10 ** 7)
OK = {'通过', '不通过', '不适用'}
EMPTY = re.compile(r'^(已检查|已查|无问题|没问题|正常|ok|同上|见上|通过|n/?a|-|—)?$', re.I)


def main():
    d = sys.argv[1]
    meta = json.load(io.open(os.path.join(d, 'meta.json'), encoding='utf-8'))
    bad, fails, cnt = [], [], {'通过': 0, '不通过': 0, '不适用': 0}
    for name, n in meta['rows'].items():
        rows = list(csv.DictReader(io.open(os.path.join(d, name), encoding='utf-8-sig')))
        if len(rows) != n:
            bad.append('%s 行数 %d ≠ 生成时 %d（删行/加行了）' % (name, len(rows), n))
        for r in rows:
            v, ev = (r.get('结论') or '').strip(), (r.get('证据') or '').strip()
            if v not in OK:
                bad.append('%s 结论非法/空：「%s」' % (r['条目ID'], v)); continue
            if EMPTY.match(ev) or (len(ev) < 8 and not ev.startswith('机检：')):
                bad.append('%s 证据是空话：「%s」' % (r['条目ID'], ev)); continue
            cnt[v] += 1
            if v == '不通过':
                fails.append('%s | %s | %s' % (r['条目ID'], r['条目原文'][:60], ev[:160]))
    print('通过 %d / 不通过 %d / 不适用 %d' % (cnt['通过'], cnt['不通过'], cnt['不适用']))
    if bad:
        print('❌ 审查未完成（%d 处）：' % len(bad))
        bad.sort(key=lambda b: '行数' not in b)
        for b in bad[:40]: print('  ' + b)
        if len(bad) > 40: print('  …另 %d 处' % (len(bad) - 40))
        sys.exit(1)
    print('✅ 台账完整')
    for f in fails: print('  不通过：' + f)


if __name__ == '__main__':
    main()
