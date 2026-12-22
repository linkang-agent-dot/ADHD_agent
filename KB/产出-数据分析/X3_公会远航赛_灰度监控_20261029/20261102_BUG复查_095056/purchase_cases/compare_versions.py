import sys
sys.dont_write_bytecode=True
import os,pathlib,json,urllib.request,urllib.parse,hashlib
root=pathlib.Path(r'D:\CodexEvidence\X3_Regatta\20261102_BUG复查_095056\purchase_cases')
path='server/GameServer.Hotfix/PlayerMeta/Activity/ActivityMeta.GuildRegatta.cs';old='8fdb7e6b6b3ed6065afb288acf86308e2379e3d3'
req=urllib.request.Request('https://git.tap4fun.com/api/v4/projects/x3%2Fx3-project/repository/files/'+urllib.parse.quote(path,safe='')+'/raw?ref='+old,headers={'PRIVATE-TOKEN':os.environ['GITLAB_TAP4FUN_TOKEN']})
content=urllib.request.urlopen(req,timeout=90).read();(root/'prelaunch_8fdb7e6_ActivityMeta.GuildRegatta.cs').write_bytes(content)
def method(s):
 start=s.index('private void OnGuildRegattaBuyChanceReq(');opening=s.index('{',start);depth=0
 for i in range(opening,len(s)):
  depth += int(s[i]=='{')-int(s[i]=='}')
  if depth==0:return s[start:i+1].replace('\r\n','\n')
latest=(root/'source'/path).read_text(encoding='utf8');same=method(latest)==method(content.decode('utf8'))
(root/'purchase_method_comparison.json').write_text(json.dumps({'old_ref':old,'new_ref':json.loads((root/'master.json').read_text(encoding='utf8'))['sha'],'path':path,'method':'OnGuildRegattaBuyChanceReq','identical':same,'deployed_sha':'未核；历史ref仅作比较，不等于生产部署版本'},ensure_ascii=False,indent=2),encoding='utf8')
print('purchase method identical since prelaunch',same)
