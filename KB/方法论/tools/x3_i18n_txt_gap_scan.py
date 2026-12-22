# -*- coding: utf-8 -*-
"""X3 全表 TXT_ 字段 i18n 缺 key 扫描（按 ref 读，只读）。

为什么有它：precheck.py 的 I18N-01/PACK-07 只查「活动名/描述 + 礼包名」，
2026-10-10 万圣封包前它报 20 个缺 key，全表扫实际是 222 个（道具/皮肤/头衔/头像框/ChainPack/积分阶段/榜单名…）。
导表不校验 i18n，缺 key 客户端显示空串，能一路上线。

判据：每张 tsv 第 5 行（idx4）标 TXT_ 的列 = 要翻的字段；key = TXT_<表名(__后)>_<字段名(idx5)>_<col0 ID>
      （同 gdconfig/Tools/gen_i18n/gen_i18n_imp.py:122）。Text 表 key 只认 col0（拆 `|`），col2 是旧 key 备份不算。
只报「本分支新增/改过文本」的缺口：跟 --base 比，cn 一样的老缺口（全表 1.5 万条历史欠账）不报。

用法：
  python x3_i18n_txt_gap_scan.py --ref origin/dev_festival --base origin/master [--out gaps.json]
  （内部 git archive 两个 ref 的 gdconfig/tsv 到临时目录，不碰工作区）
"""
import argparse, collections, csv, glob, io, json, os, subprocess, sys, tarfile, tempfile

csv.field_size_limit(10 ** 8)


def extract(repo, ref, dst):
    p = subprocess.run(['git', '-C', repo, 'archive', ref, 'gdconfig/tsv'], capture_output=True)
    if p.returncode:
        sys.exit('git archive 失败 %s: %s' % (ref, p.stderr.decode('utf-8', 'ignore')))
    tarfile.open(fileobj=io.BytesIO(p.stdout)).extractall(dst)
    return os.path.join(dst, 'gdconfig', 'tsv')


def read(p):
    return list(csv.reader(io.open(p, encoding='utf-8', newline=''), delimiter='\t'))


def text_keys(tsv):
    ks = set()
    for r in read(os.path.join(tsv, 'i18n', 'Text__Text.tsv'))[4:]:
        if r:
            ks.update(k.strip() for k in r[0].split('|') if k.strip())
    return ks


def txt_cells(tsv):
    out = {}
    for p in glob.glob(os.path.join(tsv, '*.tsv')):
        name = os.path.basename(p)[:-4]
        tname = name.split('__')[-1]
        try:
            rows = read(p)
        except Exception:
            continue
        if len(rows) < 6:
            continue
        idx = [i for i, c in enumerate(rows[4]) if c.startswith('TXT_')]
        for r in rows[6:]:
            if not r or not r[0].strip():
                continue
            for i in idx:
                v = r[i].strip() if i < len(r) else ''
                if v and not v.startswith('TXT_'):
                    out['TXT_%s_%s_%s' % (tname, rows[5][i].strip(), r[0].strip())] = (name, v)
    return out


def main():
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('--repo', default=r'C:\x3-project')
    ap.add_argument('--ref', required=True)
    ap.add_argument('--base', default='origin/master', help='对照基线；cn 与基线相同的老缺口不报')
    ap.add_argument('--out', help='缺口明细写 json')
    a = ap.parse_args()
    tmp = tempfile.mkdtemp(prefix='i18ngap_')
    cur = extract(a.repo, a.ref, os.path.join(tmp, 'cur'))
    base = extract(a.repo, a.base, os.path.join(tmp, 'base'))
    df, bs, keys = txt_cells(cur), txt_cells(base), text_keys(cur)
    gaps = [(k, v) for k, v in df.items() if k not in keys and bs.get(k) != v]
    print('TXT 单元格 %d · 本分支新增/改动且缺 key %d' % (len(df), len(gaps)))
    for t, n in collections.Counter(v[0] for _, v in gaps).most_common():
        print('  %-45s %d' % (t, n))
    for k, (t, v) in gaps[:400]:
        print(k, '|', v[:50].replace('\n', ' '))
    if a.out:
        json.dump(gaps, io.open(a.out, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    sys.exit(1 if gaps else 0)


if __name__ == '__main__':
    main()
