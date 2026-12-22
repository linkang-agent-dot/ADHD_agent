from fbase import *
isogit.G=old/'.git'
for rev in ['d0e005ae34b0','5c570d24c40b','2db61b105449']:
 baseid=api('/repository/commits/'+rev)['id']
 git('fetch','--quiet','--no-tags','--depth=1','--filter=blob:none','--no-auto-maintenance','origin',baseid)
 diff=local('diff','--name-only',baseid,tip,'--','server/','gdconfig/tsv','client/Assets/Scripts/CSShared','client/Assets/Scripts/CSSharedHotfix','client/Assets/Res/Config/ProtoGen')
 print(rev,flush=True)
 Path(rev+'.txt').write_text(diff,encoding='utf8')
 print('\n'.join([p for p in diff.splitlines() if p.endswith(('.tsv','.cs'))])[:850],flush=True)
