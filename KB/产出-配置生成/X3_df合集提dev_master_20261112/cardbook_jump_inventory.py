import json,subprocess,urllib.request,winreg
from pathlib import Path
HERE=Path(__file__).resolve().parent/'CardBookJump_CertPreview_重做5416';HERE.mkdir(exist_ok=True)
with winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Environment') as k:token=winreg.QueryValueEx(k,'GITLAB_TAP4FUN_TOKEN')[0]
req=urllib.request.Request('https://git.tap4fun.com/api/v4/projects/2859/merge_requests/5416',headers={'PRIVATE-TOKEN':token})
with urllib.request.urlopen(req,timeout=60) as r:m=json.load(r)
(HERE/'MR5416_original.json').write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8');print('MR5416',m['state'],m['source_branch'],m['sha']);print(m['description'])
def git(*args):return subprocess.check_output(['git','-C',r'C:\x3-project',*args])
base=git('rev-parse','origin/dev_festival').decode().strip()
files=['client/Assets/Scripts/UI/Actv/UIActvMainPanel.cs','client/Assets/Scripts/UI/CardBook/UICardBookHandbook.cs']
report={'base':base,'old_mr_head':m['sha'],'old_mr_diff_base':m['diff_refs']['base_sha'],'files':files,'old_mr_state':m['state']}
for f in files:
    raw=git('show',base+':'+f);(HERE/('df_'+Path(f).name)).write_bytes(raw)
    old=git('show',m['sha']+':'+f);(HERE/('MR5416_'+Path(f).name)).write_bytes(old)
    diff=git('diff',m['diff_refs']['base_sha'],m['sha'],'--',f);(HERE/(Path(f).name+'.old_mr.diff')).write_bytes(diff)
(HERE/'inventory.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print('base',base)
