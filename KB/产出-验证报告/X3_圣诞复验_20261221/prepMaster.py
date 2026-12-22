from cl import *
import re
paths=Path('scope.txt').read_text().splitlines()
def blob(r,p):return git('show',r+':'+p)
def prep(t):
 w=Path('C:/x3p-wt-xmas-safe-'+t+'-1221')
 def g(*a):return s.check_output(['git','-C',str(w),*a])
 assert g('rev-parse','HEAD').decode().startswith(targets[t])
 for p in paths:
  f=w/p
  f.parent.mkdir(parents=True,exist_ok=True)
  if p.endswith(('Activity.asset','tableResInfo.txt','DisplayKeyConfig.cs')):
   old=blob(targets[t],p)
   adds=[l[1:] for l in git('diff','b2b0adf8697^','b2b0adf8697','--',p).splitlines(True) if l.startswith(b'+') and not l.startswith(b'+++')]
   assert b'xmas_special' not in old
   if p.endswith('Path_Activity.asset'):
    assert len(adds)==24
    data=old.replace(b'    values:\n',b''.join(adds[:8])+b'    values:\n')+b''.join(adds[8:])
   elif p.endswith('.cs'):
    anchor=b'        public const string DK_img_Activity_bg ='
    assert old.count(anchor)==1
    data=old.replace(anchor,b''.join(adds)+anchor)
   elif p.endswith('.txt'):
    assert len(adds)==6
    data=old.rstrip(b'\n')+b'\n'+b''.join(adds)
   else:
    assert len(adds)==40
    data=old+b''.join(adds).replace(b'desc: \n',b'desc:\n')
  elif p.endswith('ShopScene.cs'):
   data=blob('b2b0adf8697',p)
   assert data.count(b'GiftConst.CHAIN_PACK_STYLE_XMAS_SHOP')==2
   data=data.replace(b'GiftConst.CHAIN_PACK_STYLE_XMAS_SHOP',b'XmasShopStyle').replace(b'        private Image mShopBg;',b'        private const int XmasShopStyle = 2; // ChainPack.CustomParameters[7]\n        private Image mShopBg;')
   assert b'const int XmasShopStyle' in data
  elif 'xmas_special' in p or p.endswith('.mp4'):data=blob(df,p)
  else:data=blob('15d51f293b2^',p)
  if '/Path_' in p:
   assert re.findall(rb'^    - (DK_[^\n]+)',data,re.M)==re.findall(rb'^    - key: (DK_[^\n]+)',data,re.M)
  f.write_bytes(data)
 g('add','--',*paths)
 staged=set(g('diff','--cached','--name-only').decode().splitlines())
 assert staged==set(paths),staged^set(paths)
 print(t,len(staged),g('diff','--cached','--shortstat'))
import concurrent.futures as cf
with cf.ThreadPoolExecutor(2) as ex:list(ex.map(prep,['master']))

