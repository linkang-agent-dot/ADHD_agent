from ml import *
files={p:h for p,h in t.items() if (p.startswith("client/Assets/") and p.lower().endswith(('.prefab','.asset','.controller','.anim','.mat','.unity','.spriteatlas','.overridecontroller','.playable','.json','.txt','.cs','.spriteatlasv2','.mask','.rendertexture','.shader','.meta')) or p.startswith("gdconfig/tsv/") or p.startswith(('server/','qa/')) and p.endswith('.cs')) and not p.startswith('client/'+root+'/Role_MonsterMonopoly')}
metas=list((repo/'client'/root).glob('Role_MonsterMonopoly*/*.meta'))+list((repo/'client'/root).glob('Role_MonsterMonopoly*.meta'))
ids={re.search(rb'^guid: (\w+)',p.read_bytes(),re.M)[1]:p.name for p in metas}
print('guids',len(ids),'files',len(files),flush=True)
assert len(ids)==33
guid=re.compile(rb'[0-9a-f]{32}')
terms=re.compile(rb'MonsterMonopoly(?:Yeti|Nutcracker|Krampus)|Role/MonsterMonopoly/Role_MonsterMonopoly|MonsterMonopolyModelImporter|ActvMonsterMonopolyMonster[^\n]{0,80}\.DK\b',re.I)
results=json.load(open('references.json'))
a=available()
for idx,fs in enumerate([{p:h for p,h in files.items() if h in a},{p:h for p,h in files.items() if h not in a and not p.endswith(('.meta','.cs'))},{p:h for p,h in files.items() if h not in a and p.endswith('.cs')},{p:h for p,h in files.items() if h not in a and p.endswith('.meta')}]):
 if idx<2:continue
 print('batch',idx,len(fs),flush=True)
 for retry in range(5):
  try:get(fs.values());break
  except Exception as e:
   isogit.G=repo/'.git';print('retry',retry,str(e)[:35],flush=True)
 else:raise RuntimeError('incomplete scan')
 for p,b in blobs(fs):
  g=set(guid.findall(b)).intersection(ids) if b'guid' in b else set()
  v=terms.search(b) if b'Monopoly' in b else None
  if g or v:
   results[p]=[sorted(ids[x] for x in g),v[0].decode(errors='replace') if v else '']
   print(p,results[p][1][:60],flush=True)
 Path('references.json').write_text(json.dumps(results,indent=1))
print('done',len(files))
