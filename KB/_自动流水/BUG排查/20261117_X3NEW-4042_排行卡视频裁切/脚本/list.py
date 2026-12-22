import subprocess,re,json,csv,io
R='C:/x3-project'
def show(ref,p): return subprocess.run(['git','-C',R,'show',f'{ref}:{p}'],capture_output=True).stdout.decode('utf-8','replace')
skins={}
for ref in ['origin/master','origin/dev_festival']:
    t=show(ref,'gdconfig/tsv/Hero__HeroSkin.tsv').splitlines()
    hdr=None
    for l in t:
        c=l.split('\t')
        if hdr is None:
            if c[0]=='ID' and 'DK_Video' in c: hdr=c
            continue
        if not c[0].isdigit(): continue
        d=dict(zip(hdr,c))
        if d.get('DK_Video'):
            s=skins.setdefault(c[0],{'id':c[0],'name':c[2],'note':c[1]})
            s.setdefault('dk',{})[ref]=d['DK_Video']; s['spine']=d.get('DK_Spine',''); s['fullbody']=d.get('DK_Fullbody','')
    pv=show(ref,'client/Assets/Res/Config/DisplayKey/Path_Video.asset')
    m=dict(re.findall(r'key: (\S+)\n\s+objPath: (\S+)',pv))
    for s in skins.values():
        if ref in s.get('dk',{}): s.setdefault('path',{})[ref]=m.get(s['dk'][ref])
json.dump(skins,open('skins.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
diff=[s for s in skins.values() if len(set(s['dk'].values()))>1 or len(s['dk'])==1]
print(len(skins),'skins; spine non-empty:',[s['id'] for s in skins.values() if s['spine']])
for s in diff: print('DIFF',s['id'],s['dk'],s.get('path'))
print('missing path',[s['id'] for s in skins.values() if not any(s.get('path',{}).values())])
