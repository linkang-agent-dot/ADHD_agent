import csv, io, sys, subprocess
sys.stdout.reconfigure(encoding='utf-8')
WT='E:/X3Worktrees/monster-monopoly-config-m4/gdconfig/tsv/'
def load(name, ref=None):
    if ref:
        raw=subprocess.run(['git','-C','C:/x3-project','show',f'{ref}:gdconfig/tsv/{name}.tsv'],capture_output=True).stdout.decode('utf-8')
    else:
        raw=io.open(WT+name+'.tsv',encoding='utf-8',newline='').read()
    recs=list(csv.reader(io.StringIO(raw),delimiter='\t'))
    hi=max(i for i,r in enumerate(recs[:10]) if r and r[0] in('ID','Id','id'))
    return recs[hi], recs[hi+1:], raw, hi
def show(name, ids, col=0, ref=None, allf=False):
    H,rows,_,_=load(name,ref)
    for r in rows:
        if r and len(r)>col and r[col] in [str(i) for i in ids]:
            print('----',name,r[0],'ncol',len(r),'/',len(H))
            for k,v in zip(H,r):
                if v!='' or allf: print('  ',k,'=',v[:100].replace('\n','\n'))
if __name__=='__main__':
    name=sys.argv[1]; col=0; ref=None; ids=[]
    for a in sys.argv[2:]:
        if a.startswith('col='): col=int(a[4:])
        elif a.startswith('ref='): ref=a[4:]
        else: ids.append(a)
    show(name,ids,col,ref)
