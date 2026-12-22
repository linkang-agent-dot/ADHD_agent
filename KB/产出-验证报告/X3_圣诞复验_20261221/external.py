exec(open('validate2.py',encoding='utf-8-sig').read().split(' videos=')[0])
ext=links-guids
Path('ship-guids.txt').write_bytes(b'\n'.join(ext)+b'\n')
files=git('grep','--threads=3','-l','-F','-f',str(Path('ship-guids.txt').resolve()),refs[0],'--','client/Assets/*.meta','client/Packages/*.meta').decode().splitlines()
paths=[p.split(':',1)[1] for p in files]
for r in refs[:2]:
 matched={re.search(rb'^guid: (\w+)',v,re.M)[1]:p for p,v in blobs(r,paths).items() if re.search(rb'^guid: (\w+)',v,re.M)}
 print(r,len(ext&set(matched)),ext-set(matched),[Path(p).name for k,p in matched.items() if k in ext])
