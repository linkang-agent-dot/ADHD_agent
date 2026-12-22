# -*- coding: utf-8 -*-
"""x3_config_api_commit.py —— 不 checkout、走 GitLab API 把配置改动提进 x3-project。

## 为什么要它
配置的唯一提交口已是 `x3-project` 仓的 `gdconfig/` 目录，而这个仓带 LFS、一份 worktree 好几 G；
2026-09-21 实摔：C 盘只剩 13G，`git worktree add` 直接 `No space left on device`，
主工作树又常挂着别人在途的几百个改动，不能切分支也不能 stash。
⇒ 用 API：取原文 → 内存里改 → 建分支+提交 → 开 MR，全程零 checkout。

## 用法（当库用）
    import x3_config_api_commit as api
    api.get('gdconfig/tsv/Reward__Reward.tsv')            # 取 dev_festival 上的原文(str)
    api.commit('feature/xxx', {'gdconfig/tsv/A.tsv': 新内容, ...}, '提交信息')
    api.mr('feature/xxx', '标题', '正文')

需要环境变量 GITLAB_TAP4FUN_TOKEN。

## 范式：改「某一行的某几个单元格」必带的三重自检（2026-09-22 玛琳娜改铲子实例）
没 checkout 就跑不了本地 ExportTable.py，所以自检必须在内存里做完，缺一条都别提交：

    raw = api.get(PATH)
    nl = '\\r\\n' if '\\r\\n' in raw else '\\n'        # ☠ 先探换行符，X3 的 tsv 有 CRLF 的
    lines = raw.split(nl)

    # 0) 定位唯一 + 前置校验「它还是我以为的那一行」（防别人已改过）
    hits = [i for i, l in enumerate(lines) if l.split('\\t')[0].strip() == TARGET_ID]
    assert len(hits) == 1
    c = lines[hits[0]].split('\\t')
    assert c[1].strip() == 期望组号 and c[3].strip() == 期望旧ItemID
    ncols = len(c)
    ... 改 c[i] ...
    lines[hits[0]] = '\\t'.join(c)
    assert len(lines[hits[0]].split('\\t')) == ncols     # 1) 列数没变

    new = nl.join(lines)
    # 2) 只有目标行变了（行数不变 + 逐行比对）
    ol, nn = raw.split(nl), new.split(nl)
    assert len(ol) == len(nn)
    assert [k for k in range(len(ol)) if ol[k] != nn[k]] == hits

    # 3) Reward 表专属：组内行 id 连续性（Tools/table_exporter/reward_def.py 的硬校验）
    #    g[RewardID].append(int(ID))，任何组 max-min+1 != len 就 abort
    assert not [k for k, v in g.items() if max(v) - min(v) + 1 != len(v)]

提交后**一定回读复核**（别信自己的 print）：
    api.get(PATH, ref='feature/xxx')  与  api.get(PATH, ref='dev_festival')  各打一次目标行。

⚠️ 合进 dev_festival 后还要跑 `skills\\x3-config-export\\scripts\\jolt_verify.py <分支>` 导表才真生效。

## MR 报 `cannot_be_merged` / `has_conflicts` 怎么办（2026-09-22 !2618 实例）
`dev_festival` 一天推好几次，Reward/Text 这类大表是高频表。你的 diff 只有 1 行也照样冲突 ——
**GitLab 服务端合并不带 `merge.tsv3way.driver`**，同文件他处被改就判冲突。

☠ **三条禁令**：远端禁 force push；tsv 禁 cherry-pick；tsv 禁 stash pop
（后两个都会被合并驱动静默吃行**并报成功**）。⇒ 冲突了**只能新分支重做**。

✅ **重做姿势**（关键是基底，不是改法）：

    raw = api.get(PATH, ref='dev_festival')      # 取【最新】全文，不是你本地/旧分支那份
    ... 只改那一行 ...
    api.commit('feature/xxx-v2', {PATH: new}, msg)   # 新分支，diff 又只有 1 行

☠☠ **绝不能把旧 base 那份全文推上去**：它缺了别人期间新增的行，一推就是**静默删行**
（实例：旧 base 37807 行，df 已到 37811 行，硬推等于删掉别人补回的 `41005331`~`41005334`）。

**必加的第四条自检 —— 相对旧 base 零丢行**：

    ids_base = 旧base的ID集合;  ids_new = 新内容的ID集合
    assert not (ids_base - ids_new)      # 丢失必须为 0
    print('新增', sorted(ids_new - ids_base))   # 应当正好是别人期间加的那些

提完复核 `merge_status` 应为 `can_be_merged` / `has_conflicts=False` / `changes_count=1`，
然后把旧 MR `state_event=close` 并留言指向新 MR（别留两个 MR 让人误合旧的）。
"""
import os
import json
import urllib.parse
import urllib.request

API = 'https://git.tap4fun.com/api/v4'
PROJECT = urllib.parse.quote('x3/x3-project', safe='')
REF = 'dev_festival'


def _tok():
    t = os.environ.get('GITLAB_TAP4FUN_TOKEN')
    assert t, '缺环境变量 GITLAB_TAP4FUN_TOKEN'
    return t


def _call(path, method='GET', body=None, raw=False):
    req = urllib.request.Request(
        '%s/projects/%s/%s' % (API, PROJECT, path),
        data=json.dumps(body).encode('utf-8') if body else None,
        headers={'PRIVATE-TOKEN': _tok(), 'Content-Type': 'application/json'}, method=method)
    r = urllib.request.urlopen(req, timeout=120).read()
    return r.decode('utf-8') if raw else json.loads(r)


def get(path, ref=REF):
    """取文件原文（str）。path 形如 gdconfig/tsv/Reward__Reward.tsv"""
    return _call('repository/files/%s/raw?ref=%s' % (urllib.parse.quote(path, safe=''), ref), raw=True)


def commit(branch, files, message, start_branch=REF):
    """files = {仓内路径: 新内容str}；分支不存在会从 start_branch 建。"""
    body = {'branch': branch, 'start_branch': start_branch, 'commit_message': message,
            'actions': [{'action': 'update', 'file_path': p, 'content': c} for p, c in files.items()]}
    return _call('repository/commits', 'POST', body)


def mr(branch, title, desc, target=REF):
    return _call('merge_requests', 'POST',
                 {'source_branch': branch, 'target_branch': target, 'title': title, 'description': desc})

# ---------------------------------------------------------------------------
# 2026-09-22 补：清理「混进无关改动的 MR」用得上的三件（实战见 MR!2607 95→46 个文件）
# ---------------------------------------------------------------------------

def raw_bytes(path, ref=REF):
    """按二进制取文件。get() 走 utf-8 解码，遇到 png/webp 这类非文本会 UnicodeDecodeError。
    ☠ 仓里 LFS 管的文件（PNG / ProtoGen/*.bytes / mp4）取回来是 131 字节的**指针文本**，
      跨分支复制指针是合法的（LFS 对象已在服务端），不用也不该去拉真二进制。"""
    import urllib.request
    url = '%s/projects/%s/repository/files/%s/raw?ref=%s' % (
        API, PROJECT, urllib.parse.quote(path, safe=''), urllib.parse.quote(ref, safe=''))
    req = urllib.request.Request(url, headers={'PRIVATE-TOKEN': _tok()})
    return urllib.request.urlopen(req, timeout=120).read()


def copy_action(path, ref, action='create'):
    """把 ref 上的某个文件原样搬成一条 commit action，文本/二进制自动选编码。"""
    import base64
    b = raw_bytes(path, ref)
    try:
        return {'action': action, 'file_path': path, 'content': b.decode('utf-8')}
    except UnicodeDecodeError:
        return {'action': action, 'file_path': path,
                'content': base64.b64encode(b).decode('ascii'), 'encoding': 'base64'}


def commit_actions(branch, actions, message, start_branch=None):
    """任意 action 列表提交（create/update/delete/move），commit() 只能 update。"""
    body = {'branch': branch, 'commit_message': message, 'actions': actions}
    if start_branch:
        body['start_branch'] = start_branch
    return _call('repository/commits', 'POST', body)


def merge_base_sha(mr_iid):
    """MR 的合并基线 sha。
    ☠ **MR 的 diff 是跟 merge base 比，不是跟当前 target 分支比**。要让某文件从 MR diff 里消失，
      必须还原成**这个 sha 上**的版本；按当前 dev_festival 还原会留下一堆"target 已前进"的假改动
      （2026-09-22 实摔：AllTableDataMd5.txt 按当前 df 还原后 diff 还在，换成 base 才干净）。"""
    return _call('merge_requests/%d' % int(mr_iid))['diff_refs']['base_sha']


def mr_changed_paths(mr_iid):
    return [c['new_path'] for c in _call('merge_requests/%d/changes' % int(mr_iid))['changes']]


def retrigger_review(mr_iid):
    """重新触发 pf-robot 的「AI 代码审查」——它挂在 MR 事件上，**光 push 新提交不会重跑**，
    close + reopen 才会再发一次 merge_request 事件。"""
    _call('merge_requests/%d' % int(mr_iid), 'PUT', {'state_event': 'close'})
    return _call('merge_requests/%d' % int(mr_iid), 'PUT', {'state_event': 'reopen'})
