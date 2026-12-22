import sys,pathlib,json,subprocess,hashlib,datetime as dt,importlib.util
sys.dont_write_bytecode=True;sys.stdout.reconfigure(encoding='utf-8');R=pathlib.Path(__file__).resolve().parent;B=R.parents[2];ref='b5630381ff322b0de5f61095bae9b30e3ef39206';S=R/'source';S.mkdir(exist_ok=True)
paths=['server/GameServer.Hotfix/PlayerMeta/Activity/ActivityMeta.GuildRegatta.cs','client/Assets/Scripts/UI/ActvGuildRegatta/UIActvGuildRegattaBoard.cs','gdconfig/tsv/ActvGuildRegatta__ActvGuildRegattaTask.tsv']
manifest=[]
for p in paths:
 b=subprocess.check_output(['git','-C',r'C:\x3-project','show',ref+':'+p]);dest=S/pathlib.Path(p).name;dest.write_bytes(b);manifest.append({'ref':ref,'path':p,'snapshot':str(dest),'sha256':hashlib.sha256(b).hexdigest()})
(R/'source_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf8')
s=importlib.util.spec_from_file_location('v',B/'20261030_正式池故障排查'/'post_hotfix_verify.py');v=importlib.util.module_from_spec(s);s.loader.exec_module(v)
q='{env="prod",type="app/v1",module="PlayService",serverid="2920"} |= "ServerPlayer[2863213]"';b=dt.datetime.fromisoformat('2026-10-31T17:31:30+08:00');e=dt.datetime.fromisoformat('2026-10-31T17:33:10+08:00');rows=v.logs(q,b,e,R/'release_then_reward_context.json');print('release_context',len(rows))
