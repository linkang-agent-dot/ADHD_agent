from fbase import *
isogit.G=old/'.git'
for rev in ['5e01ec9baed7','ab4a692a38f9']:
 baseid=api('/repository/commits/'+rev)['id']
 git('fetch','--quiet','--no-tags','--depth=1','--filter=blob:none','--no-auto-maintenance','origin',baseid)
 paths='server/GameServer server/MapServer server/CenterServer server/ServerCommon server/Libs client/Assets/Scripts/CSShared client/Assets/Scripts/Protos client/Assets/TFWCore/Script/Common client/Assets/TFWConfig/FrameworkProtos client/Packages/com.tfw.protobuf@1.0.1'.split()
 diff=local('diff','--name-only',baseid,tip,'--',*paths)
 Path(rev+'main.txt').write_text(diff)
 print(rev,len(diff.splitlines()),diff[:550])
print('schemas')
for rev in ['2db61b105449','d0e005ae34b0']:
 names=[p for p in Path(rev+'.txt').read_text().splitlines() if p.endswith('.tsv') and 'i18n' not in p]
 for p in names:
  prev=git('show',rev+':'+p)
  assert prev.splitlines()[:3]==Path(p).read_bytes().splitlines()[:3],p
 print(rev,len(names))
