from rigtest import *
from scipy.spatial import cKDTree
q=v*1000
mask=(q[:,1]>1350)&(q[:,2]>74)
tree=cKDTree(q[mask,:2])
for y in [1550,1530,1520,1515,1510,1505,1480,1460]:
 print(y,[(int(x),round(float(max(q[mask][tree.query([x,y],4)[1],2])),1)) for x in [18,23,28,32,38,42,45,49,55,59,65,70]])
sel=(q[:,1]>1505)&(q[:,1]<1525)&(abs(q[:,0])<50)&(q[:,2]>105)
print(names, np.unique(j[sel,0],return_counts=True),w[sel,0].min())
print('uv',uv.shape)
