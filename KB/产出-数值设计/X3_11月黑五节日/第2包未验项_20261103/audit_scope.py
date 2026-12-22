from pathlib import Path
import sys,subprocess,json,re,hashlib,datetime,importlib
WT=Path(sys.argv[1]);OUT=Path(sys.argv[2]);OUT.mkdir(exist_ok=True)
sys.path.insert(0,str(WT/'gdconfig/Tools/table_exporter'))
from TsvSheet import TsvSheet
CACHE={};RAW={}
def table(name):
    if name not in CACHE:
        p=WT/'gdconfig/tsv'/name;s=TsvSheet.from_file(str(p));h=s.row_values(5)
        CACHE[name]=[{k:v for k,v in zip(h,s.row_values(i)) if k} for i in range(6,s.nrows) if any(s.row_values(i))]
        RAW[name]={'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'rows':len(CACHE[name])}
    return CACHE[name]
def byid(name):return {r.get('ID',r.get('Id')):r for r in table(name)}
def split(s):return [x for x in (s or '').split('|') if x]
def gitbytes(p):return subprocess.check_output(['git','-C',str(WT),'show','HEAD:'+p])
AO=byid('ActvOnline__ActvOnline.tsv');CP=byid('Pack__ChainPack.tsv');PACK=byid('Pack__Pack.tsv');PRICE=byid('Pack__PackPrice.tsv');ITEM=byid('Item__Item.tsv');REWARD=table('Reward__Reward.tsv')
REW={}
for r in REWARD:REW.setdefault(r['RewardID'],[]).append(r)
assert len(REW['15921904'])==4 and len(REW['15921905'])==2 and len(REW['211173'])==5
result={'at':datetime.datetime.now().astimezone().isoformat(),'commit':subprocess.check_output(['git','-C',str(WT),'rev-parse','HEAD'],text=True).strip(),'wt':str(WT),'scope':'static + local exported protobuf; no runtime/GM','sections':{},'issues':[]}
chains=[];all_packids=[];keys=set()
for aid,cid in [('106111','907'),('106112','908')]:
    a=AO[aid];c=CP[cid];assert a['ContentID']==cid==a['ChainPackID'] and a['IsOn']==c['IsOn']=='1'
    entries=[]
    for pid in split(c['PackList']):
        all_packids.append(pid);p=PACK[pid];price=PRICE[p['Price']];rr=REW[p['Content']]
        assert p['IsOn']=='1' and p['BuyCount']=='1' and int(price['Dollar'])==4999
        assert all(x['ItemType']!='1' or x['ItemID'] in ITEM for x in rr)
        entries.append({'pack':p,'price':price,'reward_rows':rr,'items':{x['ItemID']:ITEM[x['ItemID']] for x in rr if x['ItemType']=='1'}})
        keys.update(v for k,v in p.items() if k in ['Head','Icon','RoleImg','MainBg','BottomBg','OtherBottomBg','ContentBg','MallContentBg'] and v.startswith('DK_'))
    keys.update(v for k,v in c.items() if k in ['Icon','Video'] and v.startswith('DK_'))
    chains.append({'activity':a,'chain':c,'entries':entries,'group_note':'GroupId/TimeController blank; triggered duration supplied externally. Condition GetActivityUIType=null; UIRecharge/chain window routing, not a missing generic activity tab.'})
white=[]
for aid in map(str,range(100652,100657)):
    a=AO[aid];wl=set(split(a['RechargePointPackWhitelist']));tasks=[t for t in table('ActvTask__ActvTask.tsv') if t.get('ContentID')==a['ContentID']]
    missing=sorted(set(all_packids)-wl);assert not missing and tasks and all(t['TaskType']=='902' and t['Parameter1']==a['ContentID'] for t in tasks)
    white.append({'activity_id':aid,'content_id':a['ContentID'],'whitelist_count':len(wl),'missing':missing,'task_type':902,'task_rows':tasks})
result['sections']['3767']={'verdict':'通过（静态/导表）；售卖过程要实机','chains':chains,'whitelist':white,'missing_references':[]}
flash=table('ActvFlashSale__ActvFlashSale.tsv');flash_ao=[a for a in AO.values() if a['ActvType']=='84'];black=[a for a in flash_ao if '黑五' in a.get('列1','') or a.get('GroupId') in ['168','173']]
assert not black
stage=[]
for f in flash:
    thresholds=split(f.get('StageThresholds'));rewards=split(f.get('StageRewardIds'))
    if thresholds or rewards:
        assert len(thresholds)==len(rewards) and all(r in REW for r in rewards)
        stage.append({'config':f,'rewards':{r:REW[r] for r in rewards}})
result['sections']['3733']={'verdict':'有问题：本期配置未接入','all_flash_activities':flash_ao,'flash_configs':flash,'blackfriday_matches':black,'all_shelves':table('ActvFlashSale__ActvFlashSalePack.tsv'),'existing_stage_enabled':stage,'stage_note':'Existing 8208 Halloween A only. Server counts cash/gem shelf delivery, claims by threshold and bitmask, rolls back mask if endow fails, ending mail path exists; source analysis only, not executed.'}
result['issues'].append({'id':'BF3733-MISSING','severity':'blocker_for_this_feature','finding':'df11无黑五Type84活动及专属ActvFlashSale货架/阶段奖；仅8208万圣A启用3/6/10','fix':'从最新df11新修复分支补黑五专属AO/FlashSale/PackGroup/Pack/Reward与阶段阈值奖励；明确同窗与付费包后补100652..100656白名单，需用户定投放数值，不借旧万圣行冒充','affected_branch':'origin/dev_festival_11 @'+result['commit'],'applied':False})
furn=byid('FurnitureSkin__FurnitureSkin.tsv');fids=['1001015','2001020','3001016'];skinrows=[furn[i] for i in fids];fpack=PACK['211173'];fitems={x['ItemID']:ITEM[x['ItemID']] for x in REW[fpack['Content']] if x['ItemType']=='1'}
assert all(any(i['UseParameter']==fid for i in fitems.values()) for fid in fids)
visit=byid('ActvVisitPack__ActvVisitPack.tsv')['5610'];assert AO['105609']['ContentID']=='5610' and visit['PackID']=='211173'
obtain=byid('ItemObtain__ItemObtain.tsv');ob=obtain['101119'];assert ob['Value']=='105609'
for f in skinrows:
    for k in ['Icon','DoorDisplaykey','PillarDisplaykey','WallDisplaykey','FloorMaterial']:
        if f.get(k):keys.add(f[k])
result['sections']['Skin15']={'verdict':'有问题（获取途径万圣ICON）；购买/装扮要实机','furniture_rows':skinrows,'activity':AO['105609'],'visit':visit,'pack':fpack,'reward':REW['211173'],'items':fitems,'obtain':ob,'price':PRICE[fpack['Price']]}
if 'halloween' in ob['ObtainIcon']:
    result['issues'].append({'id':'SKIN15-OBTAIN-ICON','severity':'visual_config','finding':'ItemObtain101119仍指DK_img_Activity_halloween_icon_7；跳转105609正确','fix':'用户确认后只改ItemObtain101119.ObtainIcon为本期活动一致的DK_icon_global_bf_invitation，先核登记/尺寸，不改跳转和投放','affected_branch':'origin/dev_festival_11 @'+result['commit'],'applied':False})
groups=byid('ActvOnline__ActvGroup.tsv');gg=[groups[i] for i in ['168','173']]
assert all('Thanksgiving' in g[k] for g in gg for k in ['TopFrame','BottomFrame','ExitBtn','LightTab','DarkTab'])
for g in gg:
    keys.update(v for k,v in g.items() if v.startswith('DK_'))
skin=byid('Skin__Skin.tsv')['1025'];assert ITEM['81158']['UseParameter']=='1025|1|-1' and skin['DK_Prefab']=='DK_Homeland_thanksgiving'
keys.update([skin['DK_Prefab'],skin['DK_Head']])
pre=AO['106911'];pc=CP['876'];prs={pid:REW[PACK[pid]['Content']] for pid in split(pc['PackList'])}
assert pre['ExpiredItemReplace']=='1242,4,15921908'
assert REW['15921908'][0]['ItemID']=='1057' and REW['15921908'][0]['MinNum']=='1'
replacements=[]
for pid,rr in prs.items():
    for r in rr:
        if r['ItemID']=='1242':replacements.append({'pack':pid,'keys':int(r['MinNum']),'compass_if_all_key_activities_closed':int(r['MinNum'])//4})
assert sorted(x['compass_if_all_key_activities_closed'] for x in replacements)==[15,31]
result['sections']['第1包遗留']={'verdict':'通过（静态/导表）；主城/外框/预购/HUD要实机','skin1025':skin,'unlock_item81158':ITEM['81158'],'groups':gg,'preorder_activity':pre,'preorder_chain':pc,'preorder_rewards':prs,'replacements':replacements,'condition':'Only replace when no running activity recycles item1242; activity count/cache must be real server state, do not manually toggle client flags.'}
card=byid('MemorialCard__MemorialCard.tsv')['111'];levels=[x for x in table('MemorialCard__MemorialCardLevel.tsv') if x['Group']==card['PropertyGroup']];levels.sort(key=lambda x:int(x['Level']))
assert [int(x['Num']) for x in levels]==[1,3,6,12,20,20]
assert [x['UnlockContents'] for x in levels]==['','1','2','3','4','5']
dialogues=byid('Dialogue__Dialogue.tsv');ds=[]
for prefix in ['11101','11102']:
    ds.extend([x for k,x in dialogues.items() if k.startswith(prefix)])
assert len(ds)==12
keys.update(card[k] for k in ['DK_ImageSmall','DK_ImageBig','DK_ImageBig2','DK_Dynamic1','DK_Dynamic2'] if card.get(k));keys.update(['DK_icon_card_image_111','DK_img_memorial_card_111_memory1','DK_img_memorial_card_111_memory2','DK_img_memorial_card_111_puzzle'])
result['sections']['卡111_L2-L6']={'verdict':'通过（静态/导表）；逐级解锁/升级到账/重登要实机','card':card,'level_rows':levels,'additional_copies_after_level1':sum(int(x['Num']) for x in levels[1:]),'copies_from_zero':sum(int(x['Num']) for x in levels),'dialogue_rows':ds,'runtime_coverage':'prior 40-shovel run covers Lv1 only; does not cover Lv2..6'}
# Scoped DK registry/path/GUID and tracked resource existence. No media download or main workspace mutation.
tracked=set(subprocess.check_output(['git','-C',str(WT),'ls-tree','-r','--name-only','HEAD','client'],text=True).splitlines())
pathmap={};display={}
for p in (WT/'client/Assets/Res/Config/DisplayKey').glob('Path_*.asset'):
    for key,path in re.findall(r'- key: (\S+)\s*\n\s+objPath: (.+)',p.read_text(encoding='utf-8-sig')):pathmap[key]=path
for p in (WT/'client/Assets/Editor/Config/DisplayKey').glob('Display_*.asset'):
    for k,guid in re.findall(r'- key: (\S+)\s*\n\s+type: [^\n]*\n\s+desc: [^\n]*\n\s+guid: (\w+)',p.read_text(encoding='utf-8-sig')):display[k if k.startswith('DK_') else 'DK_'+k]=guid
resources=[]
for key in sorted(keys):
    path=pathmap.get(key);entry={'key':key,'path':path,'display_guid':display.get(key)}
    entry['tracked']=bool(path and 'client/'+path in tracked);entry['meta_tracked']=bool(path and 'client/'+path+'.meta' in tracked)
    if entry['meta_tracked']:
        meta=gitbytes('client/'+path+'.meta').decode('utf-8-sig');m=re.search(r'^guid: (\w+)',meta,re.M);entry['meta_guid']=m.group(1) if m else None;entry['guid_match']=entry['meta_guid']==entry['display_guid']
    resources.append(entry)
result['resources']=resources
result['resource_problems']=[x for x in resources if not all([x.get('path'),x.get('display_guid'),x['tracked'],x['meta_tracked'],x.get('guid_match')])]
# Same exact TSV source exported protobuf, including deduplicated whitelist reverse index.
sys.path.insert(0,str(WT/'gdconfig/temp_dev/python_pb'))
binary={}
for name in ['ActvOnline','ActvFlashSale','ChainPack','Pack','Reward','MemorialCard','MemorialCardLevel','Skin','FurnitureSkin','ActvGroup','ActvTask']:
    mod=importlib.import_module(name+'_pb2');m=getattr(mod,'C'+name)();path=WT/f'gdconfig/temp_dev/ProtoGen/{name}.bytes';m.ParseFromString(path.read_bytes());binary[name]={'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'cfg_count':m.CfgCount};binary[name]['message']=m
act=binary['ActvOnline']['message'];whitemap={}
for pid in all_packids:
    vals=list(act.RechargePointPackToContentIds[int(pid)].Vals);assert len(vals)==len(set(vals)) and set(vals)=={629,630,631,632};whitemap[pid]=vals
for aid in range(100652,100657):assert set(map(int,all_packids))<=set(act.Configs[aid].RechargePointPackWhitelist)
assert set(binary['ActvFlashSale']['message'].Configs)=={8202,8205,8206,8208,8209}
for name in binary:binary[name].pop('message')
result['binary']={'tables':binary,'six_pack_whitelist_reverse_map':whitemap,'deduplicated':True}
result['input_tables']=RAW
(OUT/'static_audit.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'sections':{k:v['verdict'] for k,v in result['sections'].items()},'resource_checked':len(resources),'resource_problems':result['resource_problems'],'issues':result['issues'],'card_copies':result['sections']['卡111_L2-L6']['copies_from_zero']},ensure_ascii=False))
