from ml import *
assert local('branch','--show-current').strip()==branch and local('rev-parse','HEAD').strip()==ref
targets=['Role_MonsterMonopoly'+v for v in ('Krampus','Yeti','Nutcracker')]
prefix=['client/'+root+'/'+v for v in targets]
drop=sorted(p for p in t if any(p==x+'.meta' or p.startswith(x+'/') for x in prefix))
assert len(drop)==63 and all((repo/p).resolve().is_relative_to(repo/'client'/root) and (repo/p).is_file() and not (repo/p).is_symlink() for p in drop)
keys=['DK_'+v for v in targets]
pending={}
for p in json.load(open('references.json')):
 if p.endswith('MonsterMonopolyModelImporter.cs'):continue
 f=repo/p
 lines=f.read_bytes().decode('utf8').splitlines(True)
 out=[];skip=0
 for line in lines:
  if skip:skip-=1;continue
  if p.endswith('Display_Role.asset') and line.strip() in ['- key: '+v for v in targets]:skip=4;continue
  if p.endswith('Path_Role.asset'):
   if line.strip() in ['- '+k for k in keys]:continue
   if line.strip() in ['- key: '+k for k in keys]:skip=1;continue
  if p.endswith('tableResInfo.txt') and line.strip() in keys:continue
  if p.endswith('.tsv'):
   cols=line.split('\t')
   if cols[12] in keys:cols[12]='';line='\t'.join(cols)
  if p.endswith('Builder.cs'):
   if 'MonsterMonopolyModelImporter.ImportAll(' in line:continue
   line=line.replace('Imports both art packages','Imports board art').replace('The JSON contains the 3 absolute handoff input paths.', 'Only the board art path is required. Legacy model fields are ignored.')
   if 'if (input == null || !Directory.Exists(input.boardAssets)' in line:line=line.split(' || !Directory.Exists(input.modelDelivery)')[0].rstrip()+')'+line[len(line.rstrip()):];skip=1
  out.append(line)
 new=''.join(out)
 assert not any(x in new for x in targets),p
 if p.endswith('Builder.cs'):assert 'MonsterMonopolyModelImporter.ImportAll' not in new and 'if (input == null || !Directory.Exists(input.boardAssets))' in new
 if p.endswith('.tsv'):assert sum(x!=y for x,y in zip(lines,out))==20
 if p.endswith('.asset'):assert len(lines)-len(out)==(15 if p.endswith('Display_Role.asset') else 9)
 pending[p]=new.encode('utf8')
assert len(pending)==7
Path('scope.json').write_text(json.dumps(dict(delete=drop,modify=list(pending)),indent=2))
for p,data in pending.items():(repo/p).write_bytes(data)
print(local('rm','-q','--',*drop))
local('add','--',*pending)
print(local('diff','--cached','--shortstat'))

