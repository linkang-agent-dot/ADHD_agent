"""Fresh same-server/window pass vs manuals comparison, read-only production BI."""
import concurrent.futures
import datetime as dt
import json
from collections import defaultdict
from pathlib import Path
from monitor import CFG,query,quote,PRODUCTS,TZ,save

ROOT=Path(__file__).resolve().parent

def main():
    now=dt.datetime.now(TZ)
    out=ROOT/('通行证付费对比_'+now.strftime('%Y%m%d_%H%M%S'));out.mkdir()
    start='2026-10-29 07:00:00'
    def scope(a,b,e):
        return f"{a}.partition_date BETWEEN '{b[:10]}' AND '{e[:10]}' AND {a}.created_at>=TIMESTAMP '{b}' AND {a}.created_at<TIMESTAMP '{e}' AND {a}.server_id IN ({quote(CFG['servers'])}) AND {a}.user_id NOT IN ({quote(CFG['excluded_uids'])})"
    wm=query('watermarks',' UNION ALL '.join(f"SELECT '{name}' source,CAST(max(o.created_at) AS varchar) latest FROM v1090.ods_user_{name} o WHERE "+scope('o',now.strftime('%Y-%m-%d 00:00:00'),now.strftime('%Y-%m-%d %H:%M:%S')) for name in ['order','login']),out)
    assert len(wm)==2 and all(x['latest'] for x in wm)
    cutoff=min([now.replace(minute=0,second=0,microsecond=0)]+[dt.datetime.fromisoformat(x['latest']).replace(tzinfo=TZ,minute=0,second=0,microsecond=0)+dt.timedelta(hours=1) for x in wm])
    end=cutoff.strftime('%Y-%m-%d %H:%M:%S');hour=cutoff.hour
    windows=[('累计',start,end),('昨日18时累计',start,'2026-10-30 18:00:00'),('10月30日完整日','2026-10-30 00:00:00','2026-10-31 00:00:00'),('今天同小时','2026-10-31 00:00:00',end),('昨天同小时','2026-10-30 00:00:00',f'2026-10-30 {hour:02d}:00:00')]
    assert end>'2026-10-31 00:00:00'
    win=','.join(f"('{name}',TIMESTAMP '{b}',TIMESTAMP '{e}')" for name,b,e in windows)
    mapping=[]
    for product,skus in PRODUCTS.items():
        family='联盟总动员通行证合计' if product in ['远航通行证','船长通行证','船长升级'] else product
        mapping.extend((s,product,family) for s in skus)
    mp=','.join(f"('{s}','{p}','{f}')" for s,p,f in mapping)
    base=f"WITH windows(window_name,begin_at,end_at) AS (VALUES {win}),mapping(iap_id,sku_name,family) AS (VALUES {mp}),o AS (SELECT a.user_id,a.order_id,a.iap_id,a.created_at,CAST(a.pay_price AS double) usd FROM v1090.ods_user_order a WHERE {scope('a',start,end)} AND a.pay_status=1 AND a.actual_charge>0),e AS (SELECT w.window_name,o.user_id,o.order_id,o.iap_id,o.usd,coalesce(m.family,'其他商品') family,m.sku_name FROM o JOIN windows w ON o.created_at>=w.begin_at AND o.created_at<w.end_at LEFT JOIN mapping m ON m.iap_id=o.iap_id)"
    queries={
        'family_uid':base+" SELECT window_name,IF(grouping(family)=1,'全游戏',family) family,user_id,count(*) rows,count(DISTINCT order_id) orders,sum(usd) usd FROM e GROUP BY GROUPING SETS ((window_name,family,user_id),(window_name,user_id))",
        'sku_uid':base+" SELECT window_name,sku_name,user_id,count(*) rows,count(DISTINCT order_id) orders,sum(usd) usd FROM e WHERE sku_name IS NOT NULL GROUP BY 1,2,3",
        'active':f"WITH windows(window_name,begin_at,end_at) AS (VALUES {win}) SELECT w.window_name,count(DISTINCT a.user_id) active FROM v1090.ods_user_login a JOIN windows w ON a.created_at>=w.begin_at AND a.created_at<w.end_at WHERE {scope('a',start,end)} GROUP BY 1"
    }
    data={}
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        fs={pool.submit(query,n,q,out):n for n,q in queries.items()}
        for f in concurrent.futures.as_completed(fs):
            data[fs[f]]=f.result();print(json.dumps({'query':fs[f],'rows':len(data[fs[f]])},ensure_ascii=False),flush=True)
    active={x['window_name']:x['active'] for x in data['active']}
    grouped=defaultdict(list)
    assert all(x['rows']==x['orders'] for x in data['family_uid']+data['sku_uid'])
    for x in data['family_uid']:grouped[(x['window_name'],x['family'])].append(x)
    results=[]
    for name,b,e in windows:
        allrows=grouped[(name,'全游戏')];payers=len(allrows);assert payers>0
        allusd=sum(x['usd'] for x in allrows);allorders=sum(x['orders'] for x in allrows)
        for fam in ['联盟总动员通行证合计','英雄手册','船只手册','海妖手册','全游戏']:
            rs=grouped.get((name,fam),[]);usd=sum(x['usd'] for x in rs);buyers=len(rs)
            results.append({'window':name,'family':fam,'begin':b,'end_exclusive':e,'buyers':buyers,'orders':sum(x['orders'] for x in rs),'usd':round(usd,2),'payer_denominator':payers,'active_denominator':active[name],'payer_purchase_pct':buyers/payers*100,'active_purchase_pct':buyers/active[name]*100,'arpu_per_all_payer':usd/payers,'arppu':usd/buyers if buyers else None,'repeat_buyers':sum(x['orders']>1 for x in rs),'max_buyer_usd':max((x['usd'] for x in rs),default=0)})
        parts=[x for (w,f),xs in grouped.items() if w==name and f!='全游戏' for x in xs]
        assert abs(sum(x['usd'] for x in parts)-allusd)<0.001
        assert sum(x['orders'] for x in parts)==allorders
    skus=[]
    for product in PRODUCTS:
        z=[x for x in data['sku_uid'] if x['window_name']=='累计' and x['sku_name']==product]
        skus.append({'product':product,'buyers':len(z),'orders':sum(x['orders'] for x in z),'usd':round(sum(x['usd'] for x in z),2)})
    reguid={x['user_id'] for x in data['family_uid'] if x['window_name']=='累计' and x['family']=='联盟总动员通行证合计'}
    skureg=[x for x in data['sku_uid'] if x['window_name']=='累计' and x['sku_name'] in ['远航通行证','船长通行证','船长升级']]
    assert reguid=={x['user_id'] for x in skureg}
    assert abs(sum(x['usd'] for x in skureg)-next(x['usd'] for x in results if x['window']=='累计' and x['family']=='联盟总动员通行证合计'))<0.001
    method={'cutoff_exclusive':end,'collected_at':now.isoformat(),'servers':CFG['servers'],'scope':'108服整体，不拆灰度/故障；累计统一10/29 07起，与持续监控一致；前一轮分组起窗1.45%不可直接相减','products':PRODUCTS,'payment':'pay_status=1 and actual_charge>0; USD pay_price; exclude2105947; buyer UID unique within family','denominators':'付费玩家购买率=家族买家/同窗任意付费玩家；ARPU=家族收入/同窗任意付费玩家；ARPPU=家族收入/家族买家；活跃率=家族买家/同窗登录UID','limits':'手册开放门槛/已购不可复购与远航不同；分母非精确可购买资格或曝光人数，不能当随机实验或首发同期对照','versions':'SKU family mapping uses pinnedmaster18709a4 Pack verified in previous comparison; no SKU prefix inference'}
    save(out/'comparison.json',{'method':method,'windows':results,'skus':skus,'verification':['all source rows<50000','raw order rows equal distinctorder count per UID','family amounts and orders sum to allgame','regatta family unique buyers match SKU union','regatta amount matches independent SKU aggregation']})
    make_report(out,method,results,skus)
    print(json.dumps({'report':str(out/'通行证付费对比.md'),'cutoff':end,'current':[x for x in results if x['window']=='累计'],'skus':skus},ensure_ascii=False,indent=2))

def make_report(out,method,rows,skus):
    current=[x for x in rows if x['window']=='累计'];reg=next(x for x in current if x['family']=='联盟总动员通行证合计');hero=next(x for x in current if x['family']=='英雄手册');prev=next(x for x in rows if x['window']=='昨日18时累计' and x['family']==reg['family'])
    lines=['# 联盟总动员通行证与养成手册付费对比','',f"截至北京时间{method['cutoff_exclusive']}（不含）；108服，累计统一从10/29 07:00起。远航合计{reg['buyers']}人、${reg['usd']:.2f}；付费玩家购买率{reg['payer_purchase_pct']:.2f}%，英雄手册{hero['payer_purchase_pct']:.2f}%。这反映当前同窗购买渗透，不代表同等开放/可购资格。",'',f"分母：同窗任意付费玩家{reg['payer_denominator']}人，登录玩家{reg['active_denominator']}人。付费玩家购买率=产品买家/任意付费玩家；ARPU=产品收入/任意付费玩家；ARPPU=产品收入/产品买家。各家族按UID独立去重，跨产品买家可能重叠。",'', '|产品|买家|订单|付费玩家购买率|活跃购买率|收入USD|付费玩家ARPU|ARPPU|','|---|---:|---:|---:|---:|---:|---:|---:|']
    for x in current:
        if x['family']=='全游戏':continue
        lines.append(f"|{x['family']}|{x['buyers']}|{x['orders']}|{x['payer_purchase_pct']:.2f}%|{x['active_purchase_pct']:.3f}%|{x['usd']:.2f}|{x['arpu_per_all_payer']:.3f}|{x['arppu']:.2f}|")
    lines+=['','## 远航两档及升级','',f"同上108服、10/29 07:00至{method['cutoff_exclusive']}；付费玩家购买率和ARPU分母均为同窗任意付费玩家{reg['payer_denominator']}人，ARPPU分母为各SKU买家。下列SKU行买家不可直接求和当合计，家族另取UID并集。",'', '|产品|买家|订单|付费玩家购买率|收入USD|付费玩家ARPU|ARPPU|','|---|---:|---:|---:|---:|---:|---:|']
    for x in skus[:3]:
        rate=x['buyers']/reg['payer_denominator']*100
        arpu=x['usd']/reg['payer_denominator']
        arppu=f"{x['usd']/x['buyers']:.2f}" if x['buyers'] else '—'
        lines.append(f"|{x['product']}|{x['buyers']}|{x['orders']}|{rate:.2f}%|{x['usd']:.2f}|{arpu:.3f}|{arppu}|")
    lines+=['','## 与昨天累计快照及每日变化','',f"同口径重算10/30 18:00累计：远航{prev['buyers']}人、${prev['usd']:.2f}、付费玩家购买率{prev['payer_purchase_pct']:.2f}%；当前增加{reg['buyers']-prev['buyers']}名累计买家、${reg['usd']-prev['usd']:.2f}。前轮报告1.45%按灰度/正式分别起窗，分母不同，不拿来直接计算百分点变化。",'', '|窗口|产品|买家|订单|收入USD|任意付费分母|付费玩家购买率|付费玩家ARPU|ARPPU|','|---|---|---:|---:|---:|---:|---:|---:|---:|']
    for x in rows:
        if x['window'] not in ['10月30日完整日','今天同小时','昨天同小时'] or x['family']=='全游戏':continue
        lines.append(f"|{x['window']}|{x['family']}|{x['buyers']}|{x['orders']}|{x['usd']:.2f}|{x['payer_denominator']}|{x['payer_purchase_pct']:.2f}%|{x['arpu_per_all_payer']:.3f}|{x['arppu']:.2f}|" if x['arppu'] is not None else f"|{x['window']}|{x['family']}|0|0|0|{x['payer_denominator']}|0%|0|—|")
    lines+=['','每日分母=该窗口任意游戏付费UID，不能把半天总金额直接与完整日比；今天/昨天同小时截止相同，北京时间；正式服昨天08:00开始、故障47服更晚恢复，曝光机会不同。','', '## 来源与限制','', '历史：手册付费率对照_20261030_181846及持续监控PRODUCTS；配置：master18709a4的Pack SKU映射；数仓：本目录watermarks/family_uid/sku_uid/active各JSON，均保留SQL/queried_at。订单有效状态与币种已按业务口径核实。','', '手册为长期养成货架，已购或未达门槛玩家未必可再次购买；远航尚在首期开启阶段，因此同窗付费渗透是货架对照，不能直接归因定价/奖励好坏。已按用户要求全108服合并，未拆故障/灰度；小样本尤其船只/海妖手册不作显著性判断。全游戏符合价位礼包的增长不等于远航通行证收入。','', '原始查询和当前/历史窗口均固定存档，不修改现有持续监控state或HTML。复跑compare_pass_payments.py新建时间戳目录，使用统一最新整点水位。','']
    (out/'通行证付费对比.md').write_text('\n'.join(lines),encoding='utf-8')
    (out/'口径统一.md').write_text('# 通行证付费对比口径\n\n'+'\n'.join('- '+k+'：'+(json.dumps(v,ensure_ascii=False) if not isinstance(v,str) else v) for k,v in method.items())+'\n',encoding='utf-8')

if __name__=='__main__':main()
