"""Build the human-facing fishing resource scan from pinned, read-only evidence."""
import json,re,html,collections,hashlib
from pathlib import Path
from snapshot import ROOT,PINS
OUT=ROOT.parent;NAME='钓鱼资源到位扫描_20261119'
D={b:json.loads((ROOT/('scan_'+b+'.json')).read_text(encoding='utf-8')) for b in ['df','audit']}
DEP={b:json.loads((ROOT/('dependencies_'+b+'.json')).read_text(encoding='utf-8')) for b in ['df','audit']}
SK=json.loads((ROOT/'skin_checklist.json').read_text(encoding='utf-8'))
H=html.escape
OLD={'DK_FishingGame_AminaSternPosterV7','DK_FishingGame_AminaSternIdleV7Video','DK_FishingGame_AminaEnterReel20261113Video','DK_FishingGame_AminaSternReelLoopV7cVideo','DK_FishingGame_AminaCatchHold20261113Video','DK_FishingGame_AminaReturnIdle20261113Video','DK_FishingGame_AminaSternHookBridgeV7cVideo','DK_FishingGame_AminaSternCatchV7dVideo'}
INV=[]
def add(name,dks=(),paths=(),note='',status=None,source=''):
 dks=list(dict.fromkeys(dks));paths=list(dict.fromkeys(paths));states={}
 for b,j in D.items():
  good=all(j['dks'].get(k,{}).get('ok',False) for k in dks) and all(j['direct_paths'].get(p,{}).get('exists',False) for p in paths)
  states[b]=good
 if status is None:status='ready' if all(states.values()) else 'partial' if any(states.values()) else 'missing'
 INV.append({'id':len(INV)+1,'name':name,'status':status,'dks':dks,'paths':paths,'branches':states,'note':note,'source':source})
known=set(D['df']['dks'])
for r in SK['tables'][0]['rows']:
 if len(r['cells'])<=1 or r['row']==1:continue
 cells=r['cells'];name=cells[1].split(' DK_')[0].split(' （无 DK')[0].split('【')[0].strip().lstrip('⚠');txt=' '.join(cells)
 dks=[k for k in re.findall(r'\bDK_\w+',txt) if k in known];paths=[];note='两分支文件、注册和路径一致。'
 if r['row']==13:paths=['client/Assets/Res/Video/HeroClubVideo/RoleF1020_102004_idle_sbs.mp4'];note='按名称加载；两分支都有。'
 if r['row']==16:paths=[p for p in D['df']['direct_paths'] if '/HeroClubQte/102004/' in p or '/RoleF1020_102004_interact_whisper_qte' in p];note='现用11-18 QTE v3：中文+英俄德法5条整片、时间轴、25条语音、3条氛围/音效均在两分支；替代旧浪漫版过程稿。'
 if r['row']==17:paths=[p for p in D['df']['direct_paths'] if re.search(r'RoleF1020_102004_(greet|reject|touch_)',p)];note='打招呼、拒绝及6条触摸动作均有102004专用件，已非旧页所写的原皮回退。'
 if r['row']==18:paths=['client/Assets/Res/UI/Spirits/Club/images/mask/RoleF1020_102004_mask.png'];note='已有102004专用遮罩。'
 if r['row']==19:note='HeroClubInteract行66/20均在两分支；这是配置检查项，无独立美术文件。'
 status='partial' if r['row']>=24 else None
 if status:note='旧参考留仓件，两分支均有文件与DK；当前主界面已换11-17扶桑花版。无需为上线再补旧稿。'
 add(name,dks,paths,note,status,'皮肤HTML表1行'+str(r['row']))
assert len(INV)==25

def keys(pred):return [k for k in known if pred(k)]
def paths(pred):return [p for p in D['df']['direct_paths'] if pred(p)]
PREF='client/Assets/Res/UI/Prefab/FishingGame/'
add('现用主场景：扶桑花版海报与5段视频',keys(lambda k:'AminaHibiscus' in k),note='海报、待机、咬钩、收线、起鱼、回待机6件；两分支同一版。',source='UIActivityFishGame.cs:543、616—619；CatchFlow.cs:31、126')
add('备用渔场：Azure海报与3段视频',keys(lambda k:'AminaAzure' in k),note='旧渔场兼容分支仍引用，文件及DK齐。')
add('主界面场景与页面预制体',paths=paths(lambda p:p.startswith(PREF) and p.endswith('.prefab') and 'UiFishingResult' not in p and 'Ui_RewardGet' not in p),note='主界面、鱼篮、选鱼、指南、鱼竿/补给、排行榜等预制体均在两分支；图像依赖另见附表。')
add('活动入口、分页头图、拼图底图',keys(lambda k:any(x in k for x in ['ActvIcon_FishingGame','Head_BattlePass','Head_Exchange','Head_DailySupply','Activity_Puzzle_fishing','Activity_bf_voyage','Activity_navigation_bg_7','Activity_bf_icon_5','calendar_arrow_4'])),note='来自10072106/07/08/09/11及Puzzle1846；10072110单独核过，为关闭的陨潮争夺。')
add('X1/X5/X10按钮与选中态',keys(lambda k:'Multiplier' in k or 'RankTab' in k),paths(lambda p:'FishingMultiBtn' in p),note='3档按钮、新图鉴/排行选中态、原生共用按钮素材均可解析。')
add('竖板、鱼篮、存钱罐与页面底图',paths=paths(lambda p:bool(re.search(r'target|empty-basket|FishingPiggy|FishingHarbor|FishingX3Refresh|FishingRefined',p,re.I))),note='代码直接加载的素材均在两分支；不要求每张直接路径资源再加DK。')
fishrows=D['df']['selected_tables']['ActvFishingGameFish__ActvFishingGameFish'].values();fishids={r['ItemID'] for r in fishrows}
fishdks={r.get('DK_Icon') for k,r in D['df']['selected_tables']['Item__Item'].items() if k in fishids}
add('鱼类图鉴：两渔场64种鱼图标',sorted(fishdks-{None}),note='当前渔场21760002使用后32种；前32种兼容资源也核过。64条Fish→Item→DK→图片链均齐；导入P2鱼图属于现用资源，不按占位图判。')
add('图鉴品质底板与鱼卡',keys(lambda k:'AtlasQuality' in k),paths(lambda p:p.startswith(PREF) and ('Atlas' in p or '/Widgets/' in p)),note='4档品质底板、图鉴页与鱼卡预制体均在两分支。')
add('纪念卡101：双卡面、双回忆图与拼图',keys(lambda k:'memorial_card_101' in k or 'icon_card_image_101' in k),note='美术5张图和道具图标均齐；文案缺语种单列，不重算为缺图。')
add('结果页与奖励页资源',keys(lambda k:'Harvest' in k),paths(lambda p:p.startswith(PREF) and ('UiFishingResult' in p or 'Ui_RewardGet' in p)),note='页面、托盘、品质材质均在；内层共享粒子Fx_ui_item_flare.prefab:14505有1处模型GUID找不到。渲染模式字段为0，可能是闲置模型槽；仅凭只读检查不能认定实际坏图，待程序确认。',status='partial')
add('钓鱼水波、咬钩、提竿特效',keys(lambda k:k.startswith('DK_Fx_Ui_FishingGame_')),note='4个代码入口特效及其直接资源均能解析。')
add('钓鱼背景音乐与操作音效',[r['Asset'] for r in D['df']['selected_tables']['Audio__AudioList'].values()],paths(lambda p:'/Audio/' in p and 'HeroClubQte' not in p),note='AudioConst 100144—100168→AudioList→25个声音DK逐条核；二层耳语音效已在皮肤QTE项。')
add('奖励铭牌：深海钓王／金钩猎手／碧海钓客',keys(lambda k:k in {'DK_np_331','DK_np_332','DK_np_333'} or 'icon_global_fishing_' in k),note='Item82054—56→PlayerTitle331—333→大小图标均齐。')
fr=D['df']['selected_tables']['Personalize__PersonalizeAvatarFrameCfg'];frdks=[]
for r in fr.values():frdks+=re.findall(r'DK_\w+',' '.join(map(str,r.values())))
add('奖励头像框',frdks,note='奖励Item5304712→头像框10099，现用月神阿尔忒弥斯框；属于已配置复用，不另要求新钓鱼框。')
add('鲸船套装与总榜奖励预览',keys(lambda k:'whale2025' in k or 'Ship_JuneSuit2025' in k),note='Item15174等→ShipSkin31—36→Suit1002/Unit401028—30→三套船模型齐；All模型的水母特效有1处模型、三档共用材质有1处溶解贴图GUID找不到。模型槽渲染模式为0；需确认闲置引用或补资源。',status='partial')
add('奖励主城：钓鱼俱乐部',keys(lambda k:'FishingSkin2025' in k or 'icon_city_fishing_club' in k),note='Item81196→Skin1027→DK_Homeland_FishingSkin2025_L2，图标和模型均齐。')
readytext={k:v for k,v in D['df']['i18n']['checks'].items() if not v['missing_languages']}
add('玩法、按钮、规则、鱼名与QTE字幕文案',note=f'已查文案761键，其中{len(readytext)}键在16种语言列均有内容；包含动态拼接的规则、稀有鱼提示、收获标题和QTE五句字幕。泰语分隔符为明确的空格，属于有效分隔符。',source='i18n/Text__Text.tsv；源码Text/TXT键与配置引用')
add('皮肤与纪念卡的多语言文案',note='两分支均有25条仅中文的物理记录，覆盖29个键；缺英文等15语。涉及皮肤名/道具描述/获取提示、纪念卡名称/描述/回忆标题及16句回忆对白。别名共用行已去重。',status='partial',source='gdconfig/tsv/i18n/Text__Text.tsv；详见缺译表')
assert len(INV)==43
COUNTS=collections.Counter(r['status'] for r in INV)
TOP=f"到位 {COUNTS['ready']} / 部分 {COUNTS['partial']} / 缺 {COUNTS['missing']}（共43个验收项）"
TEXTBAD={}
for k,v in D['df']['i18n']['checks'].items():
 if v['missing_languages']:
  a=v['alias_group'];TEXTBAD[a]=v
assert len(TEXTBAD)==25
# Confirm all exact expected target media files rather than relying on directory enumeration.
expected=[]
base='client/Assets/Res/Audio/HeroClubQte/102004/'
for lang in ['cn','en','ru','de','fr']:
 for i in range(1,6):expected.append(base+f'voice/{lang}/line_{i:02d}.ogg')
for lang in ['','_en','_ru','_de','_fr']:expected.append('client/Assets/Res/Video/HeroClubVideo/RoleF1020_102004_interact_whisper_qte'+lang+'.mp4')
for b in D:assert all(D[b]['direct_paths'].get(p,{}).get('exists') for p in expected)
(ROOT/'inventory.json').write_text(json.dumps({'headline':TOP,'counts':dict(COUNTS),'items':INV,'text_missing_records':TEXTBAD,'pins':PINS},ensure_ascii=False,indent=2),encoding='utf-8')

def label(s):return {'ready':'✅ 已到位','partial':'⚠️ 部分到位','missing':'❌ 缺'}[s]
def payload(r):return '\n'.join(r['dks']+r['paths']) or r['source'] or '见说明及逐资源附表'
def table(headers,rows):
 return '<div class="tablewrap"><table><thead><tr>'+''.join('<th>'+H(x)+'</th>' for x in headers)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+H(str(x)).replace('\n','<br>')+'</td>' for x in rr)+'</tr>' for rr in rows)+'</tbody></table></div>'
def invtable(rs):return table(['结论 / 清单项','DK或仓内路径','df / audit','证据与说明'],[(label(r['status'])+'\n'+str(r['id'])+'. '+r['name'],payload(r),'有 / 有'+('；内层待核' if r['status']=='partial' and r['id'] in [35,40] else ''),r['source']+'\n'+r['note']) for r in rs])
intro='策划负责人关心的是：11月25日能否按资源上线，以及还要补什么。'
verdict='目前不能按“资源全部齐套”直接放行。图像、视频、音频的主文件和233个DK在两分支均已到仓；还需补25条多语言记录，并确认结果页及鲸船特效的3处内部引用。建议这三项收口后按11-25上线（可调）。'
issues=[('需要补：25条多语言记录','覆盖29个文案键，两分支都只有中文；需要补英文等15语。皮肤/QTE五语视频已经齐，缺的是文字。'),('需要确认：结果页共享粒子','1处模型引用无法解析，当前渲染模式字段为0，可能是闲置槽。请程序确认不会参与展示，或修复引用。'),('需要确认：鲸船套装特效','1处模型、1处溶解贴图引用无法解析。船体和套装预览主文件均在；请确认闲置引用或补齐素材。'),('无需补旧稿：7项旧参考资源','皮肤参考HTML中的旧船尾海报/待机/腿形四段/2条未用视频均还在仓，但已被11-17扶桑花版替换。这7项按“旧图”列部分，不属于缺件。')]
body='<p class="eyebrow">X3 · 黑五钓鱼 / 2026.11.19</p><h1>钓鱼资源到位扫描</h1><p class="headline">'+H(TOP)+'</p><p class="lede">'+H(verdict)+'</p><p class="muted">计数按下面43个清单验收项；不是文件数。10项部分到位 = 7项旧稿 + 2项内部引用待确认 + 1项多语言缺口。没有发现整项仓内缺件。</p>'
body+='<nav><a href="#gaps">先看缺口</a><a href="#inventory">逐项清单</a><a href="#translation">缺译明细</a><a href="#evidence">资源证据</a></nav>'
body+='<section id="gaps"><h2>上线前还差什么</h2>'
for i,(title,desc) in enumerate(issues,1):body+='<article class="issue"><span class="num">0'+str(i)+'</span><div><h3>'+H(title)+'</h3><p>'+H(desc)+'</p></div></article>'
body+='</section><section><h2>这次以什么为准</h2><p>'+H(intro)+'</p><p>只读比对 dev_festival 与正式包分支 audit-2026-11-18。原皮肤参考页不是最新仓态：11-17提交 2a2f891d0a3 补齐新造型与互动资源，11-18提交 f9b3c86e616 更新二层耳语QTE v3；主场景由 4d0c2980a76 换为扶桑花版。</p>'
body+=table(['分支','本次核对版本'],[('dev_festival',PINS['df']),('audit-2026-11-18',PINS['audit'])])
body+='<p class="muted">“已到位”指仓内文件、DK注册、路径及GUID对应可查；按名称或直接路径加载的资源检查文件与引用，不强求额外DK。本轮未操作Unity、未重打包，因此不把静态资源检查当作真机展示或正式包下载验证。</p><p>活动核对范围：10072106、10072107、10072108、10072109、10072111。10072110已查，为关闭的“陨潮争夺”，不计入钓鱼缺口。</p></section>'
body+='<section id="inventory"><h2>43个验收项逐条核对</h2><details open><summary>阿米娜皮肤参考HTML：25项</summary>'+invtable(INV[:25])+'</details><details open><summary>其他钓鱼资源：18项</summary>'+invtable(INV[25:])+'</details></section>'
body+='<section id="translation"><h2>缺译明细：25条记录 / 29个键</h2><p>两分支缺口相同；每条都有中文，英文、西语、法语、印尼语、德语、韩语、繁中、俄语、乌克兰语、日语、意大利语、波兰语、葡语、土耳其语、泰语为空。一个单元格列多个键表示共用一条记录，不重复计工作量。</p>'
body+=table(['文案键','中文','df行 / audit行'],[(k,v['cn'],str(v['line'])+' / '+str(D['audit']['i18n']['checks'][k.split('|')[0]]['line'])) for k,v in TEXTBAD.items()])+'</section>'
body+='<section id="evidence"><h2>程序复核用证据</h2><p>233个DK逐条核过：Display注册 → Path运行路径 → 文件 → .meta GUID。另检查103条直接/命名加载路径和779个预制体内层依赖文件。两分支对应DK的资源文件版本一致。代码直接用常量的DK无须同时出现在配置白名单；配置引用的DK另核白名单。</p>'
# Serialized unresolved rows, scope restricted to actual fishing roots.
body+='<details open><summary>3处内部引用待确认（不是3张主资源缺图）</summary>'+table(['关联项','仓内引用位置','找不到的GUID','df / audit'],[('结果页共享粒子' if i==0 else '鲸船套装特效',r['source']+':'+str(r['line']),g,'均未找到对应.meta登记') for i,(g,rs) in enumerate(DEP['df']['unresolved'].items()) for r in rs[:1]])+'</details>'
DKrows=[]
for k,v in D['df']['dks'].items():
 ps=[p for p in v['paths'] if '/iOS/' not in p['asset']];d=v['display'][0];p=ps[0]
 DKrows.append(('⚠ 旧版留仓' if k in OLD else '✅ 两分支到位',k,'\n'.join(x['path'] for x in ps),'Display:'+Path(d['asset']).name+':'+str(d['line'])+'\nPath:'+Path(p['asset']).name+':'+str(p['line'])+'\nGUID:'+str(p['meta_guid'])+'\nGit对象:'+str(p['blob'])))
body+='<details><summary>233个DK：路径、注册位置与文件版本</summary>'+table(['结论','DK','仓内路径（df / audit一致）','证据（df；audit同一文件版本）'],DKrows)+'</details>'
body+='<details><summary>103条直接路径 / 命名加载资源</summary>'+table(['结论','仓内路径','引用证据','两分支文件对象'],[('✅ 两分支有',p,'\n'.join(v['refs'][:3]),v['blob']+' / '+D['audit']['direct_paths'][p]['blob']) for p,v in D['df']['direct_paths'].items()])+'</details>'
L2=[]
for r in SK['tables'][1]['rows'][1:]:
 c=r['cells'];L2.append((str(r['row'])+' · '+(c[1] if len(c)>1 else c[0])[:150],'过程审片不入包；已由QTE v3五语整片/时间轴/声音交付替代。' if r['row']<21 else '耳语首帧已有102004专用件。','df / audit均有对应最终交付件；见皮肤第11—13项及命名加载路径表'))
body+='<details><summary>参考HTML的二层耳语20行：过程稿与最终交付对应</summary><p>旧浪漫版V1.1、L1/L2r/L3/L4r、第一段四语和源WAV/MP3属于制作输入，不要求各自以旧名进包。逐行核对最终运行目标，现以11-18 QTE v3为准；源审片不额外计为上线缺件。</p>'+table(['旧清单行','本次判定','最终交付'],L2)+'</details>'
body+='<details><summary>779个内层依赖文件：引用位置与分支证据</summary>'+table(['仓内路径','引用证据','df / audit'],[(e['path'],e['refs'][0]['source']+':'+str(e['refs'][0]['line']),'有 / 有；'+e['blob']) for e in DEP['df']['edges']])+'</details>'
body+='<details><summary>活动配置引用范围</summary>'+table(['表','已核行数','证据'],[(n,str(len(rs)),'ID：'+', '.join(list(rs)[:12])+(' …' if len(rs)>12 else '')) for n,rs in D['df']['selected_tables'].items()])+'</details>'
body+='<p class="muted">源页：阿米娜皮肤_引用资源清单.html；钓鱼大师_制作进度与素材预览.html；钓鱼优化开发_20261105；X3_钓鱼3749_df交付_20261116。完整机器证据和可复跑只读脚本保存在同目录“'+H(ROOT.name)+'”。</p></section><footer>建议可调 · 本轮只读扫描，不改配置、不改仓、不提交。</footer>'
CSS='''*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;color:#17362e;background:#f4f2e9;font:16px/1.65 "Microsoft YaHei","PingFang SC",sans-serif}main{max-width:1180px;margin:auto;padding:54px 30px 60px}.eyebrow{font-size:13px;letter-spacing:.15em;color:#54796b}h1{font-family:"SimSun",serif;font-size:46px;line-height:1.2;margin:20px 0}h2{font-size:25px;border-top:2px solid #31594a;padding-top:20px;margin:46px 0 22px}h3{font-size:18px;margin:0 0 6px}p{margin:10px 0 16px}.headline{font-size:25px;font-weight:700;color:#a24c13}.lede{font-size:19px;max-width:920px}.muted{color:#607169;font-size:14px}nav{display:flex;flex-wrap:wrap;gap:12px;margin:28px 0 36px}a{color:#225d49;text-decoration:none;border-bottom:1px solid #6f9b87}nav a{padding:8px 15px;background:#e5ebdf;border:1px solid #cad5c5}section{scroll-margin-top:18px}.issue{display:flex;gap:22px;padding:22px 0;border-bottom:1px solid #d7d6c7}.num{font:29px Georgia,serif;color:#a66c29}.issue p{margin:3px 0}details{margin:15px 0;background:#faf9f3;border:1px solid #d5d9ca;border-radius:4px;padding:14px}summary{cursor:pointer;font-weight:700;padding:5px 0;color:#284f3e}.tablewrap{overflow:auto;max-width:100%;margin:15px 0}table{border-collapse:collapse;width:100%;font-size:14px;table-layout:fixed}th,td{vertical-align:top;border-bottom:1px solid #d9decf;padding:12px 10px;text-align:left;overflow-wrap:anywhere;word-break:break-word}th{background:#e5ebdf;font-size:13px}td:first-child{font-weight:600}tbody tr:hover{background:#eef2e8}footer{border-top:1px solid #b2c1ac;color:#5a6a60;padding-top:24px;margin-top:42px;font-size:14px}@media(max-width:650px){main{padding:26px 16px}h1{font-size:33px}.headline{font-size:22px}.lede{font-size:17px}h2{font-size:22px}.issue{gap:14px}details{padding:10px}table{min-width:760px}.num{font-size:25px}nav{gap:8px}nav a{padding:6px 10px}}@media print{details{display:block}nav{display:none}body{background:white}main{padding:10px}table{font-size:9px}}'''
PAGE='<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>钓鱼资源到位扫描 · 2026-11-19</title><style>'+CSS+'</style></head><body><main>'+body+'</main></body></html>'
(OUT/(NAME+'.html')).write_text(PAGE,encoding='utf-8')
# Markdown is a complete handoff with the same inventories and resource evidence.
def mdtable(headers,rows):
 def cell(x):return str(x).replace('|','\\|').replace('\n','<br>')
 return '| '+' | '.join(headers)+' |\n|'+'|'.join('---' for _ in headers)+'|\n'+'\n'.join('| '+' | '.join(cell(x) for x in r)+' |' for r in rows)+'\n'
md='# 钓鱼资源到位扫描 · 2026-11-19\n\n'+TOP+'。\n\n'+intro+'\n\n'+verdict+'\n\n计数按43个清单验收项；10项部分=7项旧参考资源+2项内部引用待确认+1项多语言缺口。未发现整项仓内缺件。\n\n## 缺口与上线建议\n\n'
for t,p in issues:md+='- **'+t+'**：'+p+'\n'
md+='\n## 分支与口径\n\n'+mdtable(['分支','版本'],PINS.items())+'\n“已到位”=文件在两分支、DK注册与路径/GUID可解析。按名称或直接路径加载的资源无需额外注册DK。本轮未操作Unity、未打包；不代表正式包实际下载与真机展示已验证。\n\n10072110为关闭的“陨潮争夺”，不是钓鱼；核对后排除。10072106/07/08/09/11已核。\n\n11-17提交2a2f891d0a3补齐阿米娜扶桑花皮肤及互动全套；11-18 f9b3c86e616更新QTE v3五语整片。主场景4d0c2980a76换新版海报与5段视频。\n\n## 43项逐条清单\n\n'+mdtable(['编号/档位','清单名','DK/路径','df / audit','证据与说明'],[(r['id'],label(r['status'])+' '+r['name'],payload(r),'有 / 有',r['source']+'；'+r['note']) for r in INV])
md+='\n## 多语言缺口（25条物理记录，29键）\n\n两分支均缺英文等15语；别名共用行不重复计数。泰语规则分隔符明确是一个空格，不算缺译。\n\n'+mdtable(['键（同一行别名用竖线分隔）','中文','df行 / audit行'],[(k,v['cn'],str(v['line'])+' / '+str(D['audit']['i18n']['checks'][k.split('|')[0]]['line'])) for k,v in TEXTBAD.items()])
md+='\n## 3处内层引用待确认\n\n两个模型槽的当前渲染模式字段为0，不能直接当作当前参与渲染的网格缺失；但对应GUID在两分支都无.meta，需程序确认闲置或补引用。溶解贴图也待确认。只读扫描不认定实机坏图。\n\n'+mdtable(['GUID','引用文件','df / audit'],[(g,rs[0]['source']+':'+str(rs[0]['line']),'均无对应.meta') for g,rs in DEP['df']['unresolved'].items()])
md+='\n## 233个DK完整证据\n\n'+mdtable(['档位','DK','路径','注册/GUID/文件对象'],DKrows)
md+='\n## 103条直接/命名加载路径\n\n'+mdtable(['路径','引用证据','df对象 / audit对象'],[(p,'；'.join(v['refs'][:3]),v['blob']+' / '+D['audit']['direct_paths'][p]['blob']) for p,v in D['df']['direct_paths'].items()])
md+='\n## 二层耳语原清单20行对应\n\n过程输入不各自以旧名进包；现用11-18 QTE v3，按最终运行目标检查，不额外算缺件。\n\n'+mdtable(['旧清单行','处理','交付位置'],L2)
md+='\n## 接管入口\n\n- 本报告及同名HTML为本轮FINAL；原参考HTML保留，状态以本报告为准。\n- `'+ROOT.name+'\\inventory.json`：43项及计数。\n- `scan_df.json` / `scan_audit.json`：配置行、233个DK、103个直接路径、761个文案键。\n- `dependencies_df.json` / `dependencies_audit.json`：779个内层依赖文件与3处待确认引用。\n- `dk_integrity_df.txt` / `dk_integrity_audit.txt`：官方DK结构核对；全仓历史告警不当作钓鱼缺件。\n- 复跑顺序：snapshot.py → intake.py → audit_resources.py → localization_finish.py → dependencies.py → normalize_scope.py → build_report.py。均只读Git，本轮所有写入仅在KB与派单回报。\n- 后续只需补25条多语言、确认结果页与船套装内层引用；无需重做已入仓皮肤/QTE，也不要把10072110算入钓鱼。任何配置/仓库修改另走用户授权。\n'
(OUT/(NAME+'.md')).write_text(md,encoding='utf-8')
(ROOT/'report_manifest.json').write_text(json.dumps({'counts':dict(COUNTS),'headline':TOP,'html':str(OUT/(NAME+'.html')),'md':str(OUT/(NAME+'.md')),'html_sha256':hashlib.sha256((OUT/(NAME+'.html')).read_bytes()).hexdigest(),'source_pins':PINS},ensure_ascii=False,indent=2),encoding='utf-8')
print(TOP, 'HTML',len(PAGE),'bytes', (OUT/(NAME+'.html')).stat().st_size)
