"""数值摸底的可复查断言：真实源、金额、分母、模型、兑换对账与交付物。"""
import hashlib,json,math,re
from research import ROOT,save
from calculate import J

checks=[]
def check(name,ok,detail=None):
    checks.append({'name':name,'passed':bool(ok),'detail':detail})
def near(a,b):return abs(a-b)<0.00001
m=json.loads((ROOT/'evidence/model.json').read_text(encoding='utf-8'))
man=json.loads((ROOT/'evidence/source_manifest.json').read_text(encoding='utf-8'))
for f in man['files']:check('source sha '+f['local'],hashlib.sha256((ROOT/f['local']).read_bytes()).hexdigest()==f['sha256'])
for name in ['flow','daily_retention','player_model','base','r_base','exchange_items','time_bounds','event_retention','random_bait']:
    j=json.loads((ROOT/'evidence'/(name+'.json')).read_text(encoding='utf-8'))
    sql=(ROOT/'sql'/(name+'.sql')).read_text(encoding='utf-8')
    check('SQL audit '+name,hashlib.sha256(sql.encode()).hexdigest()==j['audit']['sql_sha256'] and j['row_count']==len(j['data']) and j['row_count']<20000)
check('64 fish / source exact',len(m['fish'])==64 and not m['fish_comparison_errors'])
check('16 pool / source exact',len(m['pool_model'])==16 and not m['drop_comparison_errors'] and not m['level_comparison_errors'])
check('rod5 benefits exact',len(m['rods'])==6 and all(x['matches'] for x in m['rods']))
check('12 order rules source exact',len(m['orders'])==12 and all(x['matches_p2'] for x in m['orders']))
check('20 exchange price limit exact',len(m['exchange'])==20 and all(x['price_limit_equal'] for x in m['exchange']))
check('exchange reward identities unique',len(set(x['p2_item'] for x in m['exchange']))==20)
check('BP',m['bp']['threshold']==2000 and m['bp']['free']['9201070']==50 and m['bp']['paid']['9201070']==275 and m['bp']['task_daily_xp']==650)
check('exchange full budget',sum(x['x3_price']*x['x3_limit'] for x in m['exchange'])==1138340)
for p in ['春节','深海']:
    sku=J('reused_sku');rows=[x for x in sku if x['p']==p and x['r']=='ALL'];total=next(x for x in rows if x['tpl']=='ALL')
    parts=[x for x in rows if x['tpl'].isdigit()]
    check(p+' 23SKU income sum',len(parts)==23 and near(sum(x['rev'] for x in parts),total['rev']))
    b=next(x for x in J('base') if x['p']==p and x['scope']=='全观察部署服' and x['family']=='ALL')
    check(p+' reused vs fresh income',near(total['rev'],b['fishing_revenue']) and total['buyers']==b['fishing_buyers'])
    check(p+' R payer denominator sum',sum(x['all_game_payers'] for x in J('r_base') if x['p']==p)==b['buyers'])
    pm=next(x for x in J('player_model') if x['p']==p and x['r']=='ALL')
    check(p+' retention bait sum',sum(x['bait'] for x in J('event_retention') if x['p']==p)==pm['bait'])
    im={str(x['p2_item']):x for x in m['exchange']}
    ex=J('exchange_items');gain=[x for x in ex if x['p']==p and x['change_type']=='1']
    inferred=sum(x['qty']/im[x['asset_id']]['p2_quantity']*im[x['asset_id']]['p2_price'] for x in gain)
    actual=sum(x['qty'] for x in ex if x['p']==p and x['change_type']=='2' and x['asset_id']=='11112840')
    check(p+' exchange gain->coin exact',inferred==actual,{'inferred':inferred,'actual':actual})
    for tpl in ['2013450072','2013450073','2013450074']:
        buckets=[x for x in J('random_bait') if x['p']==p and x['tpl']==tpl]
        f=[x for x in J('flow') if x['p']==p and x['asset_id']=='11112833' and x['change_type']=='1' and x['reason_id'] in ['iap_pack','inner_iap_pack'] and x['reason_sub_id'].split('_')[0]==tpl]
        check(p+' random histogram '+tpl,sum(x['qty'] for x in buckets)==sum(x['qty'] for x in f) and sum(x['events'] for x in buckets)==sum(x['events'] for x in f))
sections=json.loads((ROOT/'evidence/report_sections.json').read_text(encoding='utf-8'))
for s in sections:
    for i,b in enumerate(s['blocks']):
        if b['type']!='table':continue
        check(s['key']+' table '+str(i)+' row widths',all(len(row)==len(b['headers']) for row in b['rows']))
        heads=' '.join(map(str,b['headers']))
        if '收入' in heads or 'ARPPU' in heads:
            check(s['key']+' table '+str(i)+' metric trio',all(x in heads for x in ['付费玩家付费率','ARPU','ARPPU']) and '分母' in b['note'])
htmlfile=ROOT/'钓鱼数值摸底报告_单文件_20261105.html';text=htmlfile.read_text(encoding='utf-8')
check('self contained assets',not re.search(r'<(?:img|script|link|video|source)\b',text,re.I))
check('no external font/css',not re.search(r'url\s*\(\s*["\']?(?:https?:|file:|[A-Z]:)',text,re.I))
check('3 charts preceded by conclusions',text.count('class="chart"')==text.count('class="vc"')==3)
for n in ['口径统一.md','_目录说明.md','_决策记录_按模块.md','_换皮清单.md','钓鱼数值摸底报告_20261105.md']:
    check('delivery exists '+n,(ROOT/n).stat().st_size>100)
result={'passed':all(x['passed'] for x in checks),'checks':checks,'html_sha256':hashlib.sha256(htmlfile.read_bytes()).hexdigest()}
save(ROOT/'evidence/verification.json',result)
print('checks',len(checks),'passed',sum(x['passed'] for x in checks),'failed',[x for x in checks if not x['passed']])
raise SystemExit(0 if result['passed'] else 1)
