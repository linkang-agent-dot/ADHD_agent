import io
# ItemObtain: 克隆 101030 (同类 type7 快捷购买礼包) → 101040 = 克利欧佩特拉获取礼包 19290
p='ItemObtain.tsv'; L=io.open(p,encoding='utf-8',newline='').read().split('\n')
assert not any(l.split('\t',1)[0]=='101040' for l in L)
i=[k for k,l in enumerate(L) if l.split('\t',1)[0]=='101030']; assert len(i)==1; i=i[0]
c=L[i].split('\t'); assert c[4]=='7' and c[10]=='1042', c[:12]
c[0]='101040'; c[1]='克利欧佩特拉获取礼包'; c[5]='19290'; c[7]='英雄-克利欧佩特拉'
L.insert(i+1,'\t'.join(c)); io.open(p,'w',encoding='utf-8',newline='').write('\n'.join(L))
# Item 50023: 获取途径列(col11) 空 → 101040|537
p='Item.tsv'; L=io.open(p,encoding='utf-8',newline='').read().split('\n')
i=[k for k,l in enumerate(L) if l.split('\t',1)[0]=='50023']; assert len(i)==1; i=i[0]
c=L[i].split('\t'); assert c[1]=='英雄-克利欧佩特拉' and c[7]=='3' and c[8]=='1023' and c[10]=='', c[:12]
c[10]='101040|537'; L[i]='\t'.join(c); io.open(p,'w',encoding='utf-8',newline='').write('\n'.join(L))
print('ok')
