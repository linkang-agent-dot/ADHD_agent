"""Resolve list-alignment conflicts by semantic Unity keys, preserving both deltas."""
from pathlib import Path
import copy,hashlib,json,os,re,subprocess,sys,yaml
sys.path.insert(0,r'C:\ADHD_agent\KB\方法论\tools')
from x3_restore_inflight import Reader
O=Path(__file__).parent;WT=Path(r'D:\X3Worktrees\main-upgrade-df-20261105-1358');B=Path(r'D:\X3MainInflightBackup_01a1a18e_20261105_1221\files');I=json.loads((O/'W_H_T_inventory.json').read_text(encoding='utf-8'));X=json.loads((O/'W_other_intents.json').read_text(encoding='utf-8'));out=Path(X['overlay_root']);R=Reader(['git','-C',str(WT)],os.environ.copy());missing=object();decisions=[];pending=[]
def parse(b):
 s=(b or b'').decode('utf-8-sig');return yaml.safe_load(re.sub(r'^%.*\n|^--- !u!.*\n','',s,flags=re.M))
def fixdict(v):
 if isinstance(v,dict):
  if set(v)=={'keys','values'} and isinstance(v['keys'],list) and isinstance(v['values'],list):
   assert len(v['keys'])==len(v['values']) and len(set(v['keys']))==len(v['keys']);return {'__parallel_dict__':dict(zip(v['keys'],map(fixdict,v['values'])))}
  return {k:fixdict(x) for k,x in v.items()}
 if isinstance(v,list):return list(map(fixdict,v))
 return v
def unfix(v):
 if isinstance(v,dict):
  if set(v)=={'__parallel_dict__'}:d=v['__parallel_dict__'];return {'keys':list(d),'values':[unfix(x) for x in d.values()]}
  return {k:unfix(x) for k,x in v.items()}
 if isinstance(v,list):return list(map(unfix,v))
 return v
def merge(h,w,t,ctx,p):
 if w==h:return t
 if t==h or w==t:return w
 if h is missing or h is None:
  if isinstance(w,dict) and isinstance(t,dict):h={}
  elif isinstance(w,list) and isinstance(t,list):h=[]
 if all(isinstance(v,dict) for v in (h,w,t)):
  result={}
  for k in dict.fromkeys([*t,*w,*h]):
   v=merge(h.get(k,missing),w.get(k,missing),t.get(k,missing),ctx+'/'+str(k),p)
   if v is not missing:result[k]=v
  return result
 if p.endswith('NameplateAtlas.spriteatlas') and ctx.endswith('/packedSpriteRenderDataKeys'):
  decisions.append({'path':p,'field':ctx,'decision':'retain formal generated atlas cache; source packables merged by GUID separately'});return t
 if all(isinstance(v,list) for v in (h,w,t)):
  # Platform order, DK entry order, or atlas packable order is not identity.
  for key in ('key','buildTarget','m_BuildTarget','guid'):
   if all(all(isinstance(x,dict) and key in x for x in v) and len({str(x[key]) for x in v})==len(v) for v in (h,w,t)):
    ds=[{str(x[key]):x for x in v} for v in (h,w,t)];d=merge(*ds,ctx+'[@'+key+']',p);return list(d.values())
  if all(all(isinstance(x,(str,int,float)) for x in v) for v in (h,w,t)):
   # Set-valued Unity ID lists only; reject geometry/value arrays.
   if ctx.endswith(('m_PackedSpriteNamesToIndex','m_Packables')):
    return list(dict.fromkeys([x for x in t if x not in h or x in w]+[x for x in w if x not in h or x in t]))
 if p.endswith('Display_Role.asset') and ctx.endswith('/desc'):
  decisions.append({'path':p,'field':ctx,'W':w,'T':t,'decision':'same GUID/type/key; retain formal description only'});return t
 if p.endswith('Path_Item.asset') and ctx.endswith('/objPath') and isinstance(t,str) and '/ItemIcons/New/' in t:
  assert R.get('HEAD:client/'+t) is not None,t
  decisions.append({'path':p,'field':ctx,'W':w,'T':t,'decision':'formal moved resource path exists; same GUID alias recorded separately'});return t
 # Scalar import preferences retain W per approved in-flight priority, while
 # directory GUID belongs to formal T; DK business identity is never guessed.
 if p.endswith('.meta') and not isinstance(w,(list,dict)) and not isinstance(t,(list,dict)):
  chosen=t
  decisions.append({'path':p,'field':ctx,'H':None if h is missing else h,'W':None if w is missing else w,'T':None if t is missing else t,'decision':'16:0x scope: conflicting W preference protected in patch only; retain formal T field'})
  return chosen
 pending.append({'path':p,'field':ctx,'H':str(h)[:300],'W':str(w)[:300],'T':str(t)[:300]});return t
for row in X['rows']:
 p=row['path']
 if p not in X['conflicts']:continue
 h=R.get(I['H']+':'+p);t=R.get('HEAD:'+p);w=(B/p).read_bytes()
 if p.endswith('.spriteatlas') and t is None:
  assert p.endswith(('AltasHeroUpRoute_New.spriteatlas','AtlasItmeIcons_New.spriteatlas')),p
  row.pop('candidate_sha256',None);row.update(disposition='formal_atlas_autopaging_deletion_retained_W_old_generated_atlas_patch_only',reason='6e7d6df399b0825e773acd594b12c15266b5fd90 removed historical split pages');continue
 if p.endswith('.meta') and t is None and '/FishingGame/' in p:
  row.pop('candidate_sha256',None);row.pop('extra_asset',None);row.update(disposition='patch_only_W_modify_vs_formal_T_deletion_1600_scope',reason='leader16:0x: conflicting W no longer activated');continue
 if p.endswith(('.asset','.meta','.spriteatlas')):
  parsed=[fixdict(parse(b)) for b in (h,w,t)];before=len(pending);value=merge(*parsed,'',p)
  if len(pending)!=before:continue
  value=unfix(value)
  if value==parse(t):data=t
  else:
   head=''.join(line+'\n' for line in (t or w).decode('utf-8-sig').splitlines() if line.startswith(('%','--- !u!')))
   data=(head+yaml.safe_dump(value,allow_unicode=True,sort_keys=False,width=4096)).encode()
   assert parse(data)==value
  d=out/p;d.parent.mkdir(parents=True,exist_ok=True);d.write_bytes(data);row.update(disposition='semantic_unity_threeway_by_DK_platform_GUID',candidate_sha256=hashlib.sha256(data).hexdigest())
 elif p.endswith('tableResInfo.txt'):
  hl,wl,tl=[(v or b'').decode('utf-8-sig').splitlines() for v in (h,w,t)];add=[v for v in wl if v not in hl and v not in tl];result=tl+add;data=('\n'.join(result)+'\n').encode();(out/p).write_bytes(data);row.update(disposition='tableResInfo_target_and_W_added_lines_union',candidate_sha256=hashlib.sha256(data).hexdigest(),W_new_lines=add)
 elif p=='.agents/skills/query-config-table/KNOWLEDGE.md':
  text=(out/p).read_text(encoding='utf-8');pattern=r'^<<<<<<<[^\n]*\n(.*?)^=======\n(.*?)^>>>>>>>[^\n]*(?:\n|$)';text,n=re.subn(pattern,lambda m:m[1]+m[2],text,flags=re.M|re.S);assert n in (0,1) and '<<<<<<<' not in text and all(s in text for s in ('FurnitureMeta','GMRouteTroopCount'));data=text.encode();(out/p).write_bytes(data);row.update(disposition='preserve_both_independent_KB_notes',candidate_sha256=hashlib.sha256(data).hexdigest())
 else:pending.append({'path':p,'reason':'auxiliary text needs manual conflict review'})
by_path={r['path']:r for r in X['rows']};extra=[];guid_remap={};alias_results=[]
for alias in json.loads((O/'W_resource_aliases_in_T.json').read_text(encoding='utf-8')):
 p,q=alias['W_meta'],alias['formal_T_meta']
 # T has the canonical GUID. W renamed this formal-path GUID to make room for
 # a copied old-path asset. Removing that copy makes W's duplicate repair
 # unnecessary; preserve its importer preferences and remap its references.
 tb=R.get('HEAD:'+q);canonical=parse(tb)['guid'];assert canonical==alias['guid']
 value=parse((out/q).read_bytes()) if q in by_path and by_path[q].get('candidate_sha256') else parse(tb)
 old_guid=parse((B/q).read_bytes())['guid'] if (B/q).is_file() else value['guid'];value['guid']=canonical
 if old_guid!=canonical:guid_remap[old_guid]=canonical
 data=tb if value==parse(tb) else yaml.safe_dump(value,allow_unicode=True,sort_keys=False,width=4096).encode();assert parse(data)==value
 dest=out/q;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(data)
 if q in by_path:by_path[q].update(disposition='formal_canonical_GUID_plus_W_importer_preferences',candidate_sha256=hashlib.sha256(data).hexdigest())
 else:extra.append({'path':q,'candidate_sha256':hashlib.sha256(data).hexdigest(),'from_W_meta':p})
 alias_results.append({'old_alias':p,'formal_meta':q,'canonical_GUID':canonical,'obsolete_W_duplicate_repair_GUID':old_guid,'formal_after_GUID':parse(data)['guid']})
 for old in (p,p[:-5]):
  if old in by_path:
   by_path[old].pop('candidate_sha256',None);by_path[old].update(disposition='same_GUID_relocated_formal_asset_no_duplicate_old_path',formal_T_path=q if old==p else q[:-5],reason='same content for ten assets; Glow_6009 material preserves formal shader GUID95cd72a214e656f2a39b5f8fdc74c5bb; importer W deltas replayed at formal path')
rewritten=[]
for row in [r for r in X['rows'] if r.get('candidate_sha256')]+extra:
 p=row['path'];dest=out/p;raw=dest.read_bytes()
 if Path(p).suffix.lower() not in ('.meta','.asset','.mat','.prefab','.spriteatlas','.txt','.json'):continue
 before=raw
 for old,new in guid_remap.items():raw=raw.replace(('guid: '+old).encode(),('guid: '+new).encode())
 if raw!=before:dest.write_bytes(raw);row['candidate_sha256']=hashlib.sha256(raw).hexdigest();rewritten.append(p)
X['extra_mapped_overlays']=extra;X['canonical_GUID_remap']=guid_remap;X['canonical_alias_results']=alias_results;X['GUID_reference_rewritten_paths']=rewritten
R.close();X['conflicts']=sorted({v['path'] for v in pending});X['semantic_pending']=pending;X['semantic_decisions']=decisions;(O/'W_other_intents_resolved.json').write_text(json.dumps(X,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'pending':pending,'scalar_decisions':len(decisions),'mapped_meta_overlays':len(extra)},ensure_ascii=False)[:6500])
