from api import *
def read(k):
 a=q(k,'');return {(r['tier'],r['freq']):r for r in a}
def stats(b,weight=None):
 n=sum(x['n'] for x in b.values())
 vals=[sum(r[k]*(weight[g]['n']/r['n'] if weight else 1) for g,r in b.items()) for k in ['n','rev','buyers','repeaters','players','days','gross']]
 N,R,B,C,T,L,G=vals
 return [round(x,3) for x in [N,R,R/N/7,B/N,R/B if B else 0,C/B if B else 0,T/N,L/T if T else 0,R/G,G/N]]
X=read('X3full')
for k in ['X3full','P203','P208','P211']:
 b=read(k);print(k,stats(b),set(X)-set(b))
 print('std',stats(b,X))
 for t in range(6):print(t,stats({g:r for g,r in b.items() if g[0]==t})[:6])

