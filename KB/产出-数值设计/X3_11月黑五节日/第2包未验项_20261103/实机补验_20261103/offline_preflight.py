from pathlib import Path
import json,subprocess,hashlib,re,datetime,shutil
O=Path(__file__).parent;MAIN=Path(r'C:/x3-project');TARGET=Path(r'D:/X3Worktrees/bf3733-merged-df11-20261103')
def git(root,*args):return subprocess.check_output(['git','-C',str(root),*args]).decode('utf-8',errors='replace').strip()
def sha(b):return hashlib.sha256(b).hexdigest()
audit=json.loads((O/'static_audit.json').read_text(encoding='utf-8'))
codefiles={
 '3767':['client/Assets/Scripts/CSSharedHotfix/Game/Activity/ActivityTriggerConditions/ActivityChainPackCondition.cs','client/Assets/Scripts/UI/Package/UIChainPack.cs','client/Assets/Scripts/UI/Package/UIChainPack.ChainItem.cs','client/Assets/Scripts/UI/UIChainPackFullScreen.cs','client/Assets/Scripts/Entity/Player/Gift/GiftMeta.cs','server/GameServer.Hotfix/PlayerMeta/Gift/GiftMeta.ChainPack.cs'],
 'Skin15':['client/Assets/Scripts/UI/Actv/UIActvVisitPack.cs','client/Assets/Scripts/UI/Furniture/FurnitureSkinBuy.cs','client/Assets/Scripts/UI/Furniture/FurnitureSkin.cs'],
 '第1包遗留':['client/Assets/Scripts/Entity/Player/SkinMeta.cs','server/GameServer.Hotfix/PlayerMeta/SkinMeta.cs','client/Assets/Scripts/UI/Actv/UIActvMainPanel.cs','client/Assets/Scripts/UI/HUD/HUDMap/Element/UIHUDActvIcon.cs','client/Assets/Scripts/UI/Activity/UIActvPreorderPack.cs','client/Assets/Scripts/CSShared/Common/Utils/ActivityUtils.ExpiredItemReplace.cs','server/GameServer.Hotfix/PlayerMeta/Gift/GiftMeta.ExpiredItemReplace.cs'],
 '卡111':['client/Assets/Scripts/Entity/Player/MemorialCardMeta.cs','server/GameServer.Hotfix/PlayerMeta/MemorialCardMeta.cs','client/Assets/Scripts/UI/Date/UIMemorialCard.cs','client/Assets/Scripts/UI/Date/UIMemorialCard.ContentActions.cs','client/Assets/Scripts/UI/Date/UIMemorialCardPreview.LevelFlow.cs','client/Assets/Scripts/UI/Tools/UIHelper.MemorialCard.cs']}
codes={}
for topic,files in codefiles.items():
 entries=[]
 for name in files:
  p=MAIN/name;old=subprocess.check_output(['git','-C',str(TARGET),'show','HEAD:'+name]);blob=p.read_bytes() if p.exists() else b''
  entries.append({'path':name,'exists':p.exists(),'main_sha256':sha(blob) if blob else None,'target_sha256':sha(old),'content_equal_normalized_eol':blob.decode('utf-8-sig').replace('\r\n','\n')==old.decode('utf-8-sig').replace('\r\n','\n')})
 codes[topic]=entries
protos={}
for name in ['memorialCard','furniture','skin','visit','gift']:
 path='client/Assets/TFWConfig/Protobuf/'+name+'.proto';m=(MAIN/path).read_bytes();t=subprocess.check_output(['git','-C',str(TARGET),'show','HEAD:'+path]);a=m.decode('utf-8-sig').replace('\r\n','\n');b=t.decode('utf-8-sig').replace('\r\n','\n')
 protos[name]={'main_sha256':sha(m),'target_sha256':sha(t),'equal_normalized_eol':a==b}
 if name=='gift':
  def message(text,name):
   match=re.search(r'\bmessage\s+'+name+r'\s*\{',text);assert match
   i=match.end();start=i;level=1
   while level:
    if text[i]=='{':level+=1
    elif text[i]=='}':level-=1
    i+=1
   return text[start:i-1]
  protos[name]['base_messages']={n:message(a,n)==message(b,n) for n in ['BuyGiftReq','BuyGiftAck']}
  common=lambda s:[x.strip() for x in message(s,'BuyGiftExtraInfo').splitlines() if x.strip() and 'couponExtraInfo' not in x and 'unionRechargeBargainExtraInfo' not in x]
  protos[name]['BuyGiftExtraInfo_existing_fields_equal']=common(a)==common(b)
  protos[name]['boundary']='整份gift.proto禁止覆盖；两边非本范围的多倍券/联盟团购扩展不同，本范围只用既有subChainPackID。交接后再核实际程序集。'
required={'MemorialCard':['DKImageBig2','DKDynamic1','DKDynamic2','Memory1Dialogue','Memory2Dialogue'],'MemorialCardLevel':['UnlockContents'],'ActvOnline':['ExpiredItemReplace','ChainPackID'],'ChainPack':['Video','PackList']}
fields={}
for table,names in required.items():
 path=MAIN/f'client/Assets/Scripts/CSShared/Common/Cfg/CfgProtos/{table}.cs';s=path.read_text(encoding='utf-8-sig');fields[table]={'path':str(path),'sha256':sha(path.read_bytes()),'required_fields':{n:bool(re.search(r'\b'+n+r'\b',s)) for n in names}}
# 只读取现场主路径与36项主资源文件，不连接Editor，不扫描整仓内容。
resources=[];pathdir=MAIN/'client/Assets/Res/Config/DisplayKey';displaydir=MAIN/'client/Assets/Editor/Config/DisplayKey';paths={};displays={}
for p in pathdir.glob('Path_*.asset'):
 for k,v in re.findall(r'- key: (\S+)\s*\n\s+objPath: (.+)',p.read_text(encoding='utf-8-sig')):paths[k]=v
for p in displaydir.glob('Display_*.asset'):
 for k,v in re.findall(r'- key: (\S+)\s*\n\s+type: [^\n]*\n\s+desc: [^\n]*\n\s+guid: (\w+)',p.read_text(encoding='utf-8-sig')):displays[k if k.startswith('DK_') else 'DK_'+k]=v
for x in audit['resources']:
 p=MAIN/'client'/x['path'];exists=p.exists();blob=p.read_bytes() if exists else b''
 resources.append({'dk':x['key'],'target_path':x['path'],'exists_in_main':exists,'size':len(blob),'main_sha256':sha(blob) if blob else None,'is_lfs_pointer':blob.startswith(b'version https://git-lfs.github.com/spec/v1'),'main_runtime_path':paths.get(x['key']),'main_display_guid':displays.get(x['key']),'target_guid':x['display_guid'],'registered_path_matches':paths.get(x['key'])==x['path'],'registered_guid_matches':displays.get(x['key'])==x['display_guid']})
state=Path(r'C:/ADHD_agent/KB/产出-数值设计/X3_11月黑五节日/海妖拼图_20261030/共享Unity_20261102.json');d=json.loads(state.read_text(encoding='utf-8-sig'))
r={'at':datetime.datetime.now().astimezone().isoformat(),'main_branch':git(MAIN,'branch','--show-current'),'main_head':git(MAIN,'rev-parse','HEAD'),'target_commit':git(TARGET,'rev-parse','HEAD'),'scope':'offline filesystem/source only; runtime symbols and current account not yet observed','owner_observed':d.get('current_owner'),'bridge_calls':0,'shared_live_writes':False,'codes':codes,'protos':protos,'required_cfg_fields':fields,'resources':resources,'summary':{'code_missing':[x['path'] for es in codes.values() for x in es if not x['exists']],'main_media_missing':[x['dk'] for x in resources if not x['exists_in_main'] or x['is_lfs_pointer']],'main_registration_differences':[x['dk'] for x in resources if not x['registered_path_matches'] or not x['registered_guid_matches']],'disk_free_GiB':{drive:round(shutil.disk_usage(drive+':/').free/1024**3,2) for drive in ['D','E']}}}
(O/'offline_preflight.json').write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'target_commit':r['target_commit'],'owner_observed':r['owner_observed'],'protos':protos,'required_cfg_fields':{k:v['required_fields'] for k,v in fields.items()},'summary':r['summary'],'code_content_differences':{k:[x['path'] for x in v if not x['content_equal_normalized_eol']] for k,v in codes.items()}},ensure_ascii=False,indent=2))
