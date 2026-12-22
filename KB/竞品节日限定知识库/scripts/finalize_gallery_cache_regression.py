import json,shutil
from datetime import datetime,timedelta
from pathlib import Path
from gallery_external_media import sha
A=Path(__file__).resolve().parent.parent/'美术资产';E=A/'网页验收_媒体缓存迁移_20261120';P=A/'图库媒体缓存迁移_无删除_20261120.json'
def load(p):
 b=p.read_bytes();return json.loads(b.decode('utf-16' if b.startswith((b'\xff\xfe',b'\xfe\xff')) else 'utf-8-sig'))
assert load(E/'finish-check.json')['passed'] and load(E/'complete-output.txt')['passed'];d=load(P);now=datetime.now().astimezone()
d.update(phase='PASS',gui_finish='PASS',gui_complete='PASS',completed_at=now.isoformat(),free_GiB={v:round(shutil.disk_usage(v+':/').free/2**30,2) for v in ['C','D']});P.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
policy_path=A/'网页接库_批验收节奏_20261119.json';policy=load(policy_path)
policy.update(last_full_web_regression_at=now.isoformat(),last_full_web_regression_page_sha256=d['index_sha256_before'],full_web_regression_proofs=[p['path'] for p in d['runtime_proofs']],published_batches_since_full_regression=0,next_full_web_regression_due_at=(now+timedelta(hours=2)).isoformat(),served_media_backing=d['backing'],storage_migration_receipt=str(P));policy_path.write_text(json.dumps(policy,ensure_ascii=False,indent=2),encoding='utf-8')
doc=f'''# 图库媒体缓存：无删除迁移与全站回归（2026-11-20）

目标是继续接库时不触及D盘5GiB阈值，同时原URL和原资源字节不变。

当前缓存真实位置：`{d['backing']}`。原D缓存`skin_catalog_8games_20261117/media`和`demo/media`改为指向此位置的目录连接；原两棵D目录均完整保留为各自同级`media_before_C_backing_20261120`。原源GIF／MP4／PNG／配置和3份旧上传tar均未删，删除数0。源D目录在改名前已全量复制到C并逐文件验SHA，切换后1645个文件再核SHA一致，HTML与公开URL均未改变。

后续builder继续读写原D逻辑路径即可，原C生产者文件会在同卷硬链接或复制进C媒体缓存，不再新增占用D盘。**不要把目录连接当重复目录删，也不要递归清理其真实C目标。** 下次需迁移须先验副本及备份、核路径归属，再切连接；保留旧D备份是否删除必须另获授权。

上传继续用按文件列表的增量tar（逐文件读入真实字节，不上传目录连接本身）；tar临时文件放当前KB任务目录的C盘，或用已验证的二进制流上传，不在D新增大包。旧D备份保持历史，不代表新批会再写进备份。其他窗口不写网页数据。

全站本地／线上native --check-copy、8游戏×3类别、LA/LZ/LW既有增量回归，以及迁移后本地／线上按需加载和登录正反，合计8组PASS；77状态GUI finish／complete通过。网页仍A17/B14/C0资源GIF＋A63静图，存储迁移新增外观0、未部署新HTML。[机器回执](图库媒体缓存迁移_无删除_20261120.json) · [GUI记录](网页验收_媒体缓存迁移_20261120/gui-evidence.json)。

本次更新全站基线为{now.isoformat()}，下一次3批或{policy['next_full_web_regression_due_at']}先到回归。策略仅记录流程，不是后台定时任务。LW后半48批准与源清单56的范围核对独立进行；本操作不把新增8款变成获批。
'''
(A/'图库媒体缓存迁移_接管_20261120.md').write_text(doc,encoding='utf-8')
p=A/'原资源动态还原_接管.md';text=p.read_text(encoding='utf-8');marker='<!-- gallery-cache-C-backing -->';assert marker not in text;head,tail=text.split('\n',1)
text=head+'\n\n'+marker+'\n**媒体存储（'+now.strftime('%m月%d日%H:%M')+'）：** 媒体缓存实际在C盘本窗口目录，原D的media路径通过目录连接保持有效；两棵原D目录均留同级备份，未删原件或tar。上传大包放C盘任务目录，勿删连接或递归清其C目标。[位置与回退方法](图库媒体缓存迁移_接管_20261120.md)。全站8组／77状态GUI已通过并更新基线；新增A/B/C=0，LW后半48范围待核独立处理。\n<!-- /gallery-cache-C-backing -->\n'+tail;p.write_text(text,encoding='utf-8')
print(json.dumps({'result':'PASS','files':d['files'],'deletions':0,'full_regression_proofs':8,'GUI_views':77,'free_GiB':d['free_GiB'],'full_next_due':policy['next_full_web_regression_due_at']},ensure_ascii=False))
