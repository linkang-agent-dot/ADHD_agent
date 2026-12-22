import sys,pathlib,json,subprocess,importlib.util,datetime as dt
sys.dont_write_bytecode=True;sys.stdout.reconfigure(encoding='utf-8')
R=pathlib.Path(__file__).resolve().parent;BASE=R.parents[3];REF='4cdbb11f1114365b904bd557a05d15209e4e597b'
def save(n,v):(R/n).write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
args=['git','-C',r'C:\x3-project']
hook=subprocess.check_output(args+['show','53aa6f979187f82a72f62e3794ea8fb21322ddac','--','server/GameServer.Hotfix/PlayerMeta/DateMemoryMeta.cs','server/GameServer.Hotfix/PlayerMeta/TriggerMeta.cs'],text=True,encoding='utf-8')
(R/'hook_introduction_20240919.patch').write_text(hook,encoding='utf-8')
for name,path in [('hook_history','server/GameServer.Hotfix/PlayerMeta/DateMemoryMeta.cs'),('lifecycle_history','server/GameServer.Hotfix/PlayerMeta/Activity/ActivityMeta.cs')]:
 pattern='TriggerDateDrawTimes' if name=='hook_history' else 'InitTriggerConditions|OnPreReload|EnsureTriggerConditions'
 txt=subprocess.check_output(args+['log',REF,'--format=%H %ad %s','--date=iso','-G',pattern,'--',path],text=True,encoding='utf-8')
 (R/(name+'.txt')).write_text(txt,encoding='utf-8')
extra=['client/Assets/Scripts/CSSharedHotfix/Game/Activity/ActivityTriggerConditions/PlayerActivityTriggerConditionBase.cs','server/GameServer/Entity/Player/EventTaskMeta.cs','server/GameServer.Hotfix/UnionMeta/Activity/UnionActivityMeta.GuildRegatta.cs','client/Assets/Scripts/UI/Tools/UIHelper.Task.cs']
for p in extra:(R/'source'/'new_master'/pathlib.Path(p).name).write_bytes(subprocess.check_output(args+['show',REF+':'+p]))
s=importlib.util.spec_from_file_location('verify',BASE/'20261030_正式池故障排查'/'post_hotfix_verify.py');v=importlib.util.module_from_spec(s);s.loader.exec_module(v)
for n,b,e in [('prod_reload_nov1','2026-11-01T00:00:00+08:00','2026-11-02T00:00:00+08:00'),('prod_reload_precomplaint_nov2','2026-11-02T00:00:00+08:00','2026-11-02T02:55:00+08:00')]:
 q='{env="prod",type="app/v1",module="PlayService",serverid="2660"} |~ "[*][*] Reload (Start:|Finished)|Reload rejected|Reload error|reload canceled"'
 rows=v.logs(q,dt.datetime.fromisoformat(b),dt.datetime.fromisoformat(e),R/(n+'.json'));print(n,len(rows),json.dumps([{'at':x['timestamp'],'line':x['line']} for x in rows],ensure_ascii=False),flush=True)
