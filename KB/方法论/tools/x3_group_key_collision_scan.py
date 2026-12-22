# -*- coding: utf-8 -*-
"""扫描 X3 gdconfig 里「组内复合键 -> 单个ID」字典的后写覆盖(silent last-write-wins)。
导表 def 里形如  D[item.A]["X"][Key] = item.ID  的结构, 同一 (A, Key) 出现两次 = 静默覆盖。
用法: python x3_group_key_collision_scan.py [<repo_root>|--repo C:/x3-project] [--ref origin/master]
2026-09-23 默认仓已切 C:/x3-project：def 读磁盘 gdconfig/Tools/table_exporter/def，
tsv 走 gdconfig/tsv/（带 --ref 时 git 在仓根跑，防嵌套老仓 checkout 坑）；禁用老仓会被拒。
"""
import re, os, sys, csv, io, glob, subprocess, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import x3_repo_root as RR  # noqa: E402  共用仓根判定（拒老仓、gdconfig 自动回退仓根）
from collections import defaultdict

ASG = re.compile(r'^\s*(\w+)((?:\[[^\]]+\])+)\s*=\s*(item\.\w+)\s*$')
KEYDEF = re.compile(r'^\s*(\w+)\s*=\s*(.+?)\s*$')
ITEMREF = re.compile(r'item\.(\w+)')

def read_tsv(path=None, blob=None):
    f = io.StringIO(blob) if blob is not None else io.open(path, encoding='utf-8', newline='')
    rows = list(csv.reader(f, delimiter='\t'))
    return rows

def build_index(root, ref):
    """def 前缀 -> tsv 路径 (tsv 名 File__Sheet.tsv, def 名 sheet_def.py)"""
    idx = {}
    if ref:
        names = subprocess.run(['git','-C',root,'ls-tree','-r','--name-only',ref],
                               capture_output=True, text=True, encoding='utf-8', errors='replace').stdout.split('\n')
        names = [n for n in names if n.startswith(RR.TSV) and n.endswith('.tsv')]
    else:
        names = [RR.TSV+os.path.basename(p) for p in glob.glob(os.path.join(RR.tsv_dir(root),'*.tsv'))]
    for n in names:
        base = os.path.basename(n)[:-4]
        sheet = base.split('__')[-1].lower()
        idx.setdefault(sheet, n)
    return idx

def get_blob(root, ref, path):
    if ref:
        r = subprocess.run(['git','-C',root,'show','%s:%s'%(ref,path)], capture_output=True, text=True, encoding='utf-8')
        return r.stdout if r.returncode==0 else None
    p=os.path.join(root,path)
    return io.open(p,encoding='utf-8',newline='').read() if os.path.exists(p) else None

def main():
    ap = argparse.ArgumentParser(description='组内复合键 -> 单ID 字典的静默覆盖扫描')
    ap.add_argument('repo_pos', nargs='?', default=None, metavar='repo_root', help='同 --repo（兼容旧用法）')
    ap.add_argument('--repo', default=None, help='x3-project 仓根/worktree（默认 %s）' % RR.DEFAULT_REPO)
    ap.add_argument('--ref', default=None, help='读该 ref 的 tsv；不给=读工作区')
    a = ap.parse_args()
    root = RR.resolve(a.repo or a.repo_pos)
    ref = a.ref
    defdir = os.path.join(root,'gdconfig','Tools','table_exporter','def')   # def 永远读磁盘
    tsvidx = build_index(root, ref)
    total_findings = 0
    for dp in sorted(glob.glob(os.path.join(defdir,'*_def.py'))):
        sheet = os.path.basename(dp)[:-len('_def.py')]
        src = io.open(dp,encoding='utf-8').read().splitlines()
        keydefs = {}
        for ln in src:
            m = KEYDEF.match(ln)
            if m and ITEMREF.search(m.group(2)) and '[' not in m.group(1):
                keydefs[m.group(1)] = m.group(2)
        targets = []
        for ln in src:
            m = ASG.match(ln)
            if not m: continue
            idxs = re.findall(r'\[([^\]]+)\]', m.group(2))
            exprs = []
            ok = True
            for ix in idxs:
                ix = ix.strip()
                if ix.startswith('"') or ix.startswith("'"):
                    continue                      # 固定字段名, 不参与 key
                e = keydefs.get(ix, ix)
                if not ITEMREF.search(e): ok = False; break
                exprs.append(e)
            # 只关心「组合键」: 至少两层 item 索引, 或单层但 key 是复合表达式
            if not ok or not exprs: continue
            composite = len(exprs) >= 2 or any(not re.fullmatch(r'item\.\w+', e) for e in exprs)
            if not composite: continue
            targets.append((exprs, m.group(3), ln.strip()))
        if not targets: continue
        tsvpath = tsvidx.get(sheet)
        if not tsvpath:
            print('[skip] %-34s 找不到对应 tsv' % sheet); continue
        blob = get_blob(root, ref, tsvpath)
        if blob is None: continue
        rows = read_tsv(blob=blob)
        if len(rows) < 7: continue
        fields = rows[5]
        col = {f.strip(): i for i, f in enumerate(fields) if f.strip()}
        for exprs, valexpr, raw in targets:
            need = set()
            for e in exprs+[valexpr]: need |= set(ITEMREF.findall(e))
            if not need <= set(col): 
                continue
            seen = {}
            dups = []
            for r in rows[6:]:
                if not r or not r[0].strip(): continue
                env = {}
                bad=False
                for f in need:
                    v = r[col[f]].strip() if col[f] < len(r) else ''
                    try: env[f] = int(v)
                    except ValueError: bad=True; break
                if bad: continue
                class It:  pass
                it = It()
                for k,v in env.items(): setattr(it,k,v)
                try:
                    key = tuple(eval(e, {'__builtins__':{}}, {'item':it}) for e in exprs)
                    val = eval(valexpr, {'__builtins__':{}}, {'item':it})
                except Exception: continue
                if key in seen and seen[key] != val:
                    dups.append((key, seen[key], val))
                seen[key] = val
            if dups:
                total_findings += len(dups)
                print('\n🔴 %s  (%s)' % (sheet, tsvpath))
                print('   语句: %s' % raw)
                for key,old,new in dups[:15]:
                    print('   键 %-28s : %s  被  %s  覆盖' % (key, old, new))
                if len(dups)>15: print('   ... 共 %d 处' % len(dups))
    print('\n==== 合计覆盖点: %d ====' % total_findings)

main()
