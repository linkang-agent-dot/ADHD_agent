"""Explicit non-city appearance registries; keep frame/nameplate/effect identities separate."""
import json,re
from collections import defaultdict
from pathlib import Path

def extend(add,read,old,new,base,cache):
    w=base/'art_inventory_20261117/wos_134_tables'
    lang={r['key']:r['text'] for r in read(w/'lang_zh_cn.csv')}
    kinds={r['type']:lang.get(r['name'],r['name']) for r in read(w/'skin_type.csv')}
    kinds.update({'3':'铭牌','4':'头像框','6':'迁城特效','7':'聊天气泡','8':'领主档案','9':'名片','10':'广播外观','11':'集结外观','12':'领主形象'})
    resources={r['id']:r for r in read(w/'skin_resources.csv')}
    for row in read(w/'skin_config.csv'):
        if row['skin_type'] in ['1','2']:continue
        r=resources[row['id']]
        add('wos',w/'skin_config.csv',row,kinds.get(row['skin_type'],'其他外显（原类型'+row['skin_type']+'）'),lang.get(r['skin_name'],r['skin_name']),
            [r.get(k,'') for k in ['skin_icon','get_show','skin_nameplate','skin_avatarframe']],
            {k:v for k,v in r.items() if ('module' in k or 'prefab' in k) and v not in ['0','[]']},
            item_ids=[row['permanent_item']] if row['permanent_item']!='0' else [],
            evidence='skin_type.type → 中文name；type5未在当前枚举导出出现，保留原始类型，不补猜')
    maps={'last_war':{'2':'头像框','3':'铭牌','5':'聊天气泡','6':'无人机外观','9':'地图表情'},
          'lastz':{'2':'头像框','8':'聊天气泡','9':'铭牌'},
          'dark_war_survival':{'2':'头像框','3':'铭牌','6':'聊天气泡'}}
    for game,kinds in maps.items():
        table='lw_decoration' if game=='last_war' else 'decoration';path=new(game,table)
        lang=json.loads((base/game/'probe_20261116/lang'/('ChineseSimplified.json' if game=='dark_war_survival' else 'zh_CN.json')).read_text(encoding='utf-8'))
        for row in read(path):
            if row['type'] not in kinds:continue
            name=str(lang.get(row['name'],row['name']))
            if name in ['0','']:continue
            add(game,path,row,kinds[row['type']],name,[row.get(k,'') for k in ['image','icon','preview_image']],
                {k:row.get(k,'') for k in ['model','model_world']},evidence='decoration明确type及模型/图标命名交叉确认；不把load占位(type10)列为独立外观')
    path=old('last_asylum','mapskininfo')
    kinds={'2':'铭牌','4':'聊天气泡','7':'头像框','6':'无人机外观','8':'地图表情'}
    for row in read(path):
        if row['type'] not in kinds:continue
        add('last_asylum',path,row,kinds[row['type']],row['name'],[row.get(k,'') for k in ['UIPicStatic','UVAPicPreview','UVAPic','model','pic','UIPic']],
            {k:row.get(k,'') for k in ['model','mapModel','UIPic']},evidence='mapskininfo.type + pic_touxiangkuang/pic_mingpai等原始命名交叉确认')
    # SkinConf includes frames and nameplates in the same exported table.
    path=old('Top-Force','SkinConf')
    for row in read(path):
        ident=int(row['ID'])
        if 1000<=ident<2000 or 4000<=ident<5000:continue
        kind={2:'头像框',3:'铭牌',5:'迁城特效',6:'聊天表情',7:'聊天气泡'}.get(ident//1000)
        if not kind:continue
        add('Top-Force',path,row,kind,row['Name__CN'] or row['Name__EN'],
            [row.get(k,'') for k in ['SkinImage','UnlockImage','Icon','Model']],{k:row.get(k,'') for k in ['Model','ModelWorld']},
            evidence='SkinConf ID分段 + Icon/Name中文交叉确认，保留原始ID')
    from pns_probe import rows as pns
    groups=defaultdict(list)
    for row in pns('item'):
        kind={'300':'头像框','130':'铭牌','133':'行军拖尾','1099':'聊天气泡'}.get(row['itemType'])
        if kind and row.get('name'):groups[(kind,row['itemType'],row['itemChildType'])].append(row)
    for (kind,typ,child),related in groups.items():
        r=related[0];name=re.sub(r'[（(](?:永久|\d+\s*(?:天|小时|日))[）)]','',r['name'])
        add('puzzles_and_survival',old('puzzles_and_survival','item'),r,kind,name,[i['icon'] for i in related],{},
            ident='other-'+typ+'-'+child,item_ids=[i['id'] for i in related],evidence='itemType明示 + 中文description用途确认；按itemChildType合并期限变体，自选箱/兑换币不冒充外观')
    kinds={'lord_title':'头像框','title_outlook':'称号外显','guard_outlook':'护卫外观','defender_outlook':'城防外观',
           'teleport_outlook':'迁城特效','shield_outlook':'护盾外观','chat_bubbles':'聊天气泡','city_emoticons':'地图表情','island_skin':'岛屿外观'}
    path=old('State_of_Survival','itemlist');groups=defaultdict(list)
    for row in read(path):
        if row['Type'] in kinds and row.get('Name_zh'):groups[(row['Type'],row['Para1'])].append(row)
    dress={r['Id']:r for r in read(old('State_of_Survival','dress_up_main'))}
    for (typ,entity),related in groups.items():
        d=dress.get(entity);r=d or related[0]
        add('State_of_Survival',old('State_of_Survival','dress_up_main') if d else path,r,kinds[typ],
            (d['Name_zh'] or d['Name_en']) if d else re.sub(r'[（(](?:永久|\d+\s*(?:天|小时|日))[）)]','',related[0]['Name_zh']),
            ([d.get(k,'') for k in ['Image','Icon','PreviewModel']] if d else [])+[i['ImageCentral'] for i in related],
            {k:d.get(k,'') for k in ['Model_3d','Model_3dBack']} if d else {},
            ident=d['InternalId'] if d else 'item-'+related[0]['InternalId'],item_ids=[i['InternalId'] for i in related],
            evidence='itemlist.Type中文Name/Description确认实际外显类别，Para1可对应dress_up_main.Id则关联；lord_title为头像框，title_outlook为称号')
