from checkpath import *
assets=[p for p in assets if re.search('holynight|Skin11|101711|104011',p,re.I)]
atlas=next(p for p in a if p.endswith('AtlasItmeIcons_P11.spriteatlas'))
ab=next(p for p in a if p.endswith('/AssetBundleCollect.cs'))
gacha=next(p for p in a if p.endswith('/UIPayGachaRerun.cs'))
club=next(p for p in a if p.endswith('/HeroClubInteractFrameInset.cs'))
def wt(t):return Path('C:/x3p-wt-xmas-safe-'+t+'-1221')
def run(w,*args,**kw):return s.run(['git','-C',w,*args],check=True,**kw)
if __name__=='__main__':
 paths=assets+mono+[atlas,ab]
 for t in targets:
  w=wt(t)
  run(w,'sparse-checkout','add','--stdin',input=''.join('/'+p+'\n' for p in paths).encode())
  run(w,'restore','--source='+df,'--staged','--worktree','--',*assets,*mono,atlas)
  print(t,'ready',flush=True)
 vids=[p for p in assets if p.endswith('.mp4')]
 os.environ['GIT_LFS_SKIP_SMUDGE']='0'
 run(w,'lfs','fetch','--include='+','.join(vids),'origin',df)
 for t in targets:run(wt(t),'lfs','checkout',*vids)
