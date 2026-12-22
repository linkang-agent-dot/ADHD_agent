import pathlib,json,subprocess,hashlib,sys,collections
sys.stdout.reconfigure(encoding='utf-8')
R=pathlib.Path(__file__).resolve().parent
S='ece52c462aeece9fca6828d80be7240aefd13fb7'; H='7ad04e38c8652677248a36da0ce211efde347990'
def git(*args):return subprocess.check_output(['git','-C',r'C:\x3-project',*args])
def table(p):
    lines=p.read_text(encoding='utf-8-sig').splitlines();h=next(i for i,x in enumerate(lines) if x.split('\t')[0]=='ID')
    keys=lines[h].split('\t');return [dict(zip(keys,line.split('\t'))) for line in lines[h+1:] if line and line.split('\t')[0].isdigit()]
assets=json.loads((R/'player_assets_48h.json').read_text(encoding='utf-8'))['rows']
act=json.loads((R/'player_marble_activity_48h.json').read_text(encoding='utf-8'))['rows']
for x in assets:print(x['created_at'],x['asset_id'],x['change_type'],x['change_count'],x['balance'],x['reason_id'])
for x in act:print('ACT',x['created_at'],x['attribute1'])
extra=['client/Assets/Scripts/CSShared/Common/Const/ActivityConst.cs','client/Assets/Scripts/CSShared/Common/Server~/BI/BIUserCommonActivity.cs','client/Assets/Scripts/CSShared/Common/SysOpReason.cs','client/Assets/Scripts/CSShared/Game/DataModel/ActivityData.cs']
historical=['gdconfig/tsv/ActvOnline__ActvOnline.tsv','gdconfig/tsv/ActvMarble__ActvMarble.tsv','gdconfig/tsv/ActvMarble__ActvMarbleReward.tsv','gdconfig/tsv/ActvMarble__ActvMarbleAngle.tsv','client/Assets/Scripts/UI/ActvMarble/MarbleManager.cs','server/GameServer.Hotfix/PlayerMeta/Activity/ActivityMeta.Marble.cs','client/Assets/Scripts/UI/Activity/UIActvMarble.cs']
m=[]
for sha,paths,prefix in [(S,extra,'extra_'),(H,historical,'historical_')]:
    for path in paths:
        b=git('show',sha+':'+path);name=prefix+('server_' if path.startswith('server') else '')+path.rsplit('/',1)[-1]
        (R/'source'/name).write_bytes(b);m.append(dict(commit=sha,git_path=path,snapshot='source/'+name,sha256=hashlib.sha256(b).hexdigest()))
(R/'extra_source_manifest.json').write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8')
config={}
for file,ids in [('ActvOnline__ActvOnline.tsv',{'101042'}),('ActvMarble__ActvMarble.tsv',{'8511'}),('ActvMarble__ActvMarbleReward.tsv',set()),('Item__Item.tsv',{'1214','1215','1216','1217','1218'}),('Server__Server.tsv',{'2290'})]:
    rows=table(R/'source'/file)
    if ids:rows=[x for x in rows if x['ID'] in ids]
    else:rows=[x for x in rows if x.get('Group') in {'85011','85012','85013','85015','85114'}]
    config[file]=rows
    old=R/'source'/('historical_'+file)
    if old.exists():
        oldrows=table(old)
        if ids:oldrows=[x for x in oldrows if x['ID'] in ids]
        else:oldrows=[x for x in oldrows if x.get('Group') in {'85011','85012','85013','85015','85114'}]
        config['historical_'+file]=oldrows
        print('CONFIG_EQUALS',file,oldrows==rows)
(R/'configuration_chain.json').write_text(json.dumps(config,ensure_ascii=False,indent=2),encoding='utf-8')
print('games',len(act),'assets',len(assets),'asset_totals',dict(collections.Counter((x['asset_id'],x['change_type'],x['reason_id']) for x in assets)))
print('logins columns',[x['Column'] for x in json.loads((R/'login_columns.json').read_text(encoding='utf-8'))['rows']])
