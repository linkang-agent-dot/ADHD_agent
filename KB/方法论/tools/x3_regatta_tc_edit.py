"""远航赛改双周周二 TimeCycle 自动开：在 <repo> 的两张 tsv 上做逐字节修改（断言旧值）。
用法: python regatta_tc_edit.py <repo根>"""
import sys
R=sys.argv[1]
TC=R+'/gdconfig/tsv/TimeCycle__TimeCycle.tsv'; AO=R+'/gdconfig/tsv/ActvOnline__ActvOnline.tsv'
NEWTC=['9301','公会远航赛（双周周二开赛·预告1h+比赛5天）','1','4','1','2026-12-14 23:00:00','1','5d00h59m59s','1','14d','','','','']
b=open(TC,'rb').read(); L=b.split(b'\n')
assert not any(l.split(b'\t')[0]==b'9301' for l in L), 'TC 9301 已存在'
idx=[i for i,l in enumerate(L) if l.split(b'\t')[0]==b'5301']; assert len(idx)==1
ref=L[idx[0]].split(b'\t'); row=NEWTC+['']*(len(ref)-len(NEWTC)); assert len(row)==len(ref),(len(row),len(ref))
L.insert(idx[0]+1,'\t'.join(row).encode('utf-8')); open(TC,'wb').write(b'\n'.join(L))
b=open(AO,'rb').read(); L=b.split(b'\n')
idx=[i for i,l in enumerate(L) if l.split(b'\t')[0]==b'109401']; assert len(idx)==1
f=L[idx[0]].split(b'\t'); assert f[5]==b'93' and f[7]==b'0' and f[48]==b'0', (f[5],f[7],f[48])
f[7]=b'9301'; f[48]=b'14d23h0m1s'; L[idx[0]]=b'\t'.join(f); open(AO,'wb').write(b'\n'.join(L))
print('ok', R)
