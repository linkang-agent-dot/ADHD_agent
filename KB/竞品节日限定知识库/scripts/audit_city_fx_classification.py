"""Audit every city entry against its original row; plan explicit city-effect corrections."""
import argparse,copy,csv,hashlib,json,re
from collections import Counter
from datetime import datetime
from pathlib import Path
from bs4 import BeautifulSoup
from PIL import Image,ImageDraw,ImageFont,ImageOps
from gallery_external_media import sha

ROOT=Path(__file__).resolve().parent.parent;ART=ROOT/'美术资产';CACHE=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117')
FAMILY=re.compile(r'^(?:Frost Sphere(?: [IVXLCDM]+)?|寒霜星球[ⅠⅡⅢⅣⅤⅥⅦⅧⅨⅩ]+)$',re.I)
NAMES=re.compile(r'sphere|aura|halo|glow|radiance|light beam|光环|光柱|光球|星球|氛围|主城特效|基地特效|城镇特效|城堡特效|辉光|领域',re.I)
LABEL='低清参考·待原资源替换'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def write(p,d):Path(p).write_text(json.dumps(d,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8')
def digest(d):return hashlib.sha256(json.dumps(d,ensure_ascii=False,sort_keys=True,allow_nan=False).encode()).hexdigest()
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--evidence-dir',type=Path,required=True);ap.add_argument('--apply',action='store_true');a=ap.parse_args();e=a.evidence_dir;inputs=e/'inputs';inputs.mkdir(exist_ok=True)
    if a.apply:
        plan=read(e/'classification-plan.json');baseline=read(e/'classification-before.json')
        assert sha(ART/'八款游戏皮肤索引.json')==baseline['index_sha256']
        assert sha(CACHE/'native_appearance_overlays.json')==baseline['native_overlays_sha256']
        target=CACHE/'appearance_classification_reviews.json';assert not target.exists()
        write(target,{'schema':'reviewed_city_effect_classification_v1','records':plan['changes'],'authority':plan['authority']})
        cache=ART/'核心三类_has_dynamic_缓存扫描_20261119.json';before=cache.read_bytes();(e/'dynamic_audit_before.json').write_bytes(before);d=json.loads(before)
        keys={r['key'] for r in plan['changes']};changed=[]
        for r in d['records']:
            if r['key'] not in keys:continue
            r['classification_before_review']={'category':r['category']};r['category']='city_fx';r['classification_review_source']=str(e/'classification-plan.json');changed.append(r['key'])
        for stat in d['stats']:
            if stat['game']!='WOS':continue
            rows=[r for r in d['records'] if r['game']=='WOS' and r['category']==stat['category']]
            yes=sum(r['has_dynamic'] in [True,'是'] for r in rows);no=sum(r['has_dynamic'] in [False,'否'] for r in rows)
            stat.update(total=len(rows),has_dynamic_yes=yes,has_dynamic_no=no,unresolved=len(rows)-yes-no)
        d['classification_review']={'source':str(e/'classification-plan.json'),'changed_keys':changed,'excluded_category':'city_fx','source_component_facts_preserved':True};write(cache,d)
        write(e/'classification-apply.json',{'result':'PASS','changed_keys':sorted(keys),'dynamic_cache_changed_keys':changed,'classification_file':str(target),'classification_file_sha256':sha(target),'native_overlays_unchanged':sha(CACHE/'native_appearance_overlays.json')==baseline['native_overlays_sha256']})
        print(json.dumps({'result':'PASS','applied':len(keys),'cache_category_changes':len(changed)}));return
    source=ART/'八款游戏皮肤索引.json';data=read(source);records=data['records'];assert not (e/'classification-plan.json').exists()
    html=CACHE/'wos/public_skin_tracker.html';soup=BeautifulSoup(html.read_text(encoding='utf-8'),'html.parser');public={}
    for tr in soup.select('tbody tr'):
        cells=tr.select('td')
        if len(cells)==5:public[cells[0].get_text(' ',strip=True)]={'type':cells[1].get_text(' ',strip=True),'acquisition':cells[4].get_text(' ',strip=True)}
    tables={};snapshots={}
    def table(path):
        path=Path(path)
        if str(path) not in tables:
            with path.open(encoding='utf-8-sig',newline='') as f:tables[str(path)]=list(csv.DictReader(f))
            dest=inputs/('source_'+sha(path)+path.suffix);dest.write_bytes(path.read_bytes());snapshots[str(path)]={'path':str(path),'sha256':sha(path),'snapshot':str(dest)}
        return tables[str(path)]
    w=Path(r'D:\gamelab_cache\art_inventory_20261117\wos_134_tables');wr={r['id']:r for r in table(w/'skin_resources.csv')};wc={r['id']:r for r in table(w/'skin_config.csv')}
    table(w/'skin_type.csv');table(w/'lang_zh_cn.csv');html_snap=inputs/('public_gallery_'+sha(html)+'.html');html_snap.write_bytes(html.read_bytes())
    authority=inputs/'leader_dispatch.md';authority.write_text('LEADER_DISPATCH 2026-11-20 10:19：用户纠正Frost Sphere III/IV/V/VI及全档为主城特效，不计A或C；全库按名称/图鉴/原表字段排查；低清公开图鉴卡标“低清参考·待原资源替换”；增量验收上线。',encoding='utf-8')
    rows=[];changes=[];kept=[];candidates=[]
    for r in records:
        if r['kind'] not in ['主城外观','主城特效']:continue
        facts={};source_info={};p=r.get('source','')
        if p and Path(p).is_file():
            raw=table(p);m=re.search(r'\.([^. =]+)=([^=]+)$',r['source_rows'][0]);assert m,(r['key'],r['source_rows'])
            matched=[v for v in raw if v.get(m[1])==m[2]];assert len(matched)==1,(r['key'],len(matched));v=matched[0]
            fields=['id','ID','InternalId','Id','type','Type','skin_type','itemChildType','Model','ModelWorld','model','model_world','worldLamp','Image','PreviewModel']
            facts={k:v[k] for k in fields if k in v};source_info=snapshots[p]
        else:
            assert r.get('source_level')=='公开图鉴参考',r['key'];facts=public[r['name']];source_info={'path':str(html),'sha256':sha(html),'snapshot':str(html_snap)}
        family=r['game']=='WOS' and FAMILY.fullmatch(r['name'])
        evidence={'source':source_info,'original_fields':facts,'existing_mapping':r.get('classification',''),'original_type_is_broad':r['game']=='WOS'}
        action='keep';reason='保留原实体表的城市/独立特效分类；城体自带粒子不等同独立特效商品。'
        if family:
            assert r['kind']=='主城外观'
            if r.get('skin_id'):
                native=wr[r['skin_id']];assert 'frozenplanet' in native['furnace_module_id']
                evidence['native_series_fields']={k:native[k] for k in ['id','skin_name','module_id','furnace_module_id','law_module_id']};evidence['original_skin_type']=wc[r['skin_id']]['skin_type']
                reason='寒霜星球Ⅰ–Ⅵ：原中文系列名与frozenplanet原资源族一致；原skin_type=1仅为城镇大类，按用户确认的城上光球/光环语义细分。公开条目未据此伪绑包ID。'
            else:
                assert facts['type']=='City Skin' and r['preview_image']['width']==r['preview_image']['height']==128
                reason='Frost Sphere全档：用户逐图确认城上光球/光环；公开图鉴City Skin粗标直接映射A是误归根因，原图鉴字段保留。'
            action='reclassify';change={'key':r['key'],'name':r['name'],'game':r['game'],'project':r['project'],'expected_version':r['version'],'resource_keys':r['resource_keys'],'from_kind':r['kind'],'to_kind':'主城特效','reason':reason,'evidence':evidence,'low_resolution_reference':r.get('source_level')=='公开图鉴参考','image_sha256':sha(r['preview_image']['path']) if r.get('preview_image') else None,'authority':{'path':str(authority),'sha256':sha(authority)}};changes.append(change)
        if r['kind']=='主城特效':kept.append({'key':r['key'],'game':r['game'],'name':r['name'],'evidence':evidence})
        if NAMES.search(r['name']):candidates.append({'key':r['key'],'game':r['game'],'name':r['name'],'action':action,'reason':reason,'evidence':evidence})
        rows.append({'key':r['key'],'game':r['game'],'name':r['name'],'kind':r['kind'],'action':action,'reason':reason,'evidence':evidence})
    assert len(changes)==12 and sum(r['low_resolution_reference'] for r in changes)==6
    baseline={'index_sha256':sha(source),'record_hashes':{r['key']:digest(r) for r in records},'native_overlays_sha256':sha(CACHE/'native_appearance_overlays.json'),'core_city_count':sum(r['kind']=='主城外观' for r in records),'counts_by_game_kind':dict(Counter(r['game']+'|'+r['kind'] for r in records))}
    write(e/'classification-before.json',baseline);write(inputs/'changed_records_before.json',[r for r in records if r['key'] in {x['key'] for x in changes}])
    plan={'result':'PLANNED','at':datetime.now().astimezone().isoformat(),'authority':{'path':str(authority),'sha256':sha(authority)},'changes':changes,'audited_rows':rows,'name_candidates':candidates,'already_correct_city_effects':kept,'sources':snapshots,'public_html':{'path':str(html),'snapshot':str(html_snap),'sha256':sha(html)},'audit_scope':'全部八游戏主城外观与已列主城特效，逐条名称与原表字段/公开图鉴核对；不把城体自带粒子、光效名称当独立商品，不宣称逐条重渲或复审全部原模型。'}
    write(e/'classification-plan.json',plan);write(e/'keys.json',{'keys':[r['key'] for r in changes],'expected_count':12})
    font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',16);sheet=Image.new('RGB',(1200,580),(239,242,235));draw=ImageDraw.Draw(sheet)
    pictured=[r for r in records if any(c['key']==r['key'] and c['low_resolution_reference'] for c in changes)]
    for n,r in enumerate(pictured):
        x=n%3*400;y=n//3*280;im=Image.open(r['preview_image']['path']).convert('RGBA');background=Image.new('RGBA',im.size,(85,97,111,255));background.alpha_composite(im);sheet.paste(background.convert('RGB'),(x+135,y+12));draw.text((x+12,y+160),r['name'],font=font,fill=(20,40,35));draw.text((x+12,y+190),'主城外观 → 主城特效',font=font,fill=(145,75,15));draw.text((x+12,y+220),LABEL+' · 原图128×128',font=font,fill=(145,75,15))
    sheet.save(e/'Frost系列_原尺寸接触表.png')
    md=['# 全库主城特效分类排查','',plan['audit_scope'],'',f'核查{len(rows)}条（A主城外观{baseline["core_city_count"]}条＋已列主城特效{len(kept)}条）。确认改WOS12条（6档原表＋6条公开参考）；原已正确24条不变。','', '|游戏|核查条数|本次移出A|原已正确主城特效|','|---|---:|---:|---:|']
    for game in dict.fromkeys(r['game'] for r in rows):md.append(f'|{game}|{sum(r["game"]==game for r in rows)}|{sum(r["game"]==game for r in changes)}|{sum(r["game"]==game for r in kept)}|')
    md+=['','## 改动清单','', '|key|名称|原类|新类|凭据|','|---|---|---|---|---|']
    for r in changes:md.append(f'|{r["key"]}|{r["name"]}|主城外观|主城特效|{r["reason"]}|')
    md+=['','## 名称候选及保留依据','']
    for r in candidates:
        if r['action']=='keep':md.append(f'- {r["game"]} / {r["name"]} / {r["key"]}：{r["reason"]} 原字段见JSON。')
    md+=['','六条公开参考仍未与原包ID/版本独立绑定，不把中英同系列类别修正伪称逐条ID绑定；原包六条当前无预览图，保持无图。不把参考图计为合格GIF/静图；不新增还原或删除旧文件。','', '逐条原字段、文件SHA、冻结快照、已正确条目见 classification-plan.json。']
    (e/'全库主城特效_排查清单.md').write_text('\n'.join(md)+'\n',encoding='utf-8')
    print(json.dumps({'result':'PASS','audited':len(rows),'city':baseline['core_city_count'],'already_correct':len(kept),'changes':len(changes),'public_reference_warnings':6,'name_candidates':len(candidates)},ensure_ascii=False))
if __name__=='__main__':main()
