"""Evidence-based themes, explicit sets and preview-role corrections for the skin registry."""
import json
from pathlib import Path

THEMES={
 '春节 / 新春':['春节','新春','新年','春節','新春','newyear','springfestival','chunjie'],
 '圣诞 / 冰雪':['圣诞','聖誕','christmas','雪夜','冰雪','圣诞鹿车'],
 '万圣 / 暗黑':['万圣','萬聖','halloween','鬼影','恶魔','惡魔'],
 '情人 / 浪漫':['情人','valentine','玫瑰','玫雨','浪漫'],
 '复活节':['复活','復活','easter','彩蛋'],
 '中秋 / 月夜':['中秋','moonfestival','zhongqiu','月映','月宫','月宮'],
 '周年庆':['周年','anniversary'],
 '音乐 / 舞台':['音乐','音樂','music','乐章','樂章','舞台','霓虹','音符'],
 '海洋 / 海盗':['海洋','海盗','海盜','海底','海神','海龙','海龍','扬帆','揚帆','pirate','ocean','海贼','haizeiwang'],
 '科技 / 机甲':['科技','机甲','機甲','机械','機械','太空','星际','星際','宇宙','飞船','飛船','cyber','robot','mecha','spaceship'],
 '神话 / 奇幻':['神话','神話','奇幻','魔法','精灵','精靈','城堡','巨龙','巨龍','凤凰','鳳凰','天使','dragon','magic'],
 '动物 / 萌趣':['萌','猫','貓','狗','熊','兔','鹿','灵蛇','靈蛇','penguin','panda'],
 '军事 / 载具':['坦克','战机','戰機','轰炸','轟炸','军舰','軍艦','tank','military'],
 '美食 / 甜品':['美食','甜品','蛋糕','糖果','餐厅','餐廳','cake','food'],
 '运动 / 竞赛':['运动','運動','足球','赛车','賽車','世界杯','yundong','racing']}

def enrich(records,read,old,cache):
    effects=json.loads((cache/'effects_resolved.json').read_text(encoding='utf-8')) if (cache/'effects_resolved.json').is_file() else {}
    for r in records:
        refs=r['resource_keys'];advanced={k:v for k,v in refs.items() if 'advanced' in k and v}
        if r['project']=='last_war' and any('a_build_chenbaopifu_vip18_model_make' in str(v).lower() for v in refs.values()):
            r['preview_image']=None
            r['asset_status']='VIP18预启/制作中礼盒占位，不能当成已完成的主城外观预览。'
        is_vip_custom=any('v18prefab/' in str(v).lower() or 'a_build_chenbaopifu_vip18_model' in str(v).lower() for v in refs.values())
        if r['project']=='last_war' and advanced and is_vip_custom:
            # Generic VIP18 gift boxes are not the advanced appearance specified by this row.
            actual={Path(str(v).replace('\\','/')).name.lower() for v in advanced.values()}
            r['model_assets']=[a for a in r['model_assets'] if a['name'].lower() in actual]
            if not (r.get('preview_image') or {}).get('appearance_verified'):r['preview_image']=None
            r['resource_keys']={**advanced,**{k:v for k,v in refs.items() if 'advanced' not in k}}
            r['special_type']='定制外显'
            r['asset_status']='VIP18 定制主城；礼盒占位图已排除，实际定制外观预览待补。以 advanced 资源名查找。'
        if r['kind']=='主城特效':
            r['preview_image']=effects.get(r['key'])
            if r['preview_image'] and r['preview_image']['problems']:
                r['preview_image']['label']='原始播放 GIF（不完整）'
            if r['key']=='last_asylum-skin-2008' and r['preview_image']:
                r['preview_image']['problems'].append('目视复核：部分部件呈粉色，存在材质或着色器缺失；不作为完整还原效果。')
            r['asset_status']=('资源实际播放 GIF；'+('导出存在播放报错，可能不完整：'+'；'.join(r['preview_image']['problems']) if r['preview_image']['problems'] else '配置与 VFX 成品名称精确对应。')) if r['preview_image'] else ('默认无特效' if r['is_default'] or r['name']=='无特效' else '实际效果 GIF 待补；不以 ICON 代替特效。')
        r['theme_basis']='名称与资源路径关键词归类；不据此推断实际活动投放。'
        if r['kind'] in ['护卫外观','城防外观','护盾外观','迁城特效','岛屿外观']:r['special_type']=r['kind']
        text=(r['name']+' '+' '.join(str(v) for v in r['resource_keys'].values())).lower()
        r['themes']=[label for label,terms in THEMES.items() if any(term in text for term in terms)] or ['待分类']

    # Only an explicit festival suit reference proves that these appearances form a set.
    collections={r['InternalId']:r for r in read(old('State_of_Survival','storehouse_collection_main'))}
    dress={r['InternalId']:r for r in read(old('State_of_Survival','dress_up_main'))}
    items={r['InternalId']:r for r in read(old('State_of_Survival','itemlist'))}
    item_types={}
    for i in items.values():item_types.setdefault(i['Para1'],set()).add(i['Type'])
    kind_labels={'castle_outlook':'主城外观','march_outlook':'行军外观','guard_outlook':'护卫外观',
                 'shield_outlook':'护盾外观','defender_outlook':'城防外观','teleport_outlook':'迁城特效','lord_title':'头像框','title_outlook':'称号外显'}
    rewards={r['InternalId']:r for r in read(old('State_of_Survival','activity_festival_navigation_decoration_suit_reward'))}
    by_skin={r['skin_id']:r for r in records if r['project']=='State_of_Survival' and r.get('skin_id')}
    by_key={r['key']:r for r in by_skin.values()}
    suits=[]
    for row in read(old('State_of_Survival','activity_festival_navigation_decoration_suit')):
        collection=collections.get(row['CollectionSuit'])
        if not collection:continue
        members=[]
        for ident in json.loads(collection['CollectionComponentDressup']):
            d=dress.get(str(ident))
            if not d:continue
            linked=by_skin.get(str(ident))
            types=item_types.get(d['Id'],set())
            members.append({'id':str(ident),'name':d['Name_zh'] or d['Name_en'] or d['Id'],
                'kind':linked['kind'] if linked else ' / '.join(kind_labels[t] for t in sorted(types) if t in kind_labels) or '其他套装外显','resource_key':d['Model_3d'],
                'record_id':linked['key'] if linked else '', 'source_row':'dress_up_main.InternalId='+str(ident)})
        if not any(m['record_id'] for m in members):continue
        milestones=[]
        for ident in json.loads(row['ChestReward']):
            reward=rewards.get(str(ident))
            if not reward:continue
            gifts=[]
            for gift in json.loads(reward['RewardItem']):
                item=items.get(str(gift['i_id']),{})
                gifts.append((item.get('Name_zh') or item.get('Name_en') or str(gift['i_id']))+' × '+str(gift['num']))
            milestones.append({'threshold':reward['Num'],'rewards':gifts,'source_row':'activity_festival_navigation_decoration_suit_reward.InternalId='+str(ident)})
        suitid='SS-SUIT-'+row['InternalId']
        for m in members:
            if m['record_id']:
                linked=by_key[m['record_id']]
                linked.setdefault('sets',[]).append({'id':suitid,'name':collection['CollectionName_zh'] or collection['CollectionName_en']})
        suits.append({'key':suitid,'game':'SS','project':'State_of_Survival','kind':'外显套装','special_type':'套装',
            'name':collection['CollectionName_zh'] or collection['CollectionName_en'] or collection['Id'],
            'skin_id':row['InternalId'],'version':next(iter(by_skin.values()))['version'],
            'resource_keys':{'collection':collection['Id']},'model_assets':[],'preview_image':None,
            'source_rows':['activity_festival_navigation_decoration_suit.InternalId='+row['InternalId'],'storehouse_collection_main.InternalId='+collection['InternalId']],
            'members':members,'milestones':milestones,'set_flags':{k:row[k] for k in ['DeformableSuit','CastleCombination']},
            'themes':sorted({t for m in members if m['record_id'] for t in by_key[m['record_id']]['themes']}) or ['待分类'],
            'theme_basis':'沿用已解析套装成员的题材标签。','is_default':False,
            'asset_status':'配置明确列为节日外显套装；成员与收集奖励按原始 ID 对应。投放价格和实时售卖状态另行核实。'})
    return suits
