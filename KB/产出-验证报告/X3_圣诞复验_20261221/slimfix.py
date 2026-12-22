from resources import *
import csv
root=ab.rsplit('/',1)[0]+'/'
layout=root+'PackageSlimOnDemand.txt'
ui=root+'NativeUiOnDemand.txt'
rows=list(csv.reader(open('pack-dev.tsv',encoding='utf-8-sig'),delimiter='\t'))[1:]
fx=[p for m,n,p,x in rows if p.endswith('.prefab') and ('HolyNight' in p or 'Fx_UI_PayGachaRerun_' in p)]
masks=[p for m,n,p,x in rows if p.endswith('_mask.png') and '/Club/' in p]
assert len(fx)==5 and len(masks)==2
heads=['90f6a885575','313b305589d']
if __name__=='__main__':
 for t,r in zip(targets,heads):
  w=wt(t)
  assert git('rev-parse',r)==s.check_output(['git','-C',w,'rev-parse','HEAD'])
  assert not s.check_output(['git','-C',w,'status','--porcelain'])
  run(w,'sparse-checkout','add','/'+layout)
  tab=blobs(r,[layout,ui]+[root+p+'.txt' for p in ['NativeUiMixedOnDemand','HeroClubSkinOnDemand','DateTravelOnDemand','SirenDialogueOnDemand']])
  for k,new in [(layout,fx),(ui,masks)]:
   old=tab[k].decode()
   lines=old.splitlines(keepends=True)
   for p in sorted(new):
    assert (w/('client/'+p)).is_file() and (w/('client/'+p+'.meta')).is_file()
    assert not any(line==p or (line.endswith('/') and p.startswith(line)) for d in tab.values() for line in d.decode().splitlines())
    j=next((i for i,x in enumerate(lines) if x.strip()>p),len(lines))
    if j==len(lines) and not lines[-1].endswith('\n'):lines[-1]+='\n'
    lines.insert(j,p+'\n')
   (w/k).write_bytes(''.join(lines).encode())
  run(w,'diff','--check')
  run(w,'diff','--shortstat')
  print(t,'checked',flush=True)
