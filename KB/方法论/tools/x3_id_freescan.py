# -*- coding: utf-8 -*-
"""X3 配置表 ID 段位空闲扫描：给定表+ID列+区间，打印已占用与首个连续空闲段。

命令行（2026-09-23 新增）：
    python x3_id_freescan.py --table Pack__Pack.tsv --col 0 --range 2026100-2026199 [--need 5] [--repo C:/x3-project]
    python x3_id_freescan.py --table i18n/Text__Text.tsv ...        # 子目录表写相对 tsv/ 的路径
也可当库用：import x3_id_freescan as F; F.REPO = r'<gdconfig 目录>'; F.report(label, 文件, lo, hi, idcol, ds, need)

☠ 只读**磁盘工作区**，看不到别的分支已占的号 —— 判空闲请再用 x3_id_crossbranch_check.py 跨 dev/dev_festival 复核。
☠ 2026-09-23 默认已切 x3-project（读 C:/x3-project/gdconfig/tsv）；老仓 C:/x3/gdconfig 及 gdcfg-* worktree
  2026-09-22 起全禁用（连查询都不许），传过来会直接拒绝。旧版把 sys.argv[1] 当仓根、默认值是老仓 worktree，已去掉。
"""
import argparse,csv,os,sys,re
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import x3_repo_root as RR  # noqa: E402  共用仓根判定（拒老仓）
REPO=None   # gdconfig 目录（下面有 tsv/）；None=默认 x3-project，首次用到时解析

def ids(f, idcol=0, datastart=6):
    global REPO
    REPO=RR.gdconfig_dir(REPO)
    p=os.path.join(REPO,'tsv',f)
    out=set()
    with open(p,encoding='utf-8') as fh:
        for i,r in enumerate(csv.reader(fh,delimiter='\t')):
            if i<datastart or not r: continue
            v=r[idcol].strip()
            if re.fullmatch(r'\d+',v): out.add(int(v))
    return out

def report(label,f,lo,hi,idcol=0,ds=6,need=1):
    s=ids(f,idcol,ds)
    used=sorted(x for x in s if lo<=x<=hi)
    # first free run of length `need`
    free=[]
    x=lo
    while x<=hi:
        run=[]
        while x<=hi and x not in s and len(run)<need:
            run.append(x); x+=1
        if len(run)==need:
            free=run; break
        x+=1
    print(f'--- {label} [{f}] range {lo}-{hi}')
    print(f'    used({len(used)}): {used[-25:] if len(used)>25 else used}')
    print(f'    max={max(used) if used else None}  首个{need}连空闲: {free}')

if __name__=='__main__':
    ap=argparse.ArgumentParser(description='X3 配置表 ID 段位空闲扫描（读磁盘 gdconfig/tsv）')
    ap.add_argument('--table',required=True,help='相对 tsv/ 的表路径，如 Pack__Pack.tsv')
    ap.add_argument('--col',type=int,default=0,help='ID 列（0 基，默认 0）')
    ap.add_argument('--range',required=True,help='号段 lo-hi，如 2026100-2026199')
    ap.add_argument('--need',type=int,default=1,help='要找的连续空闲个数（默认 1）')
    ap.add_argument('--datastart',type=int,default=6,help='数据起始行（0 基，默认 6）')
    ap.add_argument('--repo',default=RR.DEFAULT_REPO,help='x3-project 仓根/worktree 根或其 gdconfig 目录（默认 C:/x3-project；老仓一律拒绝）')
    a=ap.parse_args()
    m=re.fullmatch(r'(\d+)-(\d+)',a.range.strip())
    if not m:
        ap.error('--range 格式应为 lo-hi')
    REPO=RR.gdconfig_dir(a.repo)
    print(f'gdconfig 目录: {REPO}')
    report(a.table,a.table,int(m.group(1)),int(m.group(2)),a.col,a.datastart,a.need)
