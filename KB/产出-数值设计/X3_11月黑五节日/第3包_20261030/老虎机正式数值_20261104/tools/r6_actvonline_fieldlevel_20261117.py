import io, subprocess
def show(ref):
    return subprocess.run(['git','-C',r'C:\x3-project','show',ref+':gdconfig/tsv/ActvOnline__ActvOnline.tsv'],capture_output=True,check=True).stdout.decode('utf-8').split('\n')
def cells(l): return (l[:-1] if l.endswith('\r') else l).split('\t')
B={cells(l)[0]:cells(l) for l in show('d99dbc18caa') if l}
H={cells(l)[0]:cells(l) for l in show('1ae94da6713') if l}
for k in ('103792','103794','103795'):
    diff=[i for i in range(max(len(B[k]),len(H[k]))) if (B[k]+['']*99)[i]!=(H[k]+['']*99)[i]]
    print(k,'changed cols',diff,[ (B[k][i],H[k][i]) for i in diff])
p=r'D:/X3Worktrees/slot-r6-df-20261117/gdconfig/tsv/ActvOnline__ActvOnline.tsv'
L=io.open(p,encoding='utf-8',newline='').read().split('\n')
n=0
for i,l in enumerate(L):
    if not l: continue
    c=cells(l)
    if c[0] in ('103792','103794','103795'):
        assert c[44]==B[c[0]][44], (c[0],'df col44 drifted')
        c[44]=H[c[0]][44]; L[i]='\t'.join(c)+('\r' if l.endswith('\r') else ''); n+=1
assert n==3
io.open(p,'w',encoding='utf-8',newline='').write('\n'.join(L)); print('set col44 on',n)
