"""Publish handoff only after all six fresh browser proofs and GUI closeout."""
import hashlib,json,re,shutil
from datetime import datetime
from pathlib import Path
from core_appearance_scope import progress
from verify_approved_delta4_gallery import script_blocks
ROOT=Path(__file__).resolve().parent.parent;ART=ROOT/'美术资产';CACHE=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117')
FOLDER=ART/'网页验收_已批增量4_20261119';PAGE=CACHE/'demo/index.html'
def load(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''):h.update(chunk)
    return h.hexdigest()
proofs=[CACHE/f'delta4_{kind}_final_20261119'/(prefix+'verification.json') for kind in ['media','native','abc'] for prefix in ['','online-']]
digest=sha(PAGE)
for i,p in enumerate(proofs):
    d=load(p);assert d['result']=='PASS' and d['online']==bool(i%2),p
    assert d['views'] and all(v['tested_targets'][str(PAGE)]==digest for v in d['views']),p
assert load(FOLDER/'finish-check.json')['passed']
assert (FOLDER/'complete-output.txt').is_file() and (FOLDER/'complete-output.txt').stat().st_size
ledger=load(FOLDER/'gui-evidence.json');assert ledger['targets'][str(PAGE)]==digest
assert all(sha(p)==s for p,s in ledger['targets'].items())
records=load(ART/'八款游戏皮肤索引.json')['records'];matrix=progress(records)
counts={c:{'resource_gif':sum(x['resource_gif_configurations'] for x in matrix if x['category']==c),'static':sum(x['verified_static_configurations'] for x in matrix if x['category']==c),'produced_gif':sum(x['produced_gif_configurations'] for x in matrix if x['category']==c)} for c in ['city','march_skin','march_fx']}
for c,v in counts.items():
    v.update(gif=v['resource_gif'],produced=v['produced_gif'],source=sum(x['eligible_source_configurations' if c=='march_skin' else 'source_configurations'] for x in matrix if x['category']==c))
assert [counts[c]['resource_gif'] for c in counts]==[4,14,0]
assert counts['city']['static']==63
payload=json.loads(next(value for ident,value in script_blocks(PAGE,{'resource-data'})))
selected={r['id']:r for r in payload['records'] if r['id'] in ['last_war-skin-17001','last_war-skin-17002']}
copy_bindings={}
for key,r in selected.items():
    proof=r['original_world_static_binding'];assert r['resource_key']==proof['configured_root']
    copy_bindings[key]=r['resource_key']
del payload
now=datetime.now().astimezone();at=now.isoformat();stamp=now.strftime('%m月%d日%H:%M')
disk={d:round(shutil.disk_usage(d+':/').free/2**30,3) for d in ['C','D']}
contact=ART/'审查接触表/20261119/已批增量4_LA节选12_LZ详情11_LW静图2.png'
receipt={'schema':'approved_delta4_published.v1','at':at,'published':True,'url':'https://demo.tap4fun.com/gamelab-skin-library_c201/','login':True,'page_sha256':digest,'page_bytes':PAGE.stat().st_size,'counts':{'LA_excerpt_details':12,'LA_excerpt_covers':8,'LA_protected_original_covers':4,'LZ_detail_approximations':11,'LW_static_added':2,'new_complete_core_GIF':0},'core_counts':counts,'contact_sheet':str(contact),'contact_sheet_sha256':sha(contact),'proofs':list(map(str,proofs)),'gui_evidence':str(FOLDER/'gui-evidence.json'),'finish_check':str(FOLDER/'finish-check.json'),'complete_output':str(FOLDER/'complete-output.txt'),'original_world_static_copy_bindings':copy_bindings,'disk_free_GiB':disk,'AWM_recordings_added':0,'AWM_qualified_GIFs_added':0,'own_devices_held':0,'DW_current_install_attempt_consumed':False,'DW_current_package_block':'public source HTTP403, archive incomplete; no install or launch'}
(ART/'已批增量4_线上交付_20261119.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
summary=f'增量4已上线并通过本地/线上媒体、ABC、native --check-copy六组回归及GUI finish/complete：LA12节选详情（8封面、4原资源GIF保护）、Last Z11地痕近似仅详情、Last War2静图。新增完整核心GIF0；累计A4/B14/C0完整GIF＋A63静图。'
body=f'''# 已批增量4：交付与接管

{stamp}。用户关心：图库能清楚看外观、区分已验资源与参考，不把缺特效的本体凑成完成。

{summary} [公司登录图库](https://demo.tap4fun.com/gamelab-skin-library_c201/)；[机器交付回执](已批增量4_线上交付_20261119.json)；[25项首中帧接触表](审查接触表/20261119/已批增量4_LA节选12_LZ详情11_LW静图2.png)。

## 按模块的决定与复用

| 模块 | 为什么这样交 | 换皮/接下一批时替换什么 |
|---|---|---|
| LA已批节选 | 仅19:48批准的12条6秒原速节选，8条可作明确标注的参考封面；四款原资源GIF不覆盖。节选不证明完整周期。 | 用精确原ID、审批清单、源SHA替换；保留原MP4详情，不把任意MP4自动升级资源GIF。女性专属1001仍详情参考、源GIF待补。 |
| Last Z地痕 | 11条为原资源基准直线近似，非原Trail宿主/真机路径等价；仅详情，原15封面不动。 | 替换映射和轻量GIF，不内嵌118MiB旧长版，不增加完整B/C验收数。 |
| LW雪地静图 | 先补第4轮原world/材质/原GLES负证据再接两静图；复制精确model_world_advanced，已批默认主城可见。 | 沿原world根、PathID、原源SHA和静态审查取图，不能因没有常见动态组件就猜静态。 |
| 网页附加媒体 | additional_preview_media按SHA与封面共池，只展开时解码；证据和范围可下载/查看。 | 唯一网页写者CAS接overlay；各生产窗口只交暂存，不写索引或页面。 |
| 验收与发布 | 老参考行转已批节选卡片后按当前元数据找UI；390px用可见筛选。大页面浏览器逐组跑，三组并发曾使余RAM降到1.34GiB。 | 复用本批验收器；上传目标完整写Demo-tap4fun/gamelab-skin-library_c201。原始字节不外链、不改图凑过。 |

## FINAL产物与边界

- 唯一线上版本：650217683字节，SHA256 `{digest}`；原媒体全内嵌，历史MP4保留。390px证据来自桌面Chromium视口，未宣称物理手机浏览器性能已验。
- 静态与节选源审批保持原字节，根映射、来源、约束见附件执行与本批机器回执；原4款资源GIF、Last Z原15封面不变。原客户端参考仍36段，新增录屏0。
- A主城源判定已同步434动态/64静态/429未定；A资源GIF4、静图63。B本体已产配置36，完整GIF14；C完整GIF0。DW33world根/35配置已上线，随附效果待补22根，继续单列。原批3证据保留为历史版本，不覆盖。
- 候选/失败历史只留档：批4初轮默认主城隐藏和旧移动端定位失败的证据不作为PASS；正式证据只使用六份final verification和本批GUI ledger。

## 下一步与实际阻塞

DW当前672/code1636原包来源403，未安装/启动，唯一真机重试未消耗；S21已释放，占机0。不要拿job passed冒充进游戏。见[原包阻塞与安全续取](AWM特效补录/DW当前版_取包阻塞与接管_20261119.md)。本机partial是随机分段文件，禁止curl -C。Last Z不重试、不恢复AWM Editor。当前D余{disk['D']:.2f}GiB；低于5GiB按已批规则清直接可删档，需确认档不删。

生产分工按18:15改派：本窗口仅网页＋接库＋批验；DW及AWM制作交01a1f316，其他制作窗口交暂存后由本窗接库。已按推荐执行，可调。
'''
(ART/'已批增量4_交付与接管_20261119.md').write_text(body,encoding='utf-8')
state=f'''## 当前执行状态（{stamp}）

{summary} [本批交付、模块决策与复用](已批增量4_交付与接管_20261119.md)；[六组回归及GUI凭据](已批增量4_线上交付_20261119.json)。主城原源判定434动态/64静态/429未定已同步。旧批3原33个DW world根、本体与特效缺口分账继续保留。

DW当前包源403，未安装未启动，唯一重试未消耗；S21已归还、占机0，新增真机GIF0。[实际卡点和续取禁令](AWM特效补录/DW当前版_取包阻塞与接管_20261119.md)。LA1001仍参考、源GIF待补；Last Z地痕近似不算完整特效；主城/Last Z生产仍由另两窗口，本窗口仅网页＋接库＋批验，DW及AWM制作交01a1f316。

当前C/D余{disk['C']:.2f}/{disk['D']:.2f}GiB。大页面验收逐组开浏览器，避免并行挤爆内存；<5GiB按已批auto清直接档，需确认档不动。[历史批3完整回执](混合批3_交付与接管_20261119.md)。
'''
p=ART/'原资源动态还原_接管.md';raw=p.read_text(encoding='utf-8');updated,n=re.subn(r'## 当前执行状态[^\n]*\n.*?(?=\n## )',lambda _:state,raw,count=1,flags=re.S);assert n==1
updated=updated.replace('网页批3仍已验，增量4已本地接库、修默认主城隐藏后重验，尚未发布。','网页增量4已全验上线，机器回执及当前状态见下文。')
assert p.read_text(encoding='utf-8')==raw;p.write_text(updated,encoding='utf-8')
p=ROOT/'README.md';raw=p.read_text(encoding='utf-8');line=f'**动态外显最新（{stamp}）：** {summary}[当前状态与接管](美术资产/原资源动态还原_接管.md)。';updated,n=re.subn(r'\*\*动态外显最新[^\n]*',lambda _:line,raw,count=1);assert n==1;assert p.read_text(encoding='utf-8')==raw;p.write_text(updated,encoding='utf-8')
p=ROOT/'进度.md';raw=p.read_text(encoding='utf-8');section=f'## 2026-11-19 外显夜班主线（{stamp}）\n\n{summary} [本批凭据](美术资产/已批增量4_线上交付_20261119.json)；[模块接管与缺口](美术资产/已批增量4_交付与接管_20261119.md)。DW当前原包来源403阻塞、未安装未消耗唯一重试，S21已归还，占机0；其余分工与边界不变。\n';updated,n=re.subn(r'## 2026-11-19 外显夜班主线[^\n]*\n.*?(?=\n## )',lambda _:section,raw,count=1,flags=re.S);assert n==1;assert p.read_text(encoding='utf-8')==raw;p.write_text(updated,encoding='utf-8')
p=ART/'动态外显_分工进度.json';raw=p.read_text(encoding='utf-8');d=json.loads(raw);d.update(updated_at=at,latest_published_batch='已批增量4_线上交付_20261119.json',abc_web_status='published_online_verified',abc_core_counts=counts,latest_page_sha256=digest,latest_native_attempt={'job':'20261119-123902-ba269e','status':'package_source_HTTP403_no_install','install_attempts':0,'current_version_retry_consumed':False,'own_devices_held':0,'recordings_added':0,'qualified_GIFs_added':0})
for row in d.get('streams',[]):
    if row.get('owner')=='root':row.update(status='delta4_published_online_passed',confirmed=summary+'DW当前原包403阻塞，未安装未消耗一次重试，设备已归还。')
assert p.read_text(encoding='utf-8')==raw;p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
case=ART/'LA_真机展示/原客户端续取证';p=case/'已验实拍清单_20261119.md';raw=p.read_text(encoding='utf-8');tag='<!-- approved-delta4 -->';note=f'{tag}\n{stamp}：原客户端参考仍36段；本批12条6秒节选从既有录像派生，不新增实拍计数，四款原资源GIF优先。网页六组回归及GUI已过；新增AWM录屏0、合格GIF0，占机0。\n<!-- /approved-delta4 -->\n'
if tag in raw:updated=re.sub(r'<!-- approved-delta4 -->.*?<!-- /approved-delta4 -->\n',lambda _:note,raw,count=1,flags=re.S)
else:updated=raw.split('\n',1)[0]+'\n\n'+note+'\n'+raw.split('\n',1)[1]
assert p.read_text(encoding='utf-8')==raw;p.write_text(updated,encoding='utf-8')
p=case/'handoff.md';raw=p.read_text(encoding='utf-8');case_state=re.sub(r'\]\((?!https?://)([^)]+)\)',lambda m:'](../../'+m[1]+')',state);updated,n=re.subn(r'## 当前执行状态[^\n]*\n.*?(?=\n## )',lambda _:case_state,raw,count=1,flags=re.S);assert n==1;assert p.read_text(encoding='utf-8')==raw;p.write_text(updated,encoding='utf-8')
print(json.dumps({'handoff':str(ART/'已批增量4_交付与接管_20261119.md'),'page_sha256':digest,'counts':counts,'published':True},ensure_ascii=False))
