"""Build the complete visible city/march registry for the eight user-confirmed games."""
import csv,json,re
from collections import Counter,defaultdict
from pathlib import Path

ROOT=Path(__file__).resolve().parent.parent
BASE=Path(r'D:\gamelab_cache')
CACHE=BASE/'skin_catalog_8games_20261117'
GAMES={'wos':('WOS','WOS'),'last_war':('Last War','LastWar'),'lastz':('Last Z','LastZ'),
       'dark_war_survival':('Dark War','DarkWar'),'last_asylum':('Last Asylum','LastAsylum'),
       'puzzles_and_survival':('P&S','PuzzlesAndSurvival'),'Top-Force':('Top Force','TopForce'),
       'State_of_Survival':('State of Survival','StateOfSurvival')}


def read(path):
    with path.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))


def old(game,name):return BASE/game/'probe_20261116/tables'/(name+'.csv')
def new(game,name):return CACHE/game/'tables'/(name+'.csv')
def txt(lang,value):return str(lang.get(str(value),value) or '')
def stem(value):return str(value).replace('\\','/').rsplit('/',1)[-1].rsplit('.',1)[0].lower()


def build():
    records=[];coverage=[]
    legacy=json.loads((ROOT/'美术资产/资产索引.json').read_text(encoding='utf-8'))
    old_images={r['key']:r.get('preview_image') for r in legacy['records'] if r.get('preview_image')}
    snapshots=json.loads((CACHE/'skin_images_resolved.json').read_text(encoding='utf-8')) if (CACHE/'skin_images_resolved.json').is_file() else {}
    versions={g:json.loads((ROOT/f/'source_manifest.json').read_text(encoding='utf-8'))['version'] for g,(_,f) in GAMES.items() if g!='wos'}
    versions['wos']='目录raw_1.34.19，APK未独立绑定'
    model_catalogs={g:json.loads((CACHE/g/'models_all.json').read_text(encoding='utf-8')) for g in GAMES}

    def add(game,path,row,kind,name,icons,models,ident=None,item_ids=None,legacy_key=None,evidence=''):
        ident=str(ident or row.get('id') or row.get('ID') or row.get('InternalId'))
        key=(f'WOS-SKIN-{ident}' if game=='wos' else f'{game}-skin-{ident}')
        model_keys={k:v for k,v in models.items() if v and not str(v).isdigit()}
        icons=list(dict.fromkeys(x for x in icons if x and x not in ['0','{}','[]']))
        source_key=next(k for k in ['id','ID','InternalId'] if k in row)
        record={'key':key,'game':GAMES[game][0],'project':game,'kind':kind,'name':name or f'未命名外观 {ident}',
                'version':versions[game],'skin_id':ident,'item_ids':item_ids or [],'icon_key':icons[0] if icons else '',
                'image_keys':icons,'resource_keys':model_keys,'source':str(path),
                'source_rows':[path.stem+'.'+source_key+'='+str(row[source_key])],'classification':evidence,
                'report':'../'+GAMES[game][1]+'/节日限定拆解.md',
                'asset_status':'配置中已定位；模型下载/图片状态分别记录','distribution':'资源目录；不由资源存在反推当前售卖或投放',
                'is_default':any(x in (name or '') for x in ['默认','初始','经典']),
                'preview_image':snapshots.get(key) or old_images.get(legacy_key or key)}
        models_all=model_catalogs[game]
        wanted={stem(x) for x in model_keys.values() if len(stem(x))>=3}
        record['model_assets']=[a for a in models_all['items'] if stem(a['name']) in wanted]
        records.append(record)

    # WOS uses the explicit skin_type registry. One entity, not one row per duration.
    wbase=BASE/'art_inventory_20261117/wos_134_tables'
    lang={r['key']:r['text'] for r in read(wbase/'lang_zh_cn.csv')}
    resource={r['id']:r for r in read(wbase/'skin_resources.csv')}
    for row in read(wbase/'skin_config.csv'):
        if row['skin_type'] not in ['1','2']:continue
        r=resource[row['id']]
        add('wos',wbase/'skin_config.csv',row,'主城外观' if row['skin_type']=='1' else '行军外观',
            txt(lang,r['skin_name']),[r['skin_icon'],r.get('get_show','')],
            {k:r[k] for k in ['module_id','module_id_m','module_id_l','furnace_module_id','law_module_id']},
            item_ids=[row['permanent_item']],evidence='skin_type.name同目录解析，1城镇/2行军')

    for game in ['last_war','lastz','dark_war_survival']:
        path=new(game,'lw_decoration' if game=='last_war' else 'decoration')
        langfile='ChineseSimplified.json' if game=='dark_war_survival' else 'zh_CN.json'
        lang=json.loads((BASE/game/'probe_20261116/lang'/langfile).read_text(encoding='utf-8'))
        for row in read(path):
            if row['type']=='1':kind='主城外观'
            elif row['type']=='4':kind='主城特效' if game=='last_war' else '行军外观'
            else:continue
            add(game,path,row,kind,txt(lang,row['name']),[row.get(k,'') for k in ['image','icon','preview_image']],
                {k:row.get(k,'') for k in ['model','model_world','model_new','model_world_new','model_advanced','model_world_advanced']},
                evidence='decoration.type分类，经同表默认名称/模型与既有实际外显样例核对；Last War type4为基地特效，不作行军')

    path=old('last_asylum','mapskininfo')
    model_table={r['id']:r for r in read(new('last_asylum','modelconfigbase'))}
    for row in read(path):
        if row['type'] not in ['1','3']:continue
        refs={k:row.get(k,'') for k in ['model','mapModel','UIPic']}
        model=model_table.get(row['model'],{})
        refs.update({'linked_'+k:v for k,v in model.items() if k in ['model','cityModel']})
        add('last_asylum',path,row,'主城外观' if row['type']=='1' else '主城特效',row['name'],
            [row[k] for k in ['UIPicStatic','pic','UIPic']],refs,
            evidence='mapskininfo.type1城堡/type3城堡氛围；marchskin实际导出0行，另记覆盖缺口')

    # P&S localized overlays share the numeric row key; durations are item variants.
    from pns_probe import rows as pnsrows
    items=pnsrows('item')
    for table,kind in [('castlesurfaceconfig','主城外观'),('marchmodel','行军外观')]:
        path=old('puzzles_and_survival',table) if table=='castlesurfaceconfig' else new('puzzles_and_survival',table)
        rs=pnsrows(table) if table=='castlesurfaceconfig' else read(path)
        if table=='marchmodel':
            overlay={r['_key']:r for r in read(CACHE/'puzzles_and_survival/text/marchmodel.csv')}
            for r in rs:r.update({k:v for k,v in overlay.get(r['_key'],{}).items() if v})
        for row in rs:
            name=row.get('platGiftName') or row.get('name') or ''
            subtype=row.get('itemChildType')
            related=[i for i in items if subtype not in ['0',''] and i.get('itemChildType')==subtype]
            itemids=[i['id'] for i in related]
            prior=next((r['key'] for r in legacy['records'] if r['game']=='P&S' and r.get('item_id') in itemids),None)
            # Preserve known prior identity even if the exported item subtype column differs.
            if table=='castlesurfaceconfig' and row['id']=='1072':prior='PNS-ITEM-30102767'
            if table=='marchmodel' and '圣诞鹿车' in name:prior='PNS-ITEM-31105096'
            add('puzzles_and_survival',path,row,kind,name,[row.get('icon','')]+[i['icon'] for i in related if i.get('icon')],
                {'model':row.get('icon','') if kind=='主城外观' else row.get('worldformation','')},
                ident=('city-' if table=='castlesurfaceconfig' else 'march-')+row['id'],item_ids=itemids,legacy_key=prior,
                evidence='castlesurfaceconfig与marchmodel分别是主城/行军实体表，中文overlay按_key合并')

    path=old('Top-Force','SkinConf')
    for row in read(path):
        ident=int(row['ID'])
        if not (1000<=ident<2000 or 4000<=ident<5000):continue
        add('Top-Force',path,row,'主城外观' if ident<2000 else '主城特效',row['Name__CN'] or row['Name__EN'],
            [row.get(k,'') for k in ['SkinImage','UnlockImage','Icon']],{k:row.get(k,'') for k in ['Model','ModelWorld','ModelWorldHigh']},
            evidence='SkinConf 1000段为主城、4000段为主城特效；名称/图标和既有SkinConf1003已核样例互证')
    path=old('Top-Force','BuildingSkinConf')
    for row in read(path):
        add('Top-Force',path,row,'建筑涂装',row['SkinName__CN'] or row['SkinName__EN'],[row['SkinIcon']],
            {k:row[k] for k in ['Prefab1','Prefab2']},ident='building-'+row['ID'],item_ids=[row['ItemID']],
            evidence='BuildingSkinConf建筑涂装独立类别，不混计为主城或行军')

    path=old('State_of_Survival','dress_up_main')
    items=read(old('State_of_Survival','itemlist'))
    by_skin=defaultdict(list)
    for i in items:
        if i['Type'] in ['castle_outlook','march_outlook']:by_skin[i['Para1']].append(i)
    for row in read(path):
        related=by_skin.get(row['Id'],[])
        if not related:continue
        types={i['Type'] for i in related}
        assert len(types)==1,(row['Id'],types)
        add('State_of_Survival',path,row,'主城外观' if 'castle_outlook' in types else '行军外观',row['Name_zh'] or row['Name_en'],
            [row[k] for k in ['Image','Icon','PreviewModel']]+[i['ImageCentral'] for i in related],
            {k:row[k] for k in ['Model_3d','Model_3dBack','Model_3dGatherGo','Model_3dGatherBack']},
            item_ids=[i['InternalId'] for i in related],evidence='itemlist.Type明确castle_outlook/march_outlook，经Para1对应dress_up_main.Id；期限道具合并为同一外观')

    from extend_other_appearances import extend
    extend(add,read,old,new,BASE,CACHE)
    public_file=CACHE/'public_visual_references.json'
    if public_file.is_file():records.extend(json.loads(public_file.read_text(encoding='utf-8')))
    duplicate_keys=[k for k,n in Counter(r['key'] for r in records).items() if n>1]
    assert not duplicate_keys,duplicate_keys[:10]
    from enrich_skin_catalog import enrich
    suits=enrich(records,read,old,CACHE)
    from appearance_distribution import attach
    attach(records,BASE)
    from native_appearance_overlays import attach as attach_native
    attach_native(records,CACHE)
    from appearance_classification_reviews import attach as attach_classification
    attach_classification(records,CACHE)
    assert len({r['key'] for r in records})==len(records)
    for game,(display,folder) in GAMES.items():
        rs=[r for r in records if r['project']==game]
        catalog=json.loads((CACHE/game/'models_all.json').read_text(encoding='utf-8'))
        coverage.append({'project':game,'game':display,'version':versions[game],'records':len(rs),'kinds':dict(Counter(r['kind'] for r in rs)),
                         'images':sum(bool(r['preview_image']) for r in rs),'model_catalog_total':catalog['total'],
                         'model_matches':sum(bool(r['model_assets']) for r in rs),
                         'boundary':'本次读取的完整实体表与成品目录；不是当前在售清单。'+('marchskin导出0行，未推断全游戏没有行军皮肤。' if game=='last_asylum' else '')})
    # Keep the previously collected activity references, with their own kind.
    records.extend(r for r in legacy['records'] if r['kind']=='节日活动美术')
    # Supplemental official diagrams and suit records also carry the old SS alias.
    for record in records+suits:
        if record['game']=='SS':record['source_game_alias']='SS';record['game']=GAMES['State_of_Survival'][0]
    output={'scope':'用户确认8款；当前包内主城/行军实体全表，另列主城特效/建筑涂装；不按节日关键词筛选','special_sets':suits,
            'coverage':coverage,'records':records,'counts':dict(Counter(r['kind'] for r in records))}
    path=ROOT/'美术资产/八款游戏皮肤索引.json'
    path.write_text(json.dumps(output,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'records':len(records),'counts':output['counts'],'games':coverage},ensure_ascii=False))


if __name__=='__main__':build()
