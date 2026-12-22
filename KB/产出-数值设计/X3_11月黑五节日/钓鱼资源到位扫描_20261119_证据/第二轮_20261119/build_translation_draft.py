"""Build review-only translation draft with all source keys, Chinese and 15 target languages."""
import sys,json,html,re
from pathlib import Path
R2=Path(__file__).parent;ROOT=R2.parent;sys.path.insert(0,str(R2));from translations_raw import T
src=json.loads((ROOT/'inventory.json').read_text(encoding='utf-8'))['text_missing_records'];langs=['en','sp','fr','id','de','kr','zh','ru','ua','jp','it','pl','po','tr','th'];names={'en':'英语','sp':'西班牙语','fr':'法语','id':'印尼语','de':'德语','kr':'韩语','zh':'繁体中文','ru':'俄语','ua':'乌克兰语','jp':'日语','it':'意大利语','pl':'波兰语','po':'葡萄牙语','tr':'土耳其语','th':'泰语'}
assert set(T)==set(langs)
for lang in langs:T[lang]=T[lang].splitlines();assert len(T[lang])==25,(lang,len(T[lang]));assert all(v.strip() for v in T[lang])
def usage(key):
 if key.startswith('TXT_Dialogue_'):
  id=key.rsplit('_',1)[1];return '纪念卡101·'+('第一枚浮漂' if id.startswith('10101') else '同船而归')+'·'+('旁白' if id in {'1010101','1010103','1010106','1010201','1010203','1010206','1010208'} else '对白')+'，Dialogue '+id
 if key.startswith('TXT_HeroSkin_'):return '皮肤列表/皮肤详情：HeroSkin102004名称'
 if key=='TXT_Item_Name_5302004':return '背包/奖励预览：皮肤道具5302004名称'
 if key=='TXT_Item_Name_180112':return '背包/奖励预览：纪念卡道具180112名称'
 if key=='TXT_Item_Desc_180112':return '道具说明：使用获得阿米娜纪念卡'
 if key=='TXT_Item_Desc_5302004':return '道具说明：使用获得阿米娜皮肤'
 if key.startswith('TXT_Item_ObtainTips_'):return '道具获取提示：'+key.rsplit('_',1)[1]
 return {'TXT_MemorialCard_Name_101':'纪念卡101名称','TXT_MemorialCard_Desc_101':'纪念卡101描述','TXT_MemorialCard_Memory1Title_101':'纪念卡回忆一标题','TXT_MemorialCard_Memory2Title_101':'纪念卡回忆二标题','TXT_MemorialCard_GetTips_101':'纪念卡101获取提示','TXT_MemorialCard_GetMoreTips_101':'纪念卡101更多获取提示'}[key]
audit_checks=json.loads((ROOT/'scan_audit.json').read_text(encoding='utf-8'))['i18n']['checks']
rows=[]
for i,(keys,v) in enumerate(src.items()):
 ks=keys.split('|');rows.append({'record':i+1,'keys':ks,'cn':v['cn'],'usages':{k:usage(k) for k in ks},'source_line_df':v['line'],'source_line_audit':audit_checks[ks[0]]['line'],'draft_status':'待审，未入仓','translations':{l:T[l][i] for l in langs}})
assert sum(len(r['keys']) for r in rows)==29
out={'status':'DRAFT_FOR_REVIEW_ONLY','approved':False,'scope':'25物理记录/29键 × 15语 =375格；仅KB，不入配置或GSheet','languages':langs,'style_source':'同分支TXT_Hero_Name_1020、Text_FishingGame_EVENT_actv_fishing_title、纪念卡100及Item180111','terminology':'沿现有英雄名：法/德Amira、韩아르미나、泰อามีนา；日文活动标题沿现役釣り愛好家マスター。若统一术语可调，未改源中文。','rows':rows}
base='钓鱼_25条文案_15语翻译草稿_待审_20261119';(R2/(base+'.json')).write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
def cell(t):return str(t).replace('|','\\|').replace('\n','<br>')
def table(h,rs):return '| '+' | '.join(h)+' |\n|'+'|'.join('---' for _ in h)+'|\n'+'\n'.join('| '+' | '.join(cell(x) for x in r)+' |' for r in rs)+'\n'
md='# 钓鱼文案15语翻译草稿 · 待审\n\n仅供审稿，未获定稿、未写配置/GSheet、未提交。25条物理记录覆盖29键，15语共375个译文格。共用别名行只翻译一次。\n\n沿现役阿米娜英雄名和活动名称、纪念卡术语；法/德名为Amira，韩语아르미나，泰语อามีนา，日文活动名釣り愛好家マスター。原表另有不同译名，草稿以Hero1020词条为准；术语可调。对白保持航海/陪伴口吻，不新增数值、功能承诺或奖励。\n\n## 29键原文与使用位置\n\n'+table(['记录号','Key','中文原文','用在哪'],[(r['record'],k,r['cn'],u) for r in rows for k,u in r['usages'].items()])
for lang in langs:md+='\n## '+names[lang]+' / '+lang+'（待审）\n\n'+table(['记录号','中文','译文'],[(r['record'],r['cn'],r['translations'][lang]) for r in rows])
(R2/(base+'.md')).write_text(md,encoding='utf-8');(R2/'translation_validation.json').write_text(json.dumps({'source_records':25,'keys':29,'target_languages':15,'filled_cells':375,'approved':False,'writes_to_repo':False,'all_source_cn_preserved':True},ensure_ascii=False,indent=2),encoding='utf-8');print('DRAFT',25,29,15,375)
