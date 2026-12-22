import json,re
r=[x for x in json.load(open('scan_fh.json',encoding='utf-8')) if 'err' not in x]
for x in r: x['file']=x['file'].replace('\\','/')
pv=open('pv.asset',encoding='utf-8').read()
k2p={m.group(1):m.group(2).split('/')[-1] for m in re.finditer(r'key: (\S+)\s+objPath: (\S+)',pv)}
rows=[l.rstrip('\n').split('\t') for l in open('hs.tsv',encoding='utf-8')][8:]
f2skin={}
for row in rows:
    if len(row)>20 and row[20]:
        f2skin.setdefault(k2p.get(row[20],''),[]).append(row[0])
ent=[x for x in r if x['file'].startswith('VideoRes')]; club=[x for x in r if x['file'].startswith('HeroClub')]
L=[]; used=0
for x in ent:
    fn=x['file'].split('/')[-1]; sk=f2skin.get(fn)
    if not sk: continue
    used+=1; p=[]
    if x['fh_med']<0.75: p.append('人物偏小（身体约 %.0f%%，标准约 88%%）'%(x['fh_med']*100))
    if x['bot']>0.99: p.append('脚贴底/出画')
    if x['top']<0.003: p.append('顶部出画')
    if x['left']<0.003 or x['right']>0.997: p.append('左右贴边/出画')
    if x['bot']<0.86: p.append('人物偏上（底边 %.0f%%）'%(x['bot']*100))
    if p: L.append(dict(where='英雄信息（皮肤视频）',skin='/'.join(sk),file=fn,body=x['fh_med'],top=x['top'],bot=x['bot'],issue='；'.join(p)))
for x in club:
    fn=x['file'].split('/')[-1]; m=re.match(r'RoleF(\d+)_([0-9A-Za-z]+)_idle',fn)
    sk=m.group(2) if m.group(2)!='0' else m.group(1)+'(默认)'
    p=[]
    if x['bot']>0.98: p.append('偏下/脚贴底（底边 %.1f%%，标准约 93%%）'%(x['bot']*100))
    if x['bot']<0.88: p.append('偏上（底边 %.0f%%）'%(x['bot']*100))
    if x['fh_med']<0.75: p.append('偏小（身体约 %.0f%%）'%(x['fh_med']*100))
    if x['top']<0.003: p.append('顶部出画')
    if x['left']<0.003 or x['right']>0.997: p.append('左右贴边/出画')
    if p: L.append(dict(where='女仆俱乐部（idle）',skin=sk,file=fn,body=x['fh_med'],top=x['top'],bot=x['bot'],issue='；'.join(p)))
json.dump(L,open('issues.json','w',encoding='utf-8'),ensure_ascii=False,indent=0)
with open('issues.txt','w',encoding='utf-8') as f:
    f.write(f'entrance used {used}/{len(ent)}, club {len(club)}, issues {len(L)}\n')
    for o in L: f.write(f"{o['where']} | {o['skin']} | {o['file']} | 身体{o['body']:.2f} 顶{o['top']:.3f} 底{o['bot']:.3f} | {o['issue']}\n")
