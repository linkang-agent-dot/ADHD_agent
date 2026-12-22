import io
p='gdconfig/tsv/ActvOnline__ActvOnline.tsv'
L=io.open(p,encoding='utf-8',newline='').read().split('\n')
col=49; n=0
for i,l in enumerate(L):
    cr=l.endswith('\r'); c=l.rstrip('\r').split('\t')
    if len(c)>col and '3791106' in c[col].split('|'):
        ids=[x for x in c[col].split('|') if x!='3791106']; c[col]='|'.join(ids)
        L[i]='\t'.join(c)+('\r' if cr else ''); n+=1; print('removed from',c[0])
assert n==9, n
io.open(p,'w',encoding='utf-8',newline='').write('\n'.join(L))
