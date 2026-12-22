from ml import *
import hashlib
head=local('rev-parse','HEAD').strip()
f='client/Assets/Res/Config/ProtoGen/ActvMonsterMonopolyMonster.bytes'
r=s.get(base+'/repository/files/'+up.quote(f,safe='')+'/raw',params={'ref':head,'lfs':'true'},timeout=25)
print(r.status_code,len(r.content))
assert hashlib.sha256(r.content).hexdigest()==Path('oid').read_text().strip()
mrs=api('/merge_requests?state=opened&source_branch='+up.quote(branch,safe=''))
desc="""## 原因
V51 棋盘不加载旧首领模型，但旧模型仍在 INSTALL 目录，普通版和 iOS 的资源注册以及怪物配置也仍保留引用。

## 修改范围
- 删除 Yeti、Krampus、Nutcracker 三套模型及 meta，包检报告对应源资源 55.62 MiB。保留小红帽、活动 UI 和共享资源。
- 移除两端注册和 tableResInfo 引用，清空 20 条旧模型 DK，更新导表产物及 MD5，停止棋盘构建时自动导入旧模型。
- 若回退旧版棋盘，会走现有占位逻辑，无法显示原三套模型。

## 验证
本地导表通过，配置二进制逐字段对比仅旧模型键变化，双端 DisplayKey 和路径检查通过，远端 LFS 文件已回读。尚未跑 Unity 或重打安装包。请复核 V51 棋盘进入和首领切换，并以新包报告确认实际减量。"""
assert len(mrs)<=1
mr=mrs[0] if mrs else api('/merge_requests',method='POST',data=dict(source_branch=branch,target_branch='master',title='X3NEW-4053 清理异族大富翁旧棋盘三套首领模型及双端资源引用',description=desc,remove_source_branch=True))
print(mr['web_url'])
m=api('/merge_requests/'+str(mr['iid']))
print(*(m.get(k) for k in ['state','target_branch','sha','changes_count','detailed_merge_status']))
assert m['state']=='opened' and m['target_branch']=='master' and m['sha']==head
