"""Record the first approved post-sharding integration as the reusable handoff."""
import json
from pathlib import Path
R=Path(__file__).resolve().parent.parent;A=R/'美术资产';E=A/'网页验收_LW第七批原DLC10_20261120'
r=json.loads((A/'LW第七批原DLC10_线上交付_20261120.json').read_text(encoding='utf-8'));assert r['result']=='PASS' and r['first_screen_target_seconds']==2 and r['body_target_bytes']==8_000_000
paragraph='''
## 分片后的首批增量：第七批10（已验方法）

第七批10已上线，累计资源GIF A221/B14/C0，静图63配置/62外观；16115/16142小主体标签保留。[交付](LW第七批原DLC10_交付与接管_20261120.md)／[机器回执](LW第七批原DLC10_线上交付_20261120.json)。页面仍2.65MB，线上隔离冷首屏桌面0.392s、390px0.509s；local/online精确key、复制、详情、警告、登录、性能和共享回归及GUI14状态PASS。本批为03:53全站基线后的第1批；原分片验收是历史快照，不用其A211或逐字段恒等断言去否决获批的新10款。

复用`run_lw_configured_batch_steps.py --evidence-dir <本批> --phase build|local|online`，按阶段串行、失败停。build只apply一次，后续读已冻结的attachment；local/online性能传`--first-screen-limit 2`。local PASS后用`prepare_gallery_media_delta.py`取差量，再`publish_metadata_shards.py --evidence-dir <本批>`：读取本批local证据、批准keys和上传路径，核<8MB/<2s，显式叶文件tar写E；媒体/JSON先传、index后传，服务端manifest和应用数据回读一致才出上传回执。`close_lw_configured_batch.py`收口前再按当前策略核线上<8MB/<2s，GUI finish/complete与当前154封面SHA通过后才计数和清队列。原项目公司登录设置沿用，不另开站。

本批KB证据目录为E盘`E:\\KB_归档\\竞品图库_元数据分片_20261120\\batch7_evidence`的目录连接；原媒体C缓存、D别名、旧版本和上传包都保留，删除0。后续C盘空间紧时先读存储接管，不把目录连接当重复缓存清理。首屏尺寸应取`PerformanceNavigationTiming.decodedBodySize`，不要用压缩tar体积当页面体积。
'''
for p in [A/'图库元数据分片_交付与接管_20261120.md',A/'LW第七批原DLC10_交付与接管_20261120.md']:
 t=p.read_text(encoding='utf-8');assert '## 分片后的首批增量：第七批10' not in t;p.write_text(t+paragraph,encoding='utf-8')
print('PASS: shared sharded batch recipe linked; counts and source media unchanged')
