"""Close only this published batch; preserve full-regression baseline/counters."""
import json,shutil
from datetime import datetime
from pathlib import Path
from gallery_external_media import sha
R=Path(__file__).resolve().parent.parent;A=R/'美术资产';C=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117');E=A/'网页验收_LW6与LZ轻量11_20261119'
def load(p):
 b=p.read_bytes();return json.loads(b.decode('utf-16' if b.startswith((b'\xff\xfe',b'\xfe\xff')) else 'utf-8-sig'))
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
assert load(E/'finish-check.json')['passed'] and load(E/'complete-output.txt')['passed']
path=A/'LW6与LastZ轻量11_线上交付_20261119.json';d=load(path);assert sha(C/'demo/index.html')==d['page_sha256']
now=datetime.now().astimezone();d.update(result='PASS',gui_finish='PASS',gui_complete='PASS',completed_at=now.isoformat(),disk_D_free_GiB=round(shutil.disk_usage('D:/').free/2**30,2),root_devices=0)
d['approval_provenance']={'leader2200':'C:/ADHD_agent/CodexDispatch/drafts/20261119_2200_夜班_LW改用修订.md','leader2215':'C:/ADHD_agent/CodexDispatch/drafts/20261119_2215_夜班_接库LZ轻量封面.md','frozen_SHA':str(E/'attachment.json'),'producer_manifest_unchanged':True}
write(path,d)
queue_path=A/'网页接库_待接队列_20261119.json';q=load(queue_path)
lw_keys={k for k in d['keys'] if k.startswith('last_war-')}
q['awaiting_review']=[row for row in q['awaiting_review'] if not(row['game']=='Last War' and set(row['keys'])==lw_keys)]
q.update(observed_at=now.isoformat(),awaiting_review_batches=len(q['awaiting_review']))
q['completed_in_order'] += [{'delivery':'LW修订首批6外观10配置','state':'已上线；leader2200批，南瓜节选/完整10秒详情分别标注'}, {'delivery':'LastZ11轻量封面','state':'已上线；leader2215批，旧长版转详情，既有地痕近似不动'}]
gap=q['existing_cover_lightening_gaps'];gap.update(count=0,resolved_count=11,state='已解决：leader2215批准的11轻量封面已替换；原长版仅详情，效果缺口仍保留',current_max_MiB=2.559,receipt=str(path));gap['historical_ids']=gap.pop('ids',gap.get('historical_ids',[]));gap['prior_max_MiB']=gap.pop('max_MiB',gap.get('prior_max_MiB'))
q['last_accepted_batch']={'receipt':str(path),'at':now.isoformat(),'new_qualified_A_B_C':[6,0,0],'changed_keys':21};write(queue_path,q)
policy_path=A/'网页接库_批验收节奏_20261119.json';policy=load(policy_path)
assert policy.get('last_incremental_page_sha256')!=d['page_sha256'],'Batch already counted'
policy['published_batches_since_full_regression']+=1;policy.update(last_incremental_at=now.isoformat(),last_incremental_page_sha256=d['page_sha256'],last_incremental_receipt=str(path),AWM_effects_producer='D（19:56派送；本窗不接回）')
write(policy_path,policy)
summary='LW修订10配置／6种原粒子动态主城已上线，永久／限时同外观合并；南瓜6秒原速节选作封面、完整10秒区间留详情。Last Z11款轻量封面已替换旧超3MiB封面，原30fps长版及原地痕近似均留详情，其余4封面不动。'
doc=f'''# 夜班批次：LW修订6外观＋Last Z轻量11（2026-11-19）

使用者关心新增哪些可看的外观、原效果缺口是否说清、网页是否能正常使用。

{summary}

[图库](https://demo.tap4fun.com/gamelab-skin-library_c201/) · [机器回执](LW6与LastZ轻量11_线上交付_20261119.json) · [首中帧接触表](审查接触表/20261119/LW修订6与LZ轻量11_首中帧.png)

## 已交与分账

- 本批新增合格A6／B0／C0；A按10条配置、6个原world根记账，永久／限时不增外观数。累计A10／B14／C0资源GIF，A静图63（含默认雪地17001单列默认1）；17001 `is_default`、`default_acquisition`、`acquisition_classification=default`均保留，非默认新增不计它。
- LW10007、10010、15005/6、15007/8、15012/13、15014/15：来自精确原DLC world根、原Shader和原生PS，原45度/FOV10。中性原通道宿主不等于原URP全场景／后处理；6份渲染帧MP4在详情明确“非原客户端实拍”，未混入LA36段实拍统计。
- 南瓜封面只有6秒，标签与卡片均明确节选，完整10秒原发射器区间另挂。五款其他原发射器5秒区间；不凑LCM，不宣称随机粒子逐像素回相。原PNG帧ZIP继续在生产者归档，来源JSON可定位原件。
- Last Z本次只是默认样例11封面的轻量替换，不加非默认B数量。旧原30fps本体GIF作为独立详情可下载，11地痕近似详情不变；原Trail宿主未等价、50016原41PS待补均未变成通过。旧11封面体积缺口已关闭，原效果缺口未关闭。

## 审批与方法

以leader2200修订单和2215轻量封面单为准；两份原文与制作manifest及50份输入SHA在`网页验收_LW6与LZ轻量11_20261119/attachment.json`冻结。接库读取时制作manifest仍写pending/ready=false，后续生产者可补审批元信息；当前状态看来源清单修订核对回执。未改制作窗口文件，以网页侧来源凭据保存后到授权，不把所有后续候选自动放行。后续必须同时归档不可变清单完整字节，不能只存源路径和SHA。

接库工具是`../scripts/attach_lw_lz_approved_batch.py`（默认只预演，显式CAS --apply；本批已执行，不再重跑），编码来源补证为`bind_lz_light_cover_provenance.py`，原图和原动作证据不被轻量媒体替代。下批按新manifest生成新附件合同；不要重跑旧delta4附件器回退LZ轻量封面。

本图库继续独立媒体文件＋视口懒加载。原详情面板新增按MIME区分GIF／渲染帧MP4，MP4仅展开后加载、保留原SHA，不能改写成原客户端录屏。安全检查同时限定MP4扩展名和video/mp4 MIME。媒体增量计划只上传新27文件、57,753,869字节，先媒体后入口，无clean／删除操作；未触碰AWM、Unity或项目仓。

## 验收与接管

本批local／online逐21key复制资源名、48媒体SHA、下载／原长版／视频播放通过；LA12／LW雪地2共享详情回归、登录正反、390px与性能通过。4份PASS凭据、14状态GUI finish/complete已过；首中帧表亲眼复核主体完整，手机截图恢复对话框顶部后主体完整可见。页面本体{d['page_bytes']}字节，线上平台注入后7,600,154字节；冷启动桌面0.522秒／390px0.462秒（隔离Chromium、登录／剪贴板stub、未限带宽），<20MB／<10秒通过。

后续接库继续每批只验改动key；本次算全站基线后的第{policy['published_batches_since_full_regression']}批，不重置00:28时间门。DW4款r2补件仍待审，不记合格完成；已批待接0批。夜班01a1ef08仍只接库／网页／批验，AWM特效交D，设备0。D盘观察余量{d['disk_D_free_GiB']}GiB；本窗口未执行新的清盘或删除。
'''
(A/'LW6与LastZ轻量11_交付与接管_20261119.md').write_text(doc,encoding='utf-8')
marker='<!-- lw-lz-night-batch -->'
for p in [A/'原资源动态还原_接管.md',R/'README.md',R/'进度.md']:
 text=p.read_text(encoding='utf-8');assert marker not in text
 title,tail=text.split('\n',1);prefix='' if p.parent==A else '美术资产/'
 block='\n'+marker+'\n**当前夜班已上线（'+now.strftime('%H:%M')+'）：** '+summary+' 本批新增合格A6/B0/C0；累计A10/B14/C0资源GIF＋A63静图（17001默认另记）。页面7.60MB，线上首屏桌面0.522s／390px0.462s（隔离测试）；21key增量check-copy、共享回归及GUI全部PASS。[交付与复用]('+prefix+'LW6与LastZ轻量11_交付与接管_20261119.md) · [机器凭据]('+prefix+'LW6与LastZ轻量11_线上交付_20261119.json)。当前已批待接0、DW4补件待审；本窗不租机、不渲染。\n<!-- /lw-lz-night-batch -->\n'
 text=title+'\n'+block+tail
 text=text.replace('## 媒体外置当前执行状态（11月19日22:28）','## 上批：媒体外置基线（11月19日22:28）')
 text=text.replace('另有LW首批10配置6外观待审（具体自检状态看manifest）、DW4款r2补件候选待审','LW修订首批6外观10配置已上线；另有DW4款r2补件候选待审')
 text=text.replace('LW首批与DW4补件待审','LW修订首批已上；DW4补件仍待审')
 p.write_text(text,encoding='utf-8')
listing=A/'LA_真机展示/原客户端续取证/已验实拍清单_20261119.md';text=listing.read_text(encoding='utf-8');title,tail=text.split('\n',1)
listing.write_text(title+'\n\n'+marker+'\n本批网页接库新增原客户端实拍0，LA仍36段；新增LW6份原资源渲染帧视频明确“非原客户端实拍”，未计入本表。LA12封面节选与四资源GIF优先级、雪地2默认分账复核通过。新版网页按需加载，来源与实拍字节保留；当前凭据见[批次回执](../../LW6与LastZ轻量11_线上交付_20261119.json)。\n<!-- /lw-lz-night-batch -->\n'+tail,encoding='utf-8')
print(json.dumps({'result':'PASS','new_A_B_C':[6,0,0],'light_covers':11,'gui_views':d['views'],'pending_review':q['awaiting_review_batches'],'disk_D_GiB':d['disk_D_free_GiB'],'receipt':str(path)},ensure_ascii=False))
