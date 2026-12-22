"""20:33 policy: fifteen box rows mandatory; six slot-only rows optional."""
from pathlib import Path
import json,re,hashlib
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'收口_20261109/统一币价与投放_2020';REF=ROOT.parent/'第3包_20261030/接手_20261105/数值配置_v1_1502/数值配置_v1说明.md'
def table(h,rs):return '| '+' | '.join(h)+' |\n| '+' | '.join(['---']*len(h))+' |\n'+'\n'.join('| '+' | '.join(map(str,r))+' |' for r in rs)+'\n\n'
def main():
 s=REF.read_text(encoding='utf-8');part=s[s.index('## 福箱逐档兑换'):];lines=part.splitlines();allrows=[]
 for line in lines:
  if not line.startswith('|') or '→' not in line:continue
  cols=[x.strip() for x in line.strip('|').split('|')]
  if len(cols)!=8:continue
  rid=re.search(r'→\s*(37910\d\d)',cols[1]);item=re.findall(r'（(\d+)）×([\d,]+)',cols[2])
  if not rid or not item:continue
  price=re.search(r'(\d+)枚',cols[3]);limit=0 if '不限' in cols[4] else int(cols[4]);allrows.append({'source_row':rid.group(1),'item':item[-1][0],'quantity':int(item[-1][1].replace(',','')),'price':int(price.group(1)),'limit':limit,'description':cols[2].split('→')[-1].strip()})
  if len(allrows)==21:break
 assert len(allrows)==21
 from fishing_shop_check_20261110 import rows,SRC
 ex=next(x for x in rows(SRC/'fishing_ActvExchange.tsv') if x['ID']=='850104' and x['ContentID']=='8502')
 itempath=ROOT/'sources/per_bait/Item__Item.tsv';item=next(x for x in rows(itempath) if x['ID']==ex['ChangeItem'])
 island_evidence={'exchange':ex,'item':item,'item_snapshot_path':str(itempath),'item_snapshot_sha256':hashlib.sha256(itempath.read_bytes()).hexdigest()}
 d=json.loads((OUT/'反推共享预算候选.json').read_text(encoding='utf-8'));mainrows=[z for z in d['shop'] if z['source'].startswith('1357')];assert len(mainrows)==15
 extra=[{**x,'selected':False,'cost_usd':x['price']*.048} for x in allrows if int(x['source_row'])>=3791016];assert len(extra)==6
 p={'policy':'BOX15_MAIN_SLOT21_REFERENCE_OPTIONAL_2033','coin_usd':.048,'coin_gems':24,'reference_currency_items':{'fishing':'9201077','box':'1243','slot':'3791002'},'excluded_entry_items':{'box':'1242','slot':'3791001'},'main_count':15,'slot_reference_count':21,'main':mainrows,'slot_all_rows':allrows,'optional_count':6,'optional':extra,'selected_optional_rows':[],'main_finite_coin_depth':sum(x['price']*x['limit'] for x in mainrows),'all_optional_finite_coin_depth':sum(x['price']*x['limit'] for x in extra if x['limit']>0),'reference_path':str(REF),'reference_sha256':hashlib.sha256(REF.read_bytes()).hexdigest(),'source_emission_model_sha256':hashlib.sha256((OUT/'反推共享预算候选.json').read_bytes()).hexdigest(),'special':[{'name':'钓鱼纪念卡·低价档','reference':'3791017/18/19同类150勋章；历史134302','price':150,'limit':3,'cost_usd':7.2,'status':'按同类勋章价的提案，10张供给不等于返场卡99库存'}, {'name':'钓鱼纪念卡·常规档','reference':'3791020/21同类300勋章；历史134315','price':300,'limit':7,'cost_usd':14.4,'status':'与低价合10张；满级20张后禁兑'}, {'name':'兑换皮肤的互动道具（钓鱼新内容）','reference':'3791003万能互动信物1230为10000勋章/份','price':10000,'limit':1,'cost_usd':480.,'status':'同类币价候选，非同一资产或已知美元价值；限1是钓鱼预算提案'}, {'name':'捕鱼商店（永久岛屿皮肤）／81195→1026','reference':None,'price':None,'limit':1,'cost_usd':None,'status':'21档没有同类岛屿皮肤勋章价，暂不报价或上架；不沿用旧100000、不用入场2500/4000'}],'configuration_written':False}
 md='### 1A. 独立可选表：老虎机比福箱多出的6档\n\n**福箱15档为主表；老虎机当前21档为15＋6。以下六档全部未选，不默认加入钓鱼主表。**鱼币仅对标兑换勋章1243／3791002，不对标钥匙1242或老虎机入场币3791001；所有成本均用$.048/勋章。表内3791016等为兑换行ID，不是货币ItemID。\n\n'
 md+=table(['可选来源行','实际商品／ItemID','每份','勋章价＝鱼币价','限购','币价标尺成本','当前选择'],[[x['source_row'],x['description'],x['quantity'],x['price'],'无限' if x['limit']==0 else x['limit'],f"${x['cost_usd']:.4f}",'未选'] for x in extra])
 md+=f'主表有限池{p["main_finite_coin_depth"]:,}鱼币；六项可选全选时，五张返场卡新增{p["all_optional_finite_coin_depth"]:,}币有限库存，合计152,498币，分钟项仍为无限单列。新增池深只是假设全选，不当成钓鱼已定投放。选五张返场卡时发对应原卡，不能自动替成钓鱼新卡；实际加入项、限购和持有者满级停售一并确认后再配表。\n\n'
 md+='### 1B. 钓鱼专属内容：只沿同类勋章价，不混入场币\n\n'
 md+=table(['钓鱼内容','同类勋章参照','候选鱼币价','候选限购','兑换成本标尺','边界'],[[x['name'],x['reference'] or '老虎机21档无同类勋章价','待补同类标尺' if x['price'] is None else x['price'],x['limit'],'不编价格' if x['cost_usd'] is None else f"${x['cost_usd']:.4f}",x['status']] for x in p['special']])
 md+='纪念卡150/300沿老虎机同类勋章档位；钓鱼限购合10来自本案供给，不照搬返场卡99张。新皮肤互动道具借同类10000勋章作报价候选，不声称它与万能互动信物功能或价值相等。表内美元为兑换成本，不是外显独立美元估值；未知价值不填0、不虚算ROI。最高竿附送的同款英雄皮肤不重复摆店。\n\n'
 md+='**岛屿皮肤缺同类勋章标尺，保持待定。**旧商品81195使用后永久解锁岛屿皮肤1026；老虎机的普通/私密英雄皮肤5304403/5304405属于2500/4000入场币固定消耗阶段，不在21档兑换店中，不能把它们当勋章价格乘$.048。头像框1000勋章也不是岛屿皮肤的同类成交价，不据此编一个新价；待补同类勋章商品后再报价，当前不自动恢复旧10万币行。\n\n'
 p['island_evidence']=island_evidence
 (OUT/'商店15主表_21参考_2033.json').write_text(json.dumps(p,ensure_ascii=False,indent=2),encoding='utf-8');(OUT/'可选货架与专属报价_2033.md').write_text(md,encoding='utf-8');print(json.dumps({'main':len(mainrows),'slot':len(allrows),'optional':len(extra),'selected':0,'finite':p['main_finite_coin_depth'],'extra_finite':p['all_optional_finite_coin_depth']},ensure_ascii=False))
if __name__=='__main__':main()
