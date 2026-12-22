import os,sys,io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
root=r'C:\Users\linkang\AppData\Roaming\npm\node_modules\openclaw'
needle='requires target <chatId'
hits=[]
for dp,dn,fn in os.walk(root):
    if 'node_modules' in dp.replace('\\','/').split('/')[-1:]: continue
    for f in fn:
        if not f.endswith(('.js','.ts','.mjs','.cjs')): continue
        p=os.path.join(dp,f)
        try:
            if os.path.getsize(p)>8_000_000: continue
            t=open(p,'r',encoding='utf-8',errors='ignore').read()
        except: continue
        if needle in t:
            hits.append(p)
            i=t.find(needle)
            print('FILE:',p)
            print(t[max(0,i-900):i+300])
            print('='*60)
print('hits',len(hits))
