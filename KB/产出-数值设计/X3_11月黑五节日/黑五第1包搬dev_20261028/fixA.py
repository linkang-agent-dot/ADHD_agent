import subprocess,sys,os,io
R='C:/x3-project'; S=sys.argv[1]; B=os.path.join(S,'bfport2')
def g(*a): return subprocess.run(['git','-C',R]+list(a),capture_output=True).stdout.decode('utf-8')
def P(f): return os.path.join(B,f.replace('/','__'))
def load(f): return io.open(P(f),encoding='utf-8',newline='').read().split('\n')
def save(f,ls): io.open(P(f),'w',encoding='utf-8',newline='').write('\n'.join(ls))
def setrow(f,key,line,after=None):
    ls=load(f); idx=[i for i,l in enumerate(ls) if l.split('\t')[0]==key]
    if idx: ls[idx[0]]=line; how='replace'
    else:
        pos=len(ls)-1 if ls and ls[-1]=='' else len(ls)
        if after:
            ai=[i for i,l in enumerate(ls) if l.split('\t')[0]==after]
            if ai: pos=ai[0]+1
        ls.insert(pos,line); how='insert'
    save(f,ls); print(f.split('/')[-1],key,how)
def tiprow(rev,f,key):
    for l in g('show',rev+':'+f).split('\n'):
        if l.split('\t')[0]==key: return l
    raise SystemExit('missing %s %s'%(f,key))
TIP='origin/dev_festival_11'; R2='da3550db4b3'
# 合并提交里改号的黑五行
sk=tiprow(TIP,'gdconfig/tsv/Skin__Skin.tsv','1025').split('\t')
hdr=[l for l in load('gdconfig/tsv/Skin__Skin.tsv') if l.split('\t')[0]=='ID'][0].split('\t'); ui=hdr.index('UnlockDate')
sk+=['']*(len(hdr)-len(sk)); assert sk[ui]=='',sk[ui]; sk[ui]='2026-11-06 00:00:00'
setrow('gdconfig/tsv/Skin__Skin.tsv','1025','\t'.join(sk))
setrow('gdconfig/tsv/Item__Item.tsv','82043',tiprow(TIP,'gdconfig/tsv/Item__Item.tsv','82043'),after='82042')
# !4572：ChainPack 907/908 + ActvOnline 引用
for k in ('907','908'): setrow('gdconfig/tsv/Pack__ChainPack.tsv',k,tiprow(R2,'gdconfig/tsv/Pack__ChainPack.tsv',k),after='876')
ao='gdconfig/tsv/ActvOnline__ActvOnline.tsv'; ls=load(ao)
for i,l in enumerate(ls):
    c=l.split('\t')
    if c[0] in ('106111','106112'):
        want={'106111':'907','106112':'908'}[c[0]]; old={'106111':'901','106112':'902'}[c[0]]
        assert c[31]==old,(c[0],c[31]); c[31]=want; ls[i]='\t'.join(c); print('AO',c[0],'col31',old,'->',want)
save(ao,ls)
