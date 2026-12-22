def w(x,N): return 1.0 if N==1 else 1+6.5*(x-1)/(N-1)
def score(pays,N,L,mode):
    # pays: list of (day 1..N, amount)
    pays=sorted(pays); s=0
    for k,(d,a) in enumerate(pays,1):
        s+= w(d if mode=='A' else k, N)*a
    tot=sum(a for _,a in pays)
    g=(L/N)**2
    return round(s*g,1), round(s/tot,2) if tot else 0, round(s*g/(tot*7.5),3) if tot else 0
cases={
 '周N=7 首日冲$200 登2天':([(1,200)],7,2),
 '周N=7 每天付共$200 登7天':([(d,200/7) for d in range(1,8)],7,7),
 '周N=7 末日付$100 登7天':([(7,100)],7,7),
 '周N=7 每天付共$100 登7天':([(d,100/7) for d in range(1,8)],7,7),
 '活动N=3 末日付$100 登3天':([(3,100)],3,3),
 '活动N=3 每天付共$100 登3天':([(d,100/3) for d in range(1,4)],3,3),
 '活动N=14 隔天付共$140 登14天':([(d,20) for d in range(1,15,2)],14,14),
}
for n,(p,N,L) in cases.items():
    print(n,'A',score(p,N,L,'A'),'B',score(p,N,L,'B'))
