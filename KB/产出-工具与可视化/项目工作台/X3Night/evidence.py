from night import *
from objects import tree,blobs,BASE
import csv,collections
d=B/'trial/2026-12-17'
v=get(d/'assets-check/scan.json');sha=v['sha'];root=d/'assets-check'
t=tree(sha)
rows=list(csv.DictReader(open(root/'视频直引.csv',encoding='utf-8-sig')))
proof=[];want={i['预制体'] for i in rows}|{i['目标']+'.meta' for i in rows}
data={p:b.decode('utf8').splitlines() for p,b in blobs({p:t[p] for p in want})}
for i in rows:
 line=data[i['预制体']][int(i['行号'])-1].strip()
 guid=next(x.split(': ')[1] for x in data[i['目标']+'.meta'] if x.startswith('guid: '))
 assert 'fileID: 32900000' in line and guid in line and i['基线内']=='0' and i['来源按需']=='0'
 proof.append([i['预制体'],i['行号'],i['目标'],line])
assert len(proof)==44
with (root/'逐条GUID复核.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['预制体','行号','视频','原始字段']);w.writerows(proof)
diff=api(2859,'/repository/commits/341a51d910f/diff')
added=[line for x in diff for line in x['diff'].splitlines() if line.startswith('+') and 'MonsterMonopoly' in line]
assert len(added)==1
paths=[i[0] for i in v['videos'] if 'MonsterMonopoly' in i[0]]
assert len(paths)==1 and paths[0] not in added[0]
extra="""
## 本次复核

- 大富翁在 DF 的真实目录是 Assets/Res/Video/MonsterMonopoly。提交 341a51d910f 新增 """+added[0].strip('+ ",')+"""，路径没有对上。目录拆包条件是规范化后精确匹配，父目录登记不会自动覆盖子目录。若后续合入同时迁移目录，须重新按合入后的树检查。
- UIActvMonsterMonopoly.prefab 中 37 个数组引用共约 52.32 MiB。UIXmasCannon.prefab 中 7 个 m_VideoClip 引用共约 9.71 MiB，涉及 3 个 GuidePreview 和 4 个 OutfitPreview。另有 3 张指引海报与 1 张公会远航赛经验图静态路径待核。
- 已逐条按 VideoClip fileID 32900000 及对应 .meta GUID 复读原文，见逐条GUID复核.csv。此处的直引成立，不代表 44 个文件最终全部被提升。目录拆包不能解除 Main 静态引用。
- 先查运行时使用、DK 与回退路径，一致迁移到异步加载，解除直接序列化依赖，验证释放和跳过；同时精确登记需要逐段加载的目录。不要直接撤销 DOWNLOAD、扩大白名单或只删掉预制体字段。真实包须以本版本 Unity 门禁和冷启动下载记录为准。
- 复核位置为 AssetBundleCollect.cs 的 CheckOnDemandFoldersNotPulledIntoMain 与 CollectVideos，Context.cs 的 AddReferencedSources，MainPromotionGate.cs 的 FindViolations，Tools.cs 的 MonsterMonopolyVideo 条目。
"""
write(root/'结论.md',txt(root/'结论.md').split('## 本次复核')[0]+extra)
print('GUIDs',len(proof),'head',sha[:10])

