"""Close GUI acceptance and publish the current handoff without changing totals."""
import json,shutil,subprocess,sys
from datetime import datetime,timedelta
from pathlib import Path
from gallery_external_media import sha
S=Path(__file__).resolve().parent;R=S.parent;A=R/'美术资产';E=A/'网页元数据分片_20261120'
SID='01a1ef08-691e-78f2-a20e-5c4421016f27';GUI=Path(r'C:\ADHD_agent\KB\方法论\tools\gui_sop.py')
T=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117\demo\index.html')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
def prepend(p,marker,text):
 old=p.read_text(encoding='utf-8-sig');assert marker not in old,p
 first,sep,rest=old.partition('\n')
 p.write_text(first+'\n\n<!-- '+marker+' -->\n'+text+'\n<!-- /'+marker+' -->\n'+rest,encoding='utf-8')
def main():
 r=read(E/'acceptance.json');assert r['result']=='RUNTIME_PASS_GUI_PENDING' and sha(T)==r['page_sha256']
 for proof in r['proofs']:assert sha(proof['path'])==proof['sha256'] and read(Path(proof['path']))['result']=='PASS'
 checks={}
 for name,args in [('finish',['check','--manifest',str(E/'gui-evidence.json'),'--phase','finish']),('complete',['complete','--session-id',SID])]:
  p=subprocess.run([sys.executable,'-X','utf8',str(GUI),*args],capture_output=True,encoding='utf-8');assert p.returncode==0,p.stdout+p.stderr
  checks[name]=json.loads(p.stdout)
  assert checks[name].get('passed') is True,checks[name]
 now=datetime.now().astimezone();due=now+timedelta(hours=2)
 disks={k:round(shutil.disk_usage(k+':/').free/2**30,3) for k in ['C','D','E']}
 r.update(result='PASS',accepted_at=now.isoformat(),gui_finish=checks['finish'],gui_complete=checks['complete'],free_GiB=disks,devices=0,renderers=0,deleted_files=0)
 write(E/'acceptance.json',r);receipt=A/'图库元数据分片_线上交付_20261120.json';write(receipt,r)
 policy=A/'网页接库_批验收节奏_20261119.json';d=read(policy)
 d.update(last_full_web_regression_at=now.isoformat(),last_full_web_regression_page_sha256=r['page_sha256'],full_web_regression_proofs=[v['path'] for v in r['proofs']],published_batches_since_full_regression=0,next_full_web_regression_due_at=due.isoformat(),last_architecture_receipt=str(receipt))
 d['media_delivery_exception'].update(metadata_mode='viewport_cards_lazy_details_v1',metadata_authority='LEADER_DISPATCH 2026-11-20 03:06',body_target_bytes=8_000_000,metadata_receipt=str(receipt),metadata_backing=r'E:\KB_归档\竞品图库_元数据分片_20261120\metadata')
 write(policy,d)
 p=A/'LW后半154_当前封面清单_20261120.json';d=read(p);d.update(current_page_sha256=r['page_sha256'],last_site_receipt=str(receipt),last_metadata_sharding_receipt=str(receipt));write(p,d)
 queue=read(A/'网页接库_待接队列_20261119.json');assert queue['approved_pending_keys']==0
 desktop,mobile=r['performance'];when=now.strftime('%m月%d日%H:%M')
 text=f'''**当前执行状态（{when}）：元数据分片已上线并全验。** 页面主体18.13MB→2.65MB；桌面冷首屏{desktop['cold_first_screen_seconds']}s、390px {mobile['cold_first_screen_seconds']}s（隔离Chromium、公司登录/剪贴板stub，非真实账号/手机带宽）。HTML只留游戏×类型计数与可搜索索引，当前页12卡元数据按需取，完整来源/长版/视频信息开详情才取；GIF/MP4媒体字节不变。本轮新增A0/B0/C0，累计资源GIF A211/B14/C0，静图63配置/62外观；LW后半154/172及18阻塞、14次封面更新均保留。10组本地/线上检查、GUI85状态finish/complete PASS；审查工具已适配并可读1407条/14组。已批待接0，DW4候选仍待审。本窗设备0、渲染0、删除0。全站基线已重置，下次第3批或{due.isoformat()}先到回归（无后台定时任务）。[接管与实现](美术资产/图库元数据分片_交付与接管_20261120.md) · [回执](美术资产/图库元数据分片_线上交付_20261120.json)。以下较早状态为历史。'''
 for p in [R/'README.md',R/'进度.md']:prepend(p,'metadata-shards-current',text)
 prepend(A/'原资源动态还原_接管.md','metadata-shards-current',text.replace('(美术资产/','('))
 standard='''## 元数据分片（11-20 03:06 leader 派送，本图库专用）

首屏只留游戏×类型计数和可搜索轻索引，当前页卡片元数据按需加载；完整来源凭据、详情媒体清单按key独立JSON，打开详情才读取。每页12张，媒体仍仅进入视口/展开/播放后加载。分片用内容SHA命名并回读核验；新分片先传、HTML最后传，旧媒体/旧分片保持，不自行清理。

硬门槛仍为主体<20MB、冷首屏<10秒，目标主体<8MB。本轮2.65MB，详情不提前请求MP4，未登录不取元数据分片；失败须有可重试入口。保留完整字段和source/evidence/SHA，不以删来源信息换体积。仅c201图库可用此例外。读取当前全量数据须用`gallery_test_support.load_gallery_payload`，不要把HTML里的轻索引当完整详情；leader审查工具已兼容。

[已验实现、维护与回执](图库元数据分片_交付与接管_20261120.md)。下文标准和末尾Timeline高光取段规则保持。'''
 p=A/'外显预览_审查合格标准.md';before=p.read_text(encoding='utf-8-sig');assert '## 变身/Timeline 循环的封面取段' in before
 prepend(p,'metadata-shards-standard',standard)
 assert p.read_text(encoding='utf-8').endswith(before.partition('\n')[2])
 handoff=f'''# c201图库元数据分片：交付与接管

[在线图库](https://demo.tap4fun.com/gamelab-skin-library_c201/)已按原公司登录设置更新。主体由18,127,236字节降到{r['source_bytes']:,}字节；服务端添加页脚后{r['remote_body_bytes']:,}字节。线上桌面/390px冷首屏分别{desktop['cold_first_screen_seconds']}s/{mobile['cold_first_screen_seconds']}s，测量用隔离Chromium，auth/clipboard stub，无限速；不冒充真实账号/真手机性能。

## 决策与边界

游戏×来源类型和A/B/C进度在HTML轻索引中，搜索/筛选不必下载全量详情。每key卡片JSON只在当前12张卡片需要时取；每key完整详情JSON点击才取。大图仍进视口加载，长版/MP4展开或播放才取。选择12张而非40张是为控制首屏请求量；原视觉布局、同外观合并、默认分账和完整来源保持。没有把全量JSON改成一个新的首屏请求，也没有压缩/重录媒体来达标。

3349条记录逐字段与分片前比对一致，1690个媒体引用不变；A211/B14/C0资源GIF，静图63配置/62外观。LW154当前封面SHA及14次封面更新、18阻塞不接、全部旧全长与来源警告保持。原客户端参考仍36段，和资源渲染MP4分开。来源凭据下载补上了已有的cover_replacement_proof字段，能分别审计封面和保留全长的不同渲染来源。

## 维护链

- `scripts/gallery_metadata_shards.py`：从完整builder payload生成轻索引、卡片与详情JSON；在现有源映射里加入字段后，全字段会进对应详情。保留按game/kind/id的索引，不能把未审来源接成已批。
- `scripts/gallery_external_media.py`：原媒体仍在C；仅`media/metadata/*.json`目录连接允许指向登记的E盘目录，其他媒体路径不放宽。所有分片URL有内容SHA，客户端回读核验。
- `scripts/appearance_gallery.html.template`：ensureRecords/ensureCards负责同源、登录后、可重试加载；保留byId与同图aliases，避免过滤/分页/详情竞态。卡片/详情分别有失败重试。
- `scripts/gallery_test_support.py`的`load_gallery_payload(page)`是当前全量审计入口；旧的直接读resource-data方式只能得到轻索引。`wait_gallery_ready(page)`供异步筛选后的验收使用。当前native/ABC/delta/增量LW/performance和leader审查工具已适配；早期已废弃的内嵌HTML审计脚本不作为当前验收入口。
- 常规接库仍按冻结批准key及SHA改源overlay，再`build_eight_skin_catalog.py`→`build_resource_hub.py`→`prepare_skin_demo.py`，本地验收后`prepare_gallery_media_delta.py`列新增文件。显式叶文件列表tar放E，媒体/JSON先传、同URL index最后传；不得用clean，不删除旧hash资源。
- 架构回归入口`run_metadata_sharding_regression.py [--online]`串行native --check-copy、ABC、既有增量、性能；分片专项`verify_metadata_sharding.py [--online]`验字段恒等、首屏只取12卡、零详情/MP4、全局搜索/翻页/分类、卡片/详情重试、未登录零分片及凭据下载。该专项固定本轮3349/211/14/0是迁移快照，今后接新批不要拿它的旧总数判新批失败；常规增量用对应已批keys与新的总账。

## 存储与产物

- KB入口`美术资产/网页元数据分片_20261120/`实际为E盘evidence目录连接；旧C目录完整保留为`网页元数据分片_20261120_before_E_backing`。`网页媒体缓存_01a1ef08/media/metadata`实际指向`E:\\KB_归档\\竞品图库_元数据分片_20261120\\metadata`；D两个原media别名沿用该连接。目录连接不是重复缓存，禁止直接递归清理。
- [迁移前后位置/SHA/删除0回执](网页元数据分片_20261120/storage-layout.json)；[发布回执](网页元数据分片_20261120/deployment.json)；原媒体仍C，其余旧备份位置见[缓存接管](图库媒体缓存迁移_接管_20261120.md)。本轮上传tar在`{read(E/'deployment.json')['archive']}`，保留不清理。
- **FINAL**：[本轮总回执](图库元数据分片_线上交付_20261120.json)、10个验证JSON、GUI85状态、review-tool-compatibility.json。`before/`为只读历史基线，不是待发布入口；`review-tool-smoke/`仅证明工具可读，leader判定仍留空，不自动批准图。
- 后续更新本页或主接管时按当前状态覆盖入口，历史正文保留。标准末尾Timeline高光取段规则、封面≤6秒/3MiB和小主体警告均保留。

## 下一步

已批待接0，DW4候选仍待leader审查；新批来后只有01a1ef08统一写网页和批验。全站基线{now.isoformat()}，下一次第3批或{due.isoformat()}先到执行。无后台调度。设备0、渲染0、删除0；收口C/D/E余量GiB：{disks}。
'''
 (A/'图库元数据分片_交付与接管_20261120.md').write_text(handoff,encoding='utf-8')
 prepend(A/'图库媒体缓存迁移_接管_20261120.md','metadata-E-backing-current','**元数据分片后的当前存储：** 仅`media/metadata`新增E盘目录连接，原GIF/MP4仍C；本轮证据也落E并保留KB连接，旧C证据目录完整保留。页面已2.65MB，不再沿用下文18.13MB历史状态。跨卷证据缓存可复制并核SHA，同卷才用硬链接；当前浏览器验收仍必须重跑。[唯一维护入口](图库元数据分片_交付与接管_20261120.md)。')
 print(json.dumps({'result':'PASS','receipt':str(receipt),'GUI_views':r['gui_views'],'next_full_regression':due.isoformat(),'free_GiB':disks},ensure_ascii=False))
if __name__=='__main__':main()
