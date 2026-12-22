import pathlib,subprocess,json,hashlib
R=pathlib.Path(__file__).resolve().parent
S=R/'source';S.mkdir(exist_ok=True)
ref='b5630381ff322b0de5f61095bae9b30e3ef39206'
paths=['client/Assets/Scripts/CSShared/Common/Const/EventConst.cs','client/Assets/Scripts/CSShared/Game/Const/TaskConst.cs','client/Assets/Scripts/CSShared/Game/Task/CommonTaskUpdater.cs','client/Assets/Scripts/CSShared/Game/Task/TaskManager.cs','client/Assets/Scripts/CSShared/Game/Task/TaskDataHandler.cs','client/Assets/Scripts/CSShared/Game/Task/ITaskUpdater.cs','client/Assets/Scripts/CSShared/Game/Task/IEventTriggerDataProvider.cs','client/Assets/Scripts/CSShared/Common/Task/CommonTaskType.Ex.cs','client/Assets/Scripts/CSSharedHotfix/Game/Activity/ActivityTriggerConditions/ActivityGuildRegattaCondition.cs','server/GameServer.Hotfix/PlayerMeta/Activity/ActivityMeta.GuildRegatta.cs','server/GameServer.Hotfix/PlayerMeta/DateMemoryMeta.cs','server/GameServer.Hotfix/PlayerMeta/TriggerMeta.cs','client/Assets/Scripts/UI/ActvGuildRegatta/UIActvGuildRegattaBoard.cs','gdconfig/tsv/ActvGuildRegatta__ActvGuildRegattaTask.tsv','gdconfig/tsv/TaskType__TaskType.tsv']
manifest=[]
paths.extend(['client/Assets/Scripts/CSShared/Game/Const/DateMemoryConst.cs','client/Assets/Scripts/CSSharedHotfix/Common/Task/TaskType.cs','gdconfig/Tools/table_exporter/def/tasktype_def.py'])
for p in paths:
 b=subprocess.check_output(['git','-C',r'C:\x3-project','show',ref+':'+p]);dest=S/pathlib.Path(p).name;dest.write_bytes(b)
 manifest.append({'ref':ref,'path':p,'snapshot':dest.name,'sha256':hashlib.sha256(b).hexdigest()})
(R/'source_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
print('snapshotted',len(manifest),'files',ref)
