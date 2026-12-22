# usage: row.py <table> <col> <regex> [ref] [--cn]  -> header=value for matching rows
import sys,subprocess,re,csv,io
sys.stdout.reconfigure(encoding='utf-8')
a=[x for x in sys.argv[1:] if not x.startswith('--')]
t,col,pat=a[0],int(a[1]),a[2]; ref=a[3] if len(a)>3 else 'origin/dev_festival'
raw=subprocess.run(['git','-C',r'C:\x3-project','show',f'{ref}:gdconfig/tsv/{t}.tsv'],capture_output=True).stdout.decode('utf-8','replace')
R=list(csv.reader(io.StringIO(raw),delimiter='\t'))
hi=next(i for i in range(10) if R[i] and R[i][0] in('ID','Id','id'))
H=R[hi]; CN=R[hi-1]
rx=re.compile(pat)
for c in R[hi+1:]:
    if len(c)>col and rx.fullmatch(c[col]):
        print('--', ' | '.join(f'[{i}]{H[i] if i<len(H) else "?"}{"("+CN[i][:8]+")" if "--cn" in sys.argv and i<len(CN) else ""}={v}' for i,v in enumerate(c) if v!=''))
