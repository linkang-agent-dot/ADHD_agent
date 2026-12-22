"""Pinned read-only club interaction inventory. Writes only KB evidence."""
import sys,json,csv,io,re,collections
from pathlib import Path
ROOT=Path(r'C:\ADHD_agent\KB\产出-本地化与美术\X3\俱乐部互动_皮肤资源盘点_20261119_证据')
sys.path.insert(0,r'C:\ADHD_agent\KB\产出-数值设计\X3_11月黑五节日\钓鱼资源到位扫描_20261119_证据')
from snapshot import Snapshot,PINS
from audit_resources import Audit
PINS['df']='cbd7ba2d50adb6aafcdc7830934383e3f6c528c9';csv.field_size_limit(10**9)
BASIC=['greet','idle','reject','touch_head_low','touch_head_high','touch_hand_low','touch_hand_high','touch_body_low','touch_body_high'];LANGS=['cn','en','ru','de','fr']
def nums(t):return re.findall(r'(?<!\w)\d+(?!\w)',str(t or ''))
def clean(r):return {k:v for k,v in r.items() if v and not k.startswith('列')}
def tables(s,n):return [clean(r) for r in s.table(n)]
def textmap(s):
 raw=s.text('gdconfig/tsv/i18n/Text__Text.tsv');rd=csv.reader(io.StringIO(raw,newline=''),delimiter='\t');lang=next(rd)[3:19];rows=list(rd);out={}
 for r in rows[3:]:
  if not r:continue
  for k in r[0].split('|'):out[k]=dict(zip(lang,r[3:19]))
 return out,lang

def references(s,skins,items):
 skinids={r['ID'] for r in skins};itm={r['ID']:r for r in items};item_to_skin=collections.defaultdict(set);direct={sid:[] for sid in skinids}
 for r in items:
  if r.get('UseEffect')=='22':
   target=re.split(r'[|,]',r.get('UseParameter',''))[0]
   if target in skinids:item_to_skin[r['ID']].add(target)
 for r in skins:
  if r.get('ObtainItemID'):item_to_skin[r['ObtainItemID']].add(r['ID'])
 rewardrows=tables(s,'Reward__Reward');reward_to_skin=collections.defaultdict(set)
 for _ in range(8):
  before=sum(map(len,reward_to_skin.values()))+sum(map(len,item_to_skin.values()))
  for r in rewardrows:
   val=r.get('ItemID','');ss=item_to_skin.get(val,set()) if r.get('ItemType')=='1' else reward_to_skin.get(val,set()) if r.get('ItemType')=='3' else set()
   reward_to_skin[r.get('RewardID','')].update(ss)
  for r in items:
   if r.get('UseEffect')=='20':
    ss=set().union(*(reward_to_skin.get(v,set()) for v in nums(r.get('UseParameter'))))
    item_to_skin[r['ID']].update(ss)
  after=sum(map(len,reward_to_skin.values()))+sum(map(len,item_to_skin.values()))
  if after==before:break
 pack_to_skin={};pub={sid:{'items':[],'reward_groups':[],'packs':[],'activities':[],'activity_table_refs':[]} for sid in skinids}
 for iid,ss in item_to_skin.items():
  for sid in ss:
   r=itm.get(iid,{});pub[sid]['items'].append({'id':iid,'name':r.get('Name',''),'direct_skin_item':r.get('UseEffect')=='22','line':r.get('_line')})
 for rid,ss in reward_to_skin.items():
  for sid in ss:pub[sid]['reward_groups'].append(rid)
 packs=tables(s,'Pack__Pack')
 for r in packs:
  ss=set().union(*(reward_to_skin.get(v,set()) for v in nums(r.get('Content'))))
  if ss:
   pack_to_skin[r['ID']]=ss
   for sid in ss:pub[sid]['packs'].append({'id':r['ID'],'name':r.get('Name',''),'is_on':r.get('IsOn','1'),'line':r['_line']})
 chain_to_skin={}
 for r in tables(s,'Pack__ChainPack'):
  ss=set().union(*(pack_to_skin.get(v,set()) for v in nums(r.get('PackList'))))
  if ss:chain_to_skin[r['ID']]=ss
 # Keep named fields and capture notes from raw column 2, whose schema name is blank.
 raw=s.text('gdconfig/tsv/ActvOnline__ActvOnline.tsv');reader=csv.reader(io.StringIO(raw,newline=''),delimiter='\t');notes={r[0]:r[1] for r in reader if len(r)>1 and r[0].isdigit()}
 aos=tables(s,'ActvOnline__ActvOnline')
 for r in aos:
  ss=set().union(*(pack_to_skin.get(v,set()) for v in nums(r.get('ActivityBoundPacks'))))|chain_to_skin.get(r.get('ChainPackID'),set())
  for sid in ss:pub[sid]['activities'].append({'id':r['ID'],'name':r.get('ActvName',''),'notes':notes.get(r['ID'],''),'is_on':r.get('IsOn',''),'line':r['_line'],'via':'礼包/链式礼包'})
 # Additional actual activity table refs, not claimed to have been deployed.
 seen=set()
 for p in s.tree:
  if not(p.startswith('gdconfig/tsv/Actv') and p.endswith('.tsv')) or p.startswith('gdconfig/tsv/ActvOnline__'):continue
  n=p[len('gdconfig/tsv/'):-4]
  for r in tables(s,n):
   ss=set();fields=[]
   for k,v in r.items():
    if k.startswith('_'):continue
    values=nums(v)
    is_item=bool(re.search(r'Item|ChangeItem|Prize',k,re.I)) and not re.search(r'Num|Count|Type|Weight',k,re.I)
    is_reward='Reward' in k and not re.search(r'Num|Count|Type|Weight|Ratio',k,re.I)
    is_skin=k in ['HeroSkinID','SkinID','DressCfgID','HeroSkin','HeroSkinId']
    match=set().union(*((item_to_skin.get(v,set()) if is_item else reward_to_skin.get(v,set()) if is_reward else {v} if is_skin and v in skinids else set()) for v in values))
    if match:ss|=match;fields.append(k)
   for sid in ss:
    ref={'table':n,'id':r['ID'] if 'ID' in r else r['_id'],'line':r['_line'],'fields':fields,'notes':str(r.get('备注',r.get('活动名备注','')))[:120]}
    if (sid,n,r['_id']) not in seen:pub[sid]['activity_table_refs'].append(ref);seen.add((sid,n,r['_id']))
 return pub

def inspect(b):
 a=Audit(b);s=a.s;skinrows=tables(s,'Hero__HeroSkin');heroes={r['ID']:r for r in tables(s,'Hero__Hero')};inter=tables(s,'HeroClubInteract__HeroClubInteract');allitems=tables(s,'Item__Item');texts,langs=textmap(s);pub=references(s,skinrows,allitems);used_dks={};out=[]
 tools=s.text('client/Assets/GameMainLogicEditor/Build/AssetBundleCollect/Tools/Tools.cs');collect=s.text('client/Assets/GameMainLogicEditor/Build/AssetBundleCollect/AssetBundleCollect.cs');qterule=s.text('client/Assets/GameMainLogicEditor/Build/AssetBundleCollect/AssetBundleCollect.HeroClubQte.cs');rules={'videos': '("HeroClubVideo", "Assets/Res/Video/HeroClubVideo", "VideoClip")' in tools and 'CollectVideos(context)' in collect,'qte_audio':'"HeroClubQteAudio", AssetBundleCollect.HERO_CLUB_QTE_ROOT, "AudioClip"' in tools and 'CollectAudios(context)' in collect,'qte_json':'"HeroClubQteTimeline", AssetBundleCollect.HERO_CLUB_QTE_ROOT, "TextAsset"' in tools and 'CollectHeroClubQteTimelines(context)' in collect and 'CollectPerFileAuxiliaryAssets' in qterule,'masks':'("HeroClubImage", "Assets/Res/UI/Spirits/Club/images", "Texture2D")' in tools}
 def file(p):return {'path':p,'exists':p in s.tree,'blob':s.tree.get(p)}
 def dk(k):
  if not k:return None
  if k not in used_dks:used_dks[k]=a.checkdk(k)
  return used_dks[k]
 def qte(group,sid,layer):
  root='client/Assets/Res/Audio/HeroClubQte/'+sid+'/';p=root+f'RoleF{group}_{sid}_interact_{layer}_qte.json';res={'timeline':file(p),'movie':None,'localized_movies':{},'voices':[],'audio':[],'text_keys':[],'text_missing':{},'complete':False}
  if p not in s.tree:return res
  timeline=json.loads(s.text(p));movie='client/Assets/Res/Video/HeroClubVideo/'+timeline.get('video','');res['movie']=file(movie)
  for lang in ['en','ru','de','fr']:
   stem,ext=movie.rsplit('.',1);res['localized_movies'][lang]=file(stem+'_'+lang+'.'+ext)
  def visit(v):
   if isinstance(v,dict):
    for k,x in v.items():
     if isinstance(x,str):
      if k=='voice':
       for lang in LANGS:res['voices'].append(file(root+x.replace('{lang}',lang)))
      elif x.endswith(('.ogg','.wav','.mp3')) and not x.startswith('Assets/'):
       res['audio'].append(file(root+x))
      for key in re.findall(r'\b(?:Text|TXT)_\w+',x):res['text_keys'].append(key)
     else:visit(x)
   elif isinstance(v,list):
    for x in v:visit(x)
  visit(timeline);res['voices']=list({r['path']:r for r in res['voices']}.values());res['audio']=list({r['path']:r for r in res['audio']}.values());res['text_keys']=sorted(set(res['text_keys']))
  for key in res['text_keys']:
   missing=[l for l in langs if not texts.get(key,{}).get(l,'').strip()]
   if missing:res['text_missing'][key]=missing
  res['complete']=res['movie']['exists'] and all(v['exists'] for v in res['localized_movies'].values()) and bool(res['voices']) and all(v['exists'] for v in res['voices']+res['audio']) and not res['text_missing'] and rules['qte_audio'] and rules['qte_json'] and rules['videos'];return res
 for row in skinrows:
  sid=row['ID'];group=row['Group'];base=sid==group;dress='0' if base else sid;prefix=f'client/Assets/Res/Video/HeroClubVideo/RoleF{group}_{dress}_';basic={n:file(prefix+n+'_sbs.mp4') for n in BASIC};fallback={n:file(f'client/Assets/Res/Video/HeroClubVideo/RoleF{group}_0_{n}_sbs.mp4') for n in BASIC if not basic[n]['exists']};mask=file(f'client/Assets/Res/UI/Spirits/Club/images/mask/RoleF{group}_{dress}_mask.png');own=next((r for r in inter if r.get('HeroCfgID')==group and r.get('DressCfgID','0')==dress),None);basecfg=next((r for r in inter if r.get('HeroCfgID')==group and r.get('DressCfgID','0')=='0'),None);effective=own or basecfg;talkkeys=sorted({k for field,v in (effective or {}).items() if 'Talk' in field for k in re.findall(r'\b(?:Text|TXT)_\w+',v)});talkmissing={k:[l for l in langs if not texts.get(k,{}).get(l,'').strip()] for k in talkkeys};talkmissing={k:v for k,v in talkmissing.items() if v};cfgdk={field:dk(v) for field,v in row.items() if field.startswith('DK_Interact')};frame=cfgdk.get('DK_InteractBackground');sharedbackground=dk(row.get('DK_Background')) if not frame else None;layers={}
  for layer,caps in [('drink','Drink'),('whisper','Whisper'),('intimate','Intimate')]:
   video_dk=cfgdk.get('DK_Interact'+caps+'Video');video_path=next((v['path'] for v in (video_dk or {}).get('paths',[]) if '/iOS/' not in v['asset']),None);legacy=file(video_path or prefix+'interact_'+layer+'_sbs.mp4');locked=cfgdk.get('DK_Interact'+caps+'LockedFirstFrame');qq=qte(group,dress,layer) if layer!='drink' else None;layers[layer]={'video':legacy,'video_dk':row.get('DK_Interact'+caps+'Video'),'locked_dk':row.get('DK_Interact'+caps+'LockedFirstFrame'),'locked_ok':bool(locked and locked['ok']),'qte':qq}
  dkbad={k:v['issues'] for k,v in cfgdk.items() if not v['ok']};hcidks={k:dk(v) for k,v in (effective or {}).items() if k.endswith('IconDK') and v.startswith('DK_')};dkbad.update({k:v['issues'] for k,v in hcidks.items() if v and not v['ok']});basic_count=sum(v['exists'] for v in basic.values());layer_files=[v['video']['path'] for v in layers.values() if v['video']['exists']];qte_files=[p for p in s.tree if p.startswith('client/Assets/Res/Audio/HeroClubQte/'+dress+'/') and not p.endswith('.meta')];art_count=sum(bool(v and v.get('ok')) for v in cfgdk.values());specific=basic_count+len(layer_files)+len(qte_files)+art_count
  missing=[]
  if basic_count<9:missing.append('专用基础动作缺'+str(9-basic_count)+'/9：'+','.join(n for n,v in basic.items() if not v['exists']))
  if not mask['exists']:missing.append('专用触摸遮罩无（可回退原皮）')
  if not layers['drink']['video']['exists']:missing.append('第1层共饮视频无')
  if not layers['drink']['locked_ok']:missing.append('第1层未解锁首帧无/未注册')
  if not layers['whisper']['qte']['complete']:missing.append('第2层未达QTE五语/语音满配'+('（已有旧版耳语视频）' if layers['whisper']['video']['exists'] else ''))
  if not layers['whisper']['locked_ok']:missing.append('第2层未解锁首帧无/未注册')
  if not frame or not frame['ok']:missing.append('互动镂空边框无/未注册'+('（有旧背景图）' if sharedbackground and sharedbackground['ok'] else ''))
  if not effective:missing.append('该英雄没有可用互动配置行')
  if not effective or not talkkeys or talkmissing:missing.append('对白配置/16语不齐')
  if dkbad:missing.append('DK异常：'+','.join(dkbad))
  complete=(specific>0 and not missing and all(rules.values()))
  status='none' if specific==0 else 'full' if complete else 'partial'
  # Existing behavior readiness is separate from strict Amina parity.
  direct_refs=pub[sid];note=str(row.get('备注',''))+' '+row['Name'];recent=['黑五'] if re.search('黑五|黑金',note) else []
  if sid=='102004':recent.append('黑五钓鱼11-25')
  if '圣诞' in note:recent.append('圣诞字样（年份待核）')
  hero=heroes.get(group,{});hero_name=hero.get('Name',group);hero_name=texts.get(hero_name,{}).get('cn') or hero_name
  out.append({'id':sid,'group':group,'hero':hero_name,'name':row['Name'],'is_base':base,'quality': '原皮' if base else row.get('CollectTxt','早期皮肤·品质未标'),'variant_tag':'黑金染色' if '黑金' in note and row.get('CollectTxt')!='黑金' else '', 'skin_row':row,'line':row['_line'],'status':status,'missing':missing,'basic':basic,'basic_count':basic_count,'fallback':fallback,'mask':mask,'layers':layers,'frame_ok':bool(frame and frame['ok']),'frame_dk':row.get('DK_InteractBackground'),'old_background':row.get('DK_Background'),'own_interact':own,'effective_interact':effective,'talk_keys':talkkeys,'talk_missing':talkmissing,'club_dk_checks':cfgdk,'interact_icon_dks':hcidks,'dk_issues':dkbad,'dedicated_resource_count':specific,'publication_refs':direct_refs,'recent_tags':recent,'pack_rules':rules,'legacy_whisper_available':layers['whisper']['video']['exists'],'third_layer_qte':bool(layers['intimate']['qte']['timeline']['exists'])})
 result={'branch':b,'sha':s.sha,'rules':rules,'skins':out,'used_dks':used_dks,'counts_all':dict(collections.Counter(r['status'] for r in out)),'counts_outfits':dict(collections.Counter(r['status'] for r in out if not r['is_base'])),'counts_base':dict(collections.Counter(r['status'] for r in out if r['is_base']))}
 (ROOT/('scan_'+b+'.json')).write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(b,'counts',result['counts_all'],'outfits',result['counts_outfits'],'rules',rules,'DK',len(used_dks),flush=True);print('FULL',[r['id'] for r in out if r['status']=='full'],flush=True);s.close()
if __name__=='__main__':
 for b in ['df','audit']:inspect(b)
