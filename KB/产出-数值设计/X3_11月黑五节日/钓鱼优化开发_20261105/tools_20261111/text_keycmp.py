import subprocess,csv,io,sys
csv.field_size_limit(10**9)
P='gdconfig/tsv/i18n/Text__Text.tsv'
def load(rev):
    raw=subprocess.run(['git','show',rev+':'+P],capture_output=True).stdout.decode('utf-8')
    d={}; over=0; n=0
    rows=list(csv.reader(io.StringIO(raw,newline=''),delimiter='\t'))
    hdr=max(len(r) for r in rows[:5])
    for r in rows:
        if not r or not r[0].startswith('TXT'): continue
        n+=1
        if len(r)>hdr: over+=1
        for k in r[0].split('|'):
            d[k]=tuple(x for x in r[1:])
    return d,n,over,hdr
a,b,m=sys.argv[1:4]
A,B,M=load(a),load(b),load(m)
for nm,x in (('ours',A),('theirs',B),('merged',M)): print(nm,'keys',len(x[0]),'rows',x[1],'rows>hdr',x[2],'hdr',x[3])
def strip(t): 
    t=list(t)
    while t and t[-1]=='': t.pop()
    return tuple(t)
for nm,X in (('theirs',B[0]),('ours',A[0])):
    miss=[k for k in X if k not in M[0]]
    diff=[k for k in X if k in M[0] and strip(X[k])!=strip(M[0][k])]
    # value diffs acceptable only if other side changed it relative to base
    print(nm,'keys missing in merged',len(miss),miss[:5],'value-diff',len(diff),diff[:8])
new=[k for k in M[0] if k not in B[0]]
print('merged keys not in theirs',len(new),new[:40])
