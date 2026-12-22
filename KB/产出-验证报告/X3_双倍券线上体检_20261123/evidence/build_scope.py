from common import *
import re,csv,io,collections,base64,urllib.parse
# Only complete leaf slices; capped parents never contribute.
receipts=json.loads((ROOT/'loki_receipts.json').read_text(encoding='utf-8'));logs=[]
for r in receipts:
 if r['complete']:
  for line in (ROOT/(r['name']+'.jsonl')).read_text(encoding='utf-8').splitlines():logs.append(json.loads(line))
unique={ (x['timestamp'],json.dumps(x['labels'],sort_keys=True),x['line']):x for x in logs};logs=list(unique.values());save('loki_all_complete',logs)
ps=[];states=collections.Counter()
for x in logs:
 l=x['line']
 if 'PrepareGiftCouponReq:' in l:
  req=json.loads(l.split('PrepareGiftCouponReq:',1)[1]);uid=re.search(r'ServerPlayer\[(\d+)\]',l).group(1);t=datetime.datetime.fromisoformat(x['timestamp'].replace('Z','+00:00')).astimezone(datetime.timezone(datetime.timedelta(hours=8)))
  ps.append({'server_id':x['labels'].get('serverid'),'user_id':uid,'created_at':t.isoformat(timespec='milliseconds'),'day':t.date().isoformat(),**req})
 else:states['cancel_req' if 'CancelGiftCouponReq' in l else 'settled' if 'GiftCouponPack settled' in l else l.strip()[:130]]+=1
save('prepare_events',ps);save('coupon_state_log_categories',states)
print('Prepare',len(ps),'users',len({(p['server_id'],p['user_id']) for p in ps}),'states',states.most_common(8))
for day in ['2026-11-21','2026-11-22','2026-11-23']:
 p=[x for x in ps if x['day']==day];print(day,len(p),len({(x['server_id'],x['user_id']) for x in p}))
# Parse logical TSV header records, then physical data lines.
def table(name,key):
 s=(ROOT/'source/gdconfig/tsv'/(name+'.tsv')).read_text(encoding='utf-8-sig');reader=csv.reader(io.StringIO(s),delimiter='\t');head=None
 for r in reader:
  if key in r:head=r;break
 return {r[0]:dict(zip(head,r)) for r in reader if r and r[0].isdigit()}
rules=table('ActvGiftCouponPack__ActvGiftCouponPack','OriginalPackID');packs=table('Pack__Pack','PackType');prices=table('Pack__PackPrice','Dollar')
assert set(rules)=={str(x) for x in range(3740001,3740020)}
scope=[{'packID':k,'original':v['OriginalPackID'],'ActivityID':v['ActivityID'],'CouponItemID':v['CouponItemID'],'core':v['CoreItemIDs'],'price_usd':float(prices[packs[k]['Price']]['Dollar'])/100,'price_gold':int(round(float(prices[packs[k]['Price']]['Dollar']))),'reward':packs[k]['Content'],'original_reward':packs[v['OriginalPackID']]['Content']} for k,v in rules.items()];save('scope',scope)
orders=json.loads((ROOT/'coupon_orders_detail.json').read_text(encoding='utf-8'))['rows'];orders=[o for o in orders if o['pay_status']==1 and o['actual_charge']>0]
bought={(o['created_at'][:10],o['server_id'],o['user_id']) for o in orders};groups=collections.defaultdict(list)
for p in ps:groups[(p['day'],p['server_id'],p['user_id'])].append(p)
retry=[];byprice={s['packID']:s['price_gold'] for s in scope}
for key,p in groups.items():
 if len(p)>=2 and key not in bought:
  first=min(p,key=lambda x:x['created_at']);retry.append({'day':key[0],'server_id':key[1],'user_id':key[2],'prepare_count':len(p),'first_at':first['created_at'],'pack_id':first['giftCfgID'],'price_gold':byprice[str(first['giftCfgID'])]})
save('retry_no_order_candidates',retry);print('retry/day no orders',len(retry),'unique users',len({(p['server_id'],p['user_id']) for p in retry}));print('scope',scope[:3])
# Fetch exact immutable reward config, independent known MR statuses.
m=runpy.run_path(r'C:\ADHD_agent\KB\产出-数值设计\X3_11月黑五节日\11-19合集_master_20261119\mr_preflight.py')['api_module']();api=m.API+'/projects/2859';sha=json.loads((ROOT/'source_versions.json').read_text(encoding='utf-8'))['master'];path='gdconfig/tsv/Reward__Reward.tsv'
d=m._req('GET',api+'/repository/files/'+urllib.parse.quote(path,safe='')+'?ref='+sha);(ROOT/'source'/path).write_bytes(base64.b64decode(d['content']))
for iid in [6059,6061]:save('MR'+str(iid),m._req('GET',api+'/merge_requests/'+str(iid)))
save('mrs_4075',m._req('GET',api+'/merge_requests?scope=all&state=all&search=4075&per_page=30'))
