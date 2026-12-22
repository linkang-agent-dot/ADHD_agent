import json,shutil
from datetime import datetime
from pathlib import Path
from gallery_external_media import sha
R=Path(__file__).resolve().parent.parent;A=R/'美术资产';C=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117');E=A/'网页验收_LW第二批7_20261119'
def load(p):
 b=p.read_bytes();return json.loads(b.decode('utf-16' if b.startswith((b'\xff\xfe',b'\xfe\xff')) else 'utf-8-sig'))
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
assert load(E/'finish-check.json')['passed'] and load(E/'complete-output.txt')['passed']
p=A/'LW第二批7外观_线上交付_20261119.json';d=load(p);assert d['page_sha256']==sha(C/'demo/index.html')
now=datetime.now().astimezone();d.update(result='PASS',gui_finish='PASS',gui_complete='PASS',completed_at=now.isoformat(),disk_D_free_GiB=round(shutil.disk_usage('D:/').free/2**30,2),root_devices=0)
d['published_at']=datetime.fromtimestamp((E/'index-upload-response.json').stat().st_mtime).astimezone().isoformat();write(p,d)
queue_path=A/'网页接库_待接队列_20261119.json';q=load(queue_path);q['observed_at']=now.isoformat();q['completed_in_order'].append({'delivery':'LW第二批10配置7外观','state':'已上线；23:48派送，含10011，永久/限时同根合并；源清单完整字节归档'})
q['last_accepted_batch']={'receipt':str(p),'at':now.isoformat(),'new_qualified_A_B_C':[7,0,0],'changed_keys':10};write(queue_path,q)
policy_path=A/'网页接库_批验收节奏_20261119.json';policy=load(policy_path);assert policy.get('last_incremental_page_sha256')!=d['page_sha256']
policy['published_batches_since_full_regression']+=1;policy.update(last_incremental_at=now.isoformat(),last_incremental_page_sha256=d['page_sha256'],last_incremental_receipt=str(p));write(policy_path,policy)
doc=f'''# LW第二批：10配置／7外观接库与接管（2026-11-19）

使用者关心的是新上哪些可看的外观，以及封面节选、完整动作和原效果限制能否分清。

已上线：[图库](https://demo.tap4fun.com/gamelab-skin-library_c201/) · [机器回执](LW第二批7外观_线上交付_20261119.json) · [首中帧接触表](审查接触表/20261119/LW第二批7外观_网页首中帧.png)。新增A7／B0／C0，累计A17／B14／C0资源GIF＋A63静图（含默认雪地17001另记1）。

## 本批范围和边界

10011火鸡花车、10013螺旋要塞、15001/2统御圣所、15003/4灭世古堡、15009/10天龙御所、10016喵星音浪、15011摇滚之王。永久／限时同root同媒体合并，10条配置只计7外观。10011先前仅获leader23:25批准，之前未上网页，本批按实际新增只计一次。

原world／SimpleAnimation.Default／原辅助控制器及原生PS、原45度/FOV10机位保留。中性原通道宿主不是原URP全场景／后处理等价；原帧合成MP4均明确非原客户端实拍。10011已获接受的单纸屑边缘warning保留，不据此重录或扩大成主体缺件。

封面≤3MiB、≤6秒；除天龙御所2.67秒完整区间外均为6秒原速节选，详情分别保留11.13／24／21.33／10／2.67／16.67／11秒原生区间和原帧MP4。统御圣所原9999秒持续发射器保持不改，完整Default及有限发射器区间已展示，不把21.33秒说成全部9999秒粒子严格回相。

## 决策及下批复用

- `attach_native_city_batch.py`为本次明确批准范围的附件模板，当前固定23:48批准及本批10个ID；**不能拿这份批准自动放行其他批**。下批须换新批准范围。只改overlay，CAS写入；原source_manifest完整字节按SHA归档在本任务`inputs/`后再使用，不再只记可变原路径。
- 原展示资格增加“已批原Default／有限发射器展示区间”标记，未伪造`full9999s`或完整原客户端等价；仍严格区分A／B／C。核心三类矩阵已经重算。
- 原资源节选提示改为读取真实封面／详情时长和区间类型；旧南瓜10秒提示及LA真机节选提示已回归，未把所有新条目硬写10秒。
- 外置媒体只上传新增20文件、79,965,077字节，先媒体后入口，未清站点／删缓存。本页现{d['page_bytes']}字节，线上平台注入后8,078,379字节；冷首屏桌面0.535秒／390px0.537秒（隔离Chromium、登录／剪贴板stub、无带宽限速），<20MB／<10秒通过。
- 验收用`verify_native_city_batch.py --evidence-dir ...`及`--online`，本批逐10key复制／下载／20媒体SHA／原生视频播放通过；旧批共享标签／详情回归及性能通过，共4份机器PASS、14个GUI状态。GUI finish／complete均PASS。

## 后续

唯一网页写者仍01a1ef08，设备0／不渲染，AWM不接回。待接以新批准为准，DW4补件仍待审。本批为22:28全站基线后的第{policy['published_batches_since_full_regression']}批；到00:28时间门或满3批先到即全站回归，本轮按增量key验收，不冒称新全站回归。D盘观察余{d['disk_D_free_GiB']}GiB；本窗口无新删除操作。原source manifest后补审批时不覆盖本批不可变快照；媒体若修订须新SHA／新批接库。
'''
(A/'LW第二批7外观_交付与接管_20261119.md').write_text(doc,encoding='utf-8')
marker='<!-- lw-native-city-batch2 -->'
summary='LW第二批10配置／7外观已上线（含火鸡花车）；永久／限时同root合并，原速节选封面与完整原展示区间分挂，9999秒持续发射器限制保留。新增A7/B0/C0；累计A17/B14/C0资源GIF＋A63静图。10key增量check-copy、共享回归及14状态GUI PASS；页面8.08MB，线上冷首屏桌面0.535s／390px0.537s（隔离测试）。'
for path in [A/'原资源动态还原_接管.md',R/'README.md',R/'进度.md']:
 text=path.read_text(encoding='utf-8');assert marker not in text;head,tail=text.split('\n',1);prefix='' if path.parent==A else '美术资产/'
 block='\n'+marker+'\n**当前接库状态（'+now.strftime('%m月%d日%H:%M')+'）：** '+summary+'[交付与下批方法]('+prefix+'LW第二批7外观_交付与接管_20261119.md) · [机器凭据]('+prefix+'LW第二批7外观_线上交付_20261119.json)。\n<!-- /lw-native-city-batch2 -->\n'
 path.write_text(head+'\n'+block+tail,encoding='utf-8')
listing=A/'LA_真机展示/原客户端续取证/已验实拍清单_20261119.md';text=listing.read_text(encoding='utf-8');head,tail=text.split('\n',1)
listing.write_text(head+'\n\n'+marker+'\nLW第二批7种原资源渲染帧视频已挂详情，均非原客户端实拍，不加本表计数；LA仍36段，原GIF优先级与来源字节不变。[当前批凭据](../../LW第二批7外观_线上交付_20261119.json)。\n<!-- /lw-native-city-batch2 -->\n'+tail,encoding='utf-8')
print(json.dumps({'result':'PASS','new_A_B_C':[7,0,0],'totals':d['totals'],'receipt':str(p),'D_GiB':d['disk_D_free_GiB'],'published_since_full':policy['published_batches_since_full_regression'],'full_due':policy['next_full_web_regression_due_at'],'completed_at':now.isoformat()},ensure_ascii=False))
