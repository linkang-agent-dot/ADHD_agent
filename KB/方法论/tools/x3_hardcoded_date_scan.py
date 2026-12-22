# -*- coding: utf-8 -*-
r"""X3 节日配置「写死上线日期」排查：圈节日行(ActvOnline GroupId + 名字关键字)→追 TimeCycle 引用，报 TriggerType=1/DurationType=2；再扫节日行里的字面日期。
用法: python x3_hardcoded_date_scan.py [ref=origin/dev_festival] [组号逗号分隔=168,173,163,178,503,3740] [关键字正则=黑五|感恩|...]
注意: 只按行名关键字圈非 ActvOnline 行，Skin.UnlockDate 这类行名无关键字的会漏 → 另跑 git grep -E "2026[-/]1[0-2][-/][0-9]{2}" 兜底。11-12 黑五实例见 KB 产出-数值设计\X3_11月黑五节日\第一周×今日合入_审查_20261112\写死上线日期排查.md"""
import csv,subprocess,io,re,sys
REF=sys.argv[1] if len(sys.argv)>1 else 'origin/dev_festival'
def git(*a): return subprocess.run(['git','-C','C:/x3-project',*a],capture_output=True).stdout.decode('utf-8','replace')
files=[f for f in git('ls-tree','-r','--name-only',REF,'gdconfig/tsv').split('\n') if f.endswith('.tsv') and '/i18n/' not in f]
def load(f):
    rows=list(csv.reader(io.StringIO(git('show',f'{REF}:{f}')),delimiter='\t'))
    hi=next((i for i,r in enumerate(rows) if r and r[0]=='ID'),None)
    return rows,hi
BFKEY=re.compile(sys.argv[3] if len(sys.argv)>3 else r'黑五|感恩|BlackFriday|blackfriday|_bf_|3735|省省卡|黑金')
# BF ActvOnline AO set
rows,hi=load('gdconfig/tsv/ActvOnline__ActvOnline.tsv');H=rows[hi];G=H.index('GroupId')
BFAO={r[0] for r in rows[hi+1:] if r and len(r)>G and (r[G] in (sys.argv[2] if len(sys.argv)>2 else '168,173,163,178,503,3740').split(',') or BFKEY.search(r[1]))}
tcrefs={}  # tc -> list of (table,row,col,name)
dates=[]
DATE=re.compile(r'20\d\d-\d\d-\d\d')
for f in files:
    rows,hi=load(f)
    if hi is None: continue
    H=rows[hi]; refrow=rows[2] if len(rows)>2 else []; typ=rows[1] if len(rows)>1 else []
    tccols=[i for i,v in enumerate(refrow) if 'TimeCycle' in v]+[i for i,h in enumerate(H) if re.search(r'TimeCycle|TimeController|TCID|HeadShowTime',h) and not ('TimeCycle' in (refrow[i] if i<len(refrow) else ''))]
    tccols=sorted(set(tccols))
    for r in rows[hi+1:]:
        if not r or not r[0]: continue
        isbf = r[0] in BFAO if 'ActvOnline__ActvOnline' in f else bool(BFKEY.search('\t'.join(r[:4])))
        if not isbf: continue
        for i in tccols:
            if i<len(r) and r[i] and r[i]!='0':
                for t in re.split(r'[|,;]',r[i]):
                    if t.isdigit() and t!='0': tccols and tcrefs.setdefault(t,[]).append((f.split('/')[-1][:-4],r[0],H[i],r[1][:50]))
        for i,v in enumerate(r):
            if DATE.search(v) and i>1 and (i>=len(typ) or 'string' not in typ[i] or 'Date' in H[i] or 'Time' in H[i]):
                dates.append((f.split('/')[-1][:-4],r[0],H[i] if i<len(H) else i,v[:40],r[1][:50]))
# TC details
rows,hi=load('gdconfig/tsv/TimeCycle__TimeCycle.tsv');TC={r[0]:r for r in rows[hi+1:] if r}
print('== BF TC refs (TriggerType=1 绝对时间 / DurationType=2 固定结束):')
for t,refs in sorted(tcrefs.items(),key=lambda x:int(x[0])):
    r=TC.get(t)
    if not r: print('TC',t,'MISSING',refs[:2]);continue
    flag = r[4]=='1' or r[6]=='2'
    if flag: print('TC',t,'Trig',r[4],'Start',r[5],'DurT',r[6],'Dur',r[7],'|',r[1][:60],'\n    <-',refs[:4],'+%d'%(len(refs)-4) if len(refs)>4 else '')
print('== BF rows with literal dates (non-TC):')
for d in dates: print(d)
print('BFAO',len(BFAO),'TC refs',len(tcrefs))
