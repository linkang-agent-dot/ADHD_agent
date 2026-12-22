import sys
sys.dont_write_bytecode=True
import pathlib,subprocess,json,hashlib,csv,datetime as dt
R=pathlib.Path(__file__).parent;S=R/'source';REF='4cdbb11f1114365b904bd557a05d15209e4e597b'
paths={
'EventContainer.cs':'client/Assets/TFWCore/Script/Common/Event/EventContainer.cs',
'GuildRegattaUtils.cs':'client/Assets/Scripts/CSSharedHotfix/Common/Utils/GuildRegattaUtils.cs',
'CommonTaskUpdater.cs':'client/Assets/Scripts/CSShared/Game/Task/CommonTaskUpdater.cs',
'ITaskUpdater.cs':'client/Assets/Scripts/CSShared/Game/Task/ITaskUpdater.cs',
'IEventTriggerDataProvider.cs':'client/Assets/Scripts/CSShared/Game/Task/IEventTriggerDataProvider.cs',
'TaskDataHandler.cs':'client/Assets/Scripts/CSShared/Game/Task/TaskDataHandler.cs',
'SysOpReason.cs':'client/Assets/Scripts/CSShared/Common/SysOpReason.cs',
'TaskType__TaskType.tsv':'gdconfig/tsv/TaskType__TaskType.tsv'}
manifest=json.loads((R/'source_manifest.json').read_text(encoding='utf-8'))
for name,p in paths.items():
 b=subprocess.run(['git','show',REF+':'+p],cwd=r'C:\x3-project',capture_output=True,check=True).stdout;(S/name).write_bytes(b)
 manifest.append({'ref':REF,'path':p,'snapshot':'source/'+name,'sha256':hashlib.sha256(b).hexdigest()})
(R/'source_manifest_probe.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
old=(R.parent/'repro'/'fixture.cs.txt').read_text(encoding='utf-8')
fixture=old.split('public class Vector2')[0]
fixture=fixture.replace('using GameCommon.Activity;','using GameCommon.Activity;\nusing GameCommon.Task;\nusing GameCommon.Const;\nusing GameCommon.Cfg;\nusing System.Globalization;')
fixture=fixture.replace('public static class SysOpReason{public const string ITEM_OP_ACTIVITY_GUILD_REGATTA="guild_regatta";}','public static class SysOpReason{public const string ITEM_OP_ACTIVITY_GUILD_REGATTA="guild_regatta",ItemOPGMAddItem="gm_add_item",ItemOPGMReduceItem="gm_reduce_item",HERO_HURT_BY_GM="hero_hurt_by_gm"; __GM_REASON__ }')
fixture=fixture.replace('public int ID,Count,Score=60,ContentClass=1,Pool=9315,Quality=1,FullLvlIgnore;','public int ID {get;set;} public int Count {get;set;} public int TaskType {get;set;} public int Parameter1 {get;set;} public int Parameter2 {get;set;} public int PreTrace {get;set;}=1; public bool NoProgressCap=>false; public int Score=60,ContentClass=1,Pool=9315,Quality=1,FullLvlIgnore;')
fixture=fixture.replace('class CActvGuildRegattaTaskCfg{','class CActvGuildRegattaTaskCfg:ITaskCfg{')
fixture=fixture.replace('[9315001]=new(){ID=9315001,Count=250}','[9315001]=new(){ID=9315001,Count=250,TaskType=441}')
fixture=fixture.replace('public class StorageMeta{public long Gems=1000;public List<int> Costs=new();public int ReduceItem(int id,int amount,string reason){if(Gems<amount)return 100;Gems-=amount;Costs.Add(amount);return 0;}}','__STORAGE_CLASS__')
fixture=fixture.replace('public class EventBus{public void FireEvent(params object[] args){}}','public class EventBus{public ActivityGuildRegattaCondition Condition;public void FireEvent(int ev,long id,List<int> tasks)=>Condition?.Refresh(id,tasks);}')
fixture=fixture.replace('public readonly StorageMeta Store=new();','public readonly StorageMeta Store=new(); public readonly ResMeta Resources=new(); public readonly TriggerMeta Triggers=new();')
fixture=fixture.replace('public ServerProbe(GuildRegattaPlayerData d){Value=d;}','public ServerProbe(GuildRegattaPlayerData d){Value=d; Store.Server=this;Resources.Server=this; Event.Condition=new(this,Triggers);}')
fixture=fixture.replace('typeof(T)==typeof(StorageMeta)?Store:', 'typeof(T)==typeof(StorageMeta)?Store:typeof(T)==typeof(ResMeta)?Resources:typeof(T)==typeof(TriggerMeta)?Triggers:typeof(T)==typeof(ActivityMeta)?new ActivityMeta():')
fixture=fixture.replace('private ActivityItem GetActivityData','public ActivityItem GetActivityData')
fixture=fixture.replace('private int CheckGuildRegattaOp','public int CheckActivityIsValid(long id,int kind)=>0; private int CheckGuildRegattaOp')
(R/'fixture.cs.txt').write_text(fixture,encoding='utf-8')
(R/'ActualMethodCounter.csproj').write_text((R.parent/'repro'/'ActualMethodProbe.csproj').read_text(encoding='utf-8'),encoding='utf-8')
print('prepared',len(manifest),'snapshots')
