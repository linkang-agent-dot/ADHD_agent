from resources import *
for t,r,prev,new in zip(targets,refs,refs[2:],['e0fef9711fb','55a16f6f222']):
 ps=set(Path('preload-'+t+'.txt').read_text().splitlines())
 assert ps==diff(prev,new)
 print(t,'changes',len(ps),len(ps&set(Path('scope.txt').read_text().splitlines())))
 for pat in ['holynight','101711|17_Skin11|samira_skin11','104011|40_Skin11|elysia_skin11']:
  sub=[p for p in assets if re.search(pat,p,re.I)]
  print(pat,len(sub),len(blobs(r,sub)))
 print('same',ps-diff(r,new))
 for key in [gacha,mono[3],ab,club]:
  v=git('show',r+':'+key)
  print(Path(key).name,[k for k in ['SnapshotOwnPopupItems','ExcludeOwnPopupItems','mPendingEndowItems','101711','"Assets/Res/Video/MonsterMonopoly"','ClipNames','pending.Forget','VideoClip[]','PrepareBundlePlaybackUrlAsync'] if k.encode() in v])
 print('history',git('log','--since=2026-09-01','--format=%h',r,'--',*assets).decode()[:120])
 print('first',len(set(Path('scope.txt').read_text().splitlines())-diff(r,prev)))
 print('new nonassets', [Path(p).name for p in ps-set(assets) if not p.endswith('.asset')])
