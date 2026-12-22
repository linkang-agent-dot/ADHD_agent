from resources import *
import csv
rows=list(csv.reader(open('pack-dev.tsv',encoding='utf-8-sig'),delimiter='\t'))[1:]
ps=[p for m,n,p,x in rows if m.startswith('未') and '/Config/' not in p and not p.endswith('MonsterMonopoly.prefab')]
for t,r in zip(targets,['90f6a885575','313b305589d']):
 metas=blobs(r,['client/'+p+'.meta' for p in ps])
 gs={re.search(rb'^guid: (\w+)',v,re.M)[1].decode():p[7:-5] for p,v in metas.items()}
 pats='|'.join(gs)
 raw=git('grep','--threads=3','-o','-E','guid: ('+pats+')',r,'--',*['client/Assets/**/*.'+e for e in ['prefab','asset','mat','unity','controller','anim','spriteatlas','playable']]).decode().splitlines()
 links=set()
 for line in raw:
  path,k=line.split(':',1)[1].rsplit(':guid: ',1)
  if '/Editor/' not in path:links.add((path[7:],gs[k]))
 Path('slimrefs-'+t+'.tsv').write_text('\n'.join(a+'\t'+b for a,b in sorted(links)))
 print(t,len(links),[(Path(x).name,Path(y).name) for x,y in links if x not in ps][:12],flush=True)
 print('no incoming',[(Path(x).name) for x in ps if x not in [y for _,y in links]],flush=True)
