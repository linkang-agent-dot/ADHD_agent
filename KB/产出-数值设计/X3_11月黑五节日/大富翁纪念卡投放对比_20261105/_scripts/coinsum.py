import json,collections,sys
sys.stdout.reconfigure(encoding='utf-8')
C=json.load(open('coin2.json',encoding='utf-8'))
SK={}
for l in open('skus.tsv',encoding='utf-8'):
    f=l.rstrip('\n').split('\t')
    if len(f)>=8: SK[f[0]]={'ao':f[1],'item':f[2],'name':f[3],'num':f[4],'price':int(f[6] or 0),'limit':int(f[7] or 0)}
def cat(pos):
    s=SK.get(pos)
    if not s: return '已下架/未知'
    n=s['name']; it=s['item']
    if it.startswith('1800'): return '纪念卡·尾档' if ('尾档' in n or pos.endswith('11') or pos.endswith('12')) and s['price']==1000 else '纪念卡·主档'
    if any(k in n for k in ['皮肤','主城','行军','头像','航迹','船只']) or it.startswith('81') or it.startswith('15') or it.startswith('53'): return '外显'
    if any(k in n for k in ['信物','碎片','龙骸','宝箱','技能书','金属','阅历']): return '养成'
    if any(k in n for k in ['钥匙','弹珠','罗盘','券','铲']): return '玩法道具'
    return '资源/加速'
AON={'101348':'周年W1','101349':'周年W2','101350':'周年W3','101351':'周年W4','101353':'万圣P1','101354':'万圣P2','101355':'万圣P3','101356':'万圣P4'}
res={}
for ao,rows in C.items():
    bycat=collections.Counter(); byR=collections.defaultdict(collections.Counter); sku=collections.defaultdict(lambda:{'amt':0,'u':0})
    for r in rows:
        k=cat(r['pos']); a=int(r['amt']); bycat[k]+=a; byR[r['rl']][k]+=a
        sku[r['pos']]['amt']+=a; sku[r['pos']]['u']+=int(r['u'])
    tot=sum(bycat.values())
    top=[]
    for pos,v in sorted(sku.items(),key=lambda x:-x[1]['amt'])[:12]:
        s=SK.get(pos,{}); pr=s.get('price') or 0; lim=s.get('limit') or 0
        units=v['amt']/pr if pr else 0
        top.append({'pos':pos,'name':s.get('name','?'),'cat':cat(pos),'amt':v['amt'],'share':round(v['amt']/tot*100,1),'buyers':v['u'],'price':pr,'limit':lim,
                    'avg_units':round(units/v['u'],2) if v['u'] else 0,'fill':round(units/v['u']/lim*100,1) if (v['u'] and lim and lim<9999) else None})
    res[ao]={'name':AON[ao],'total':tot,'bycat':{k:[v,round(v/tot*100,1)] for k,v in bycat.most_common()},
             'byR':{R:{k:round(v/sum(c.values())*100,1) for k,v in c.most_common()} for R,c in byR.items()},'top':top}
json.dump(res,open('coinsum.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
for ao,v in res.items():
    print(ao,v['name'],v['total'],v['bycat'])
    for t in v['top'][:10]: print('   ',t)
