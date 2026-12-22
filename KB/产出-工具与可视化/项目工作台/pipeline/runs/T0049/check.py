import winreg,requests,subprocess as sp, os
def git(*args):return sp.check_output(['git','-C','C:/x3-project',*args]).decode('utf8','replace').strip()
p='client/Assets/Editor/Config/tableResInfo.txt'
t='Fx_XmasHolyNight_Ship_Trail.prefab'
def api(path):
 token=os.getenv('GITLAB_TAP4FUN_TOKEN') or winreg.QueryValueEx(winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Environment'),'GITLAB_TAP4FUN_TOKEN')[0]
 a=requests.get('https://git.tap4fun.com/api/v4/projects/2859/'+path,headers={'PRIVATE-TOKEN':token},timeout=12)
 a.raise_for_status()
 return a.json()
import base64,urllib.parse as u
mr=api('merge_requests/7942')
sha=api('repository/branches/dev')['commit']['id']
print(mr['state'],mr['merged_at'],mr['merge_commit_sha'],sha)
print(git('show','-s','--format=%h %an %p','7f0c3957d86','f3583663'))
def lines(x):return set(git('show',x+':'+p).splitlines())
lost=lines('f3583663^')-lines('f3583663')
dk='DK_Fx_XmasHolyNight_Ship_Trail'
print(len(lost),dk in lost,len(lost & lines('origin/master')),len(lost & lines('7f0c3957d86')),lost==lines('0cb6fc64')-lines('0cb6fc64^'))
def remote(x):return base64.b64decode(api('repository/files/'+u.quote(p,safe='')+'?ref='+x)['content']).decode().splitlines()
now=remote(sha)
print('latest',len(lost & set(now)),now.index(dk)+1,'first parent',git('show','f3583663^:'+p).splitlines().index(dk)+1)
print('MR files',[(f['new_path'],sum(l.startswith('+') for l in f['diff'].splitlines())) for f in api('merge_requests/7942/diffs')])
for a in api('jobs?per_page=100'):
 if a['ref']=='dev' and a['name']=='publish_android_dlc_m4':print(a['id'],a['status'],a['commit']['short_id'],a['pipeline']['web_url'])
assert len(lost)==23 and lost<=set(now) and dk in lost
