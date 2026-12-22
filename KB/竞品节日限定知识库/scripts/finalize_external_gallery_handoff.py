"""Archive the completed migration; never rebuild or reattach producer media."""
import json
import shutil
from datetime import datetime,timedelta
from pathlib import Path
from gallery_external_media import sha

ROOT=Path(__file__).resolve().parent.parent;ART=ROOT/'美术资产'
CACHE=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117')
E=ART/'网页验收_媒体外置_20261119'
def load(p):
    raw=p.read_bytes()
    return json.loads(raw.decode('utf-16' if raw.startswith((b'\xff\xfe',b'\xfe\xff')) else 'utf-8-sig'))
def write(p,value):p.write_text(json.dumps(value,ensure_ascii=False,indent=2),encoding='utf-8')
assert load(E/'finish-check.json')['passed'] and load(E/'complete-output.txt')['passed']
receipt_path=ART/'图库媒体外置_线上交付_20261119.json';r=load(receipt_path)
assert sha(CACHE/'demo/index.html')==r['page_sha256']
now=datetime.now().astimezone()
r.update(result='PASS',gui_finish='PASS',gui_complete='PASS',completed_at=now.isoformat(),
         finish_check=str(E/'finish-check.json'),complete_output=str(E/'complete-output.txt'),
         disk_D_free_GiB=round(shutil.disk_usage('D:/').free/2**30,2),root_held_devices=0)
write(receipt_path,r)
policy_path=ART/'网页接库_批验收节奏_20261119.json';policy=load(policy_path)
policy.update(last_full_web_regression_at=now.isoformat(),last_full_web_regression_page_sha256=r['page_sha256'],
 full_web_regression_proofs=[p['path'] for p in r['full_web_regression_proofs']],published_batches_since_full_regression=0,
 next_full_web_regression_due_at=(now+timedelta(hours=2)).isoformat(),
 media_delivery_exception={'scope':'gamelab-skin-library_c201 only','authority':'11-19 user19:1x approved; leader19:48 dispatched','mode':'external_lazy','body_limit_bytes':20_000_000,'cold_first_screen_limit_seconds':10,'receipt':str(receipt_path)})
write(policy_path,policy)
queue_path=ART/'网页接库_待接队列_20261119.json';queue=load(queue_path)
queue['last_site_migration']={'at':now.isoformat(),'receipt':str(receipt_path),'new_A_B_C':[0,0,0],'state':'PASS; no producer media reattached'}
write(queue_path,queue)
summary='''本图库媒体外置已上线：页面主体650.22MB→7.38MB；线上冷启动桌面0.505秒／390px视口0.475秒（隔离Chromium、登录stub、无带宽限速），页面主体<20MB、首屏<10秒通过。1598份独立媒体／凭据按需加载，原GIF、MP4、来源和A/B/C分账保留；本地＋线上8组回归及77状态GUI finish/complete通过。此例外仅本图库，其他HTML仍内嵌。'''
doc=f'''# 图库媒体外置：交付与接管（2026-11-19）

图库使用者关心的是能迅速打开并按游戏／类别看清外观，详情可查原资源来源。

{summary}

[在线图库](https://demo.tap4fun.com/gamelab-skin-library_c201/) · [机器回执](图库媒体外置_线上交付_20261119.json) · [GUI凭据](网页验收_媒体外置_20261119/gui-evidence.json)

## 决策与适用范围

- 用户19:1x批准、leader19:48派送，仅此图库免内嵌。原510MB卡顿页后来达到650217683字节；只给内嵌字节加惰性解析仍须先下载整页。现在入口7383824字节，线上平台注入后7384755字节。
- 原图片／GIF和36份原MP4均不转码，文件名带原字节SHA；媒体按key目录落盘，同字节可共用文件，条目绑定保持。1065份图像＋36份MP4＋497份完整动态凭据JSON共1598文件，507159965字节；未删来源字段。497份大组件树改在打开详情时读取，避免近100MB重复凭据占页面主体。
- 列表IntersectionObserver仅在进入视口时赋src；详情GIF展开后加载，MP4播放按钮点击后赋src。筛选／搜索仍用入口元信息，详细凭据异步并回原条目。保留现有公司登录验证；自动测试登录／剪贴板为隔离stub，不代表真实账号登录或真手机网络实测。
- 不用压低原媒体质量解决页面体积；不改LA1002/1005/1013/1017资源GIF优先级，不把LA节选或LastZ地痕近似计完整资源。LastZ旧11封面>3MiB仍是独立缺口，外置例外不豁免封面体积规则。

## 下批复制与替换

1. 唯一网页写者仍为01a1ef08；生产者交已批manifest。先依原接库方法改本批key，不重跑旧归档／接库脚本覆盖后到批准。
2. 构建仍跑`../scripts/build_resource_hub.py`，其`gallery_external_media.py`只在本图库完整目录分支生效；再跑`prepare_skin_demo.py`做安全扫描并沿用登录。输出仍在`D:/gamelab_cache/skin_catalog_8games_20261117/demo/`，图片、GIF、MP4和凭据均在`media/<key>/<sha>.<ext>`，索引为`media-manifest.json`。
3. D盘资源用硬链接避免重复占盘，跨卷才复制；原源件已冻结，禁止原地改写硬链接内容。新文件的SHA变化会产生新URL。D<5GiB只按已批auto直接删除档清理，需确认档仍不删。
4. 发布沿html-deployer重复部署、同公司登录。**先上传本批媒体／凭据及manifest，HTTP取回核对后最后覆盖index.html**，目标必须是`Demo-tap4fun/gamelab-skin-library_c201`，不带clean参数。本轮1598文件以媒体包上传（不含index），再单独发布入口；源包`external-media-20261119.tar.gz`及旧页`before_external_20261119.html`留在D缓存，未删除任何旧缓存。
5. 本地外置版须通过HTTP服务验收（不能再按单文件离线版检验）；`gallery_test_support.py`会为验收器临时服务准确的demo目录并在进程退出时关闭。
6. 批验仍只看新增／改动key；共享加载器改动必须回归全部受影响页。复用`verify_native_gallery.py --check-copy`、`verify_approved_delta4_gallery.py`、`verify_abc_appearance_scope.py --no-gui-write`及新增`verify_external_gallery.py`，各跑local和`--online`。使用新任务inspection与证据目录，避免套旧GUI源码SHA。
7. 新性能项是入口主体<20,000,000字节、无缓存浏览器首屏<10秒，并核对视口外图片无请求、滚入后才请求、详细凭据和MP4按需取。手机首屏为390px浏览器视口，未滚动前卡片在首屏外的0请求是预期。

## 验收与未决

8份机器回执全部PASS，含8游戏×3类别、播放／下载／复制绑定、LA12／LZ11详情／LW雪地2、登录正反及冷启动。1598本地文件SHA逐一通过，线上媒体抽检和完整浏览器回归通过；77个状态截图归档。GUI finish/complete均PASS，源码SHA为`{r['page_sha256']}`。

新增完整外观A0/B0/C0；累计仍A4/B14/C0完整GIF＋A63静图。已批待接队列未因迁移改变，LW首批和DW4补件仍按各窗审查结果；LastZ11旧封面轻量化缺口继续保留。DW/AWM制作仍由01a1f316负责，本窗口不租机／不渲染。本次为全站回归新基线，按每3批或2小时先到者再回归；策略文件只是记录，不代表有后台定时任务。

入口：[原资源接管](原资源动态还原_接管.md) · [待接与缺口](网页接库_待接队列_20261119.json) · [批验节奏](网页接库_批验收节奏_20261119.json)。
'''
(ART/'图库媒体外置_交付与接管_20261119.md').write_text(doc,encoding='utf-8')
handoff=ART/'原资源动态还原_接管.md';text=handoff.read_text(encoding='utf-8')
marker='<!-- external-media-delivery -->'
assert marker not in text,'Do not rewrite a completed handoff blindly'
text=text.replace('# 原资源动态还原：接管入口\n','# 原资源动态还原：接管入口\n\n'+marker+'\n## 媒体外置当前执行状态（'+now.strftime('%m月%d日%H:%M')+'）\n\n'+summary+'\n\n[交付与后续批次方法](图库媒体外置_交付与接管_20261119.md) · [8组及GUI机器回执](图库媒体外置_线上交付_20261119.json)。\n<!-- /external-media-delivery -->\n',1)
text=text.replace('最近一次全站基线是增量4的六组通过证据','最近一次全站基线是媒体外置后的8组通过证据，增量4六组为迁移前历史')
text=text.replace('## 当前执行状态（11月19日21:08）','## 迁移前已批资源快照（11月19日21:08）')
handoff.write_text(text,encoding='utf-8')
for path in [ROOT/'README.md',ROOT/'进度.md']:
    text=path.read_text(encoding='utf-8');head,tail=text.split('\n',1)
    assert marker not in text
    block='\n'+marker+'\n**图库媒体外置已全验上线：** 650MB→7.38MB，线上首屏桌面0.505s／390px视口0.475s（隔离Chromium＋登录stub）；仅本图库允许媒体独立文件与视口懒加载，其他HTML仍内嵌。[网页](https://demo.tap4fun.com/gamelab-skin-library_c201/) · [交付及接管](美术资产/图库媒体外置_交付与接管_20261119.md) · [8组回归与GUI凭据](美术资产/图库媒体外置_线上交付_20261119.json)。无新增A/B/C、未重接LA12／雪地2。\n<!-- /external-media-delivery -->\n'
    path.write_text(head+'\n'+block+tail,encoding='utf-8')
print(json.dumps({'result':'PASS','receipt':str(receipt_path),'page_sha256':r['page_sha256'],'proofs':8,'views':r['gui_views'],'disk_D_free_GiB':r['disk_D_free_GiB'],'next_full_due':policy['next_full_web_regression_due_at']},ensure_ascii=False))
