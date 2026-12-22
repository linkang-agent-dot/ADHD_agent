from rigtest import *
q=(v-rest[15,:3,3])*1000
sel=(j[:,0]==15)
q=q[sel]
u,s,r=np.linalg.svd(q-q.mean(0),full_matrices=False)
print(r,q.min(0),q.max(0))
if r[0,0]>0:r[0]*=-1
m=q@r.T
for y in range(0,180,15):
 b=m[(m[:,0]>y)&(m[:,0]<y+15)]
 if len(b):print(y,b.min(0).round(),b.max(0).round())
