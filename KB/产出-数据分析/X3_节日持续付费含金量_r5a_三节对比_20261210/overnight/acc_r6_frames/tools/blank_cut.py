import numpy as np,sys
d=np.fromfile('raw_cut.gray',dtype=np.uint8); W,H=94,174; n=d.size//(W*H); f=d.reshape(n,H,W).astype(float)
# body region: banner+map y 20..150, x 5..89
body=f[:,20:150,5:89]
m=body.mean(axis=(1,2)); s=body.std(axis=(1,2))
# wood-only heuristic: low std and dark-ish
flag=(s<22)&(m<110)
runs=[];i=0
while i<n:
    if flag[i]:
        j=i
        while j+1<n and flag[j+1]: j+=1
        runs.append((i,j)); i=j+1
    else: i+=1
print('frames',n)
for a,b in runs: print(f'{a/30:.3f}-{(b+1)/30:.3f}s  {b-a+1} frames  mean={m[a:b+1].mean():.1f} std={s[a:b+1].mean():.1f}')
np.save('ms_cut.npy',np.stack([m,s]))
