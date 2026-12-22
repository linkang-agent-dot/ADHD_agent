from cl import *
a,b=[set(Path(t+'.txt').read_text().splitlines()) for t in ['787c4e6510e','79c705479b8']]
print('master-only server', [p.split('/')[-1] for p in sorted(b-a) if p.startswith('server/')])
for t in ['787c4e6510e','79c705479b8','f8c7e15eca8']:
 print(t)
 for p in sorted(a):
  if p.endswith(('UIActvMonsterMonopoly.prefab','MonsterMonopolyVideoStage.cs','AssetBundleCollect.cs','Hero__HeroSkin.tsv','Ship__ShipSkin.tsv','HeroClubInteract__HeroClubInteract.tsv')):
   data=git('show',t+':'+p)
   print(p.split('/')[-1],[(k,data.count(k.encode())) for k in ['101711','104011','Xmas26','MonsterMonopoly"','Clips:','VideoClip[]','PrepareBundlePlaybackUrlAsync','SeparateOnDemandVideoFolders'] if k.encode() in data])
print('master extras', [p.split('/')[-1] for p in sorted(b-a) if p.startswith('gdconfig/')])
