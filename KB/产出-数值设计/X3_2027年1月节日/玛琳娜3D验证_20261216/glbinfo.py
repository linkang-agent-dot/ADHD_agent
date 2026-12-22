import json,struct,pathlib
for p in pathlib.Path('C_Meshy').rglob('*.glb'):
 with open(p,'rb') as f:f.seek(12);n=struct.unpack('<I',f.read(4))[0];f.seek(20);d=json.loads(f.read(n))
 print(p.name,[(x.get('name'),len(x['channels']),d['accessors'][x['samplers'][0]['input']].get('max')) for x in d.get('animations',[])])
 print(' '.join(n.get('name','') for n in d['nodes'])[:1000])
