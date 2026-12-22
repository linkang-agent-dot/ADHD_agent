import io
p='gdconfig/tsv/ActvOnline__ActvOnline.tsv'
L=io.open(p,encoding='utf-8',newline='').read().split('\n')
for l in L[:300]:
    c=l.rstrip('\r').split('\t')
    if c[0]=='ID' and 'ChainPackID' in c:
        h={k:j for j,k in enumerate(c) if k}; break
col=h['RechargePointPackWhitelist']; assert col==49, col
NEW=['3791111','3791121','3791122','3791123','3791124','3791125']
n=0
for i,l in enumerate(L):
    cr=l.endswith('\r'); c=l.rstrip('\r').split('\t')
    if len(c)>col and '3791101' in c[col].split('|'):
        ids=c[col].split('|'); assert not set(NEW)&set(ids), c[0]
        k=ids.index('3791106')+1; ids[k:k]=NEW; c[col]='|'.join(ids)
        L[i]='\t'.join(c)+('\r' if cr else ''); n+=1; print('updated',c[0])
assert n==9, n
io.open(p,'w',encoding='utf-8',newline='').write('\n'.join(L))
