from work import *
import json
r=Path(__file__).parent
x=remote()
h=x['sha']
assert h.startswith('3e3a3aed680')
token=winreg.QueryValueEx(winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Environment'),'GITLAB_TAP4FUN_TOKEN')[0]
note='C060-01 / C08 返工更新（以本段为准）\n\ntri_guard #0 为占位。liyinghe 在 master 6374ca81 新增 FurnitureSuitPreview40，dev_festival 未同步，未发现合并丢行。1aefb40b 仅补白名单，3e3a3aed680 追加原版 Display、Path、PNG 和 meta，保留 GUID。单键检查由 1/1 未就绪降至 0/1，白名单缺项 0，保留独有 112 项。合入后复查 tri_guard，无需重跑 #0。'
if note not in x['description']:
 res=requests.put('https://git.tap4fun.com/api/v4/projects/2859/merge_requests/7966',headers={'PRIVATE-TOKEN':token},json={'description':note+'\n\n---\n\n上一轮记录\n\n'+x['description']},timeout=20)
 print(res.status_code,note in remote()['description'])
pipe=remote().get('head_pipeline') or {}
print(pipe.get('sha'),pipe.get('web_url'),pipe.get('status'))
out=r/'返工'/'C060.md'
out.parent.mkdir(exist_ok=True)
out.write_text(f"""# C060 · !7966 返工记录

意见编号 | 根因 | 改动文件清单 | 自证命令与退出码 | 修复后图 | 同类范围 | 未解决项
---|---|---|---|---|---|---
C060-01（T0058 C08） | 1aefb40b 的 {p}:495 只补白名单，遗漏 6374ca81 的 Display:935、Path:148、467–468 和图片 | {'、'.join(paths)} | python x3_dk_registry_check.py --ref 1aefb40b {dk} 退出 1，改用 --ref {h} 退出 0。git diff --exit-code 6374ca81 HEAD 限左列四文件退出 0 | 无界面改动，[原图](../Preview40.png) | 全量白名单复算，无页面扩改 | 待 review 复查，合后复查 tri_guard，未进包

{note}

核对 T0058 台账及远端版本后复现，开放的 3 个同目标 MR 中仅 !7966 命中，近一小时已合 0 个。两次 fetch 确认目标无同题提交。

[修前](../red.log) Display、Path 均为 0。[修后](../green.log) 各 1，guid✓/path✓。四文件与 master 原件 Git 对象一致，图片 1032×666 RGBA，1120535 字节，原图 SHA-256 与 LFS 指针一致，GUID 2b87413c4a4343e397edebf5a9cd7a80。publish.py 退出 0，git ls-remote 与 MR head 同为 {h}。仍为 Draft，未合入。

仅资源登记，不涉及代码、TSV 或界面，未编译、导表、构建或实机验收。bug-fix 档位未经本人点名，未调用 run.py。共享队列写入受限，使用原独立仓库，未改主仓。

git diff --stat 1aefb40b HEAD

{wg('diff','--stat','1aefb40b','HEAD').decode()}
""",encoding='utf8')
