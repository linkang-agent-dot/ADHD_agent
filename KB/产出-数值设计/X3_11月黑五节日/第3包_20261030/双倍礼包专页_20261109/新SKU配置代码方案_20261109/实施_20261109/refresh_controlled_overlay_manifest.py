"""Refresh 3740 overlay inventory from committed Git objects only.

Never reads working-tree code, touches the index, resolves Unity, or computes
final overlay SHA256. The actual three-way staged result is frozen separately
by the parent after controlled integration planning.
"""
from pathlib import Path
import argparse
import collections
import json
import re
import subprocess

DEFAULT_REPO = Path(r'C:\x3p-wt-bf-coupon-3740-df-20261109')
NAMES = ('BuyGiftCouponExtraInfo', 'PrepareGiftCouponReq', 'PrepareGiftCouponAck',
         'CancelGiftCouponReq', 'CancelGiftCouponAck', 'GetGiftCouponRLevelReq',
         'GetGiftCouponRLevelAck', 'GiftCouponUnionGiftReq', 'GiftCouponUnionGiftAck')


def classify(path):
    if path.startswith('gdconfig/'):
        return '配置源TSV'
    if '/TFWConfig/' in path:
        return '网络协议源及msgid'
    if '/Scripts/Protos/' in path or '/CSSharedHotfix/Common/Protos/' in path or path.endswith('/VersionControl.cs'):
        return '网络协议生成物及版本'
    if '/CSSharedHotfix/' in path and '/Server~/' in path:
        return 'server-only共享Hotfix薄入口'
    if '/Res/Config/Proto' in path:
        return '配置协议及ProtoGen'
    if '/CSShared/' in path:
        return '共享配置类型及持久化模型'
    if path.startswith('server/Tests.'):
        return '服务端测试资料'
    if path.startswith('server/'):
        return '服务端业务及Core'
    return '客户端界面代码及资源'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', type=Path, default=DEFAULT_REPO)
    parser.add_argument('--commit', required=True, help='Explicit committed candidate SHA; never implicit HEAD')
    parser.add_argument('--out', type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument('--check', action='store_true', help='Validate and print counts only; write no files')
    args = parser.parse_args()

    def git(*params):
        return subprocess.check_output(['git', '-C', str(args.repo), *params])

    manifest_path = args.out / 'controlled_overlay_manifest.json'
    doc_path = args.out / '实机录屏方案_20261109.md'
    manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
    doc = doc_path.read_text(encoding='utf-8')
    base = manifest['feature_base']
    candidate = git('rev-parse', '--verify', args.commit + '^{commit}').decode().strip()
    rows = git('diff', '--no-renames', '--name-status', '-z', base, candidate,
               '--', 'client', 'server', 'gdconfig').decode('utf-8').split('\0')
    blobs = {}
    for row in git('ls-tree', '-r', '-z', candidate, '--', 'client', 'server', 'gdconfig').split(b'\0'):
        if row:
            header, path = row.split(b'\t', 1)
            blobs[path.decode('utf-8')] = header.split()[2].decode()
    files = []
    for i in range(0, len(rows) - 1, 2):
        status, path = rows[i:i + 2]
        files.append(dict(path=path, status=status, category=classify(path),
                          source_commit=candidate, git_blob=blobs.get(path),
                          current_worktree_sha256=None, final_overlay_sha256=None,
                          runtime_required=not path.startswith(('gdconfig/', 'server/Tests.'))))
    ids = {}
    msgids = git('show', candidate + ':client/Assets/TFWConfig/Protobuf/msgid.def').decode('utf-8-sig')
    for line in msgids.splitlines():
        parts = line.split()
        if len(parts) == 2 and parts[1] in NAMES:
            ids[parts[1]] = int(parts[0])
    assert len(ids) == len(NAMES), 'Missing expected coupon protocol registration'
    version = git('show', candidate + ':client/Assets/Scripts/CSShared/Common/Version/VersionControl.cs').decode('utf-8')
    version_number = int(re.search(r'MESSAGE_VERSION\s*=\s*(\d+)', version)[1])
    md5 = re.search(r'MESSAGE_FILE_MD5\s*=\s*"([^"]+)"', version)[1]
    manifest.update(files=files, candidate_target_commit=candidate,
                    status='offline_inventory_candidate_only_overlay_sha_not_frozen',
                    final_target_commit=None, protocol_ids=ids,
                    protocol_version=dict(MESSAGE_VERSION=version_number, MESSAGE_FILE_MD5=md5,
                                          source_commit=candidate, status='committed_candidate_not_runtime_verification'))
    manifest['final_sha_owner'] = '主对话在服务端修复与实际三方叠加结果冻结后填写；本生成器不生成最终overlay SHA256'
    manifest['inventory_note'] = 'reference_commit是历史方案参考，不随候选更新；files/source_commit与candidate_target_commit描述本次已提交差量。包括新增server helpers与Server~薄入口，未读取在途代码。'
    summary = dict(candidate=candidate, reference_commit=manifest['reference_commit'], files=len(files),
                   categories=dict(collections.Counter(f['category'] for f in files)), protocols=len(ids),
                   final_overlay_sha256='not generated', wrote_files=not args.check)
    assert len({f['path'] for f in files}) == len(files)

    intro = ('参考提交 `' + manifest['reference_commit'] + '`保持历史方案锚点不变；本次候选提交 `' + candidate
             + '`，功能基座 `' + base + '`。机器完整清单为 `controlled_overlay_manifest.json`，当前共 '
             + str(len(files)) + ' 个 client/server/gdconfig 差量文件。清单包含新增server helpers与server-only共享Hotfix薄入口；'
             '最终受控三方叠加结果的`final_target_commit`和每项`final_overlay_sha256`仍待主对话冻结。'
             'SID、UID、NodeID、owner-file及运行端口均从交接现场读取，不沿用历史测试号。')
    doc, changed = re.subn(r'^参考提交[^\n]+$', lambda _: intro, doc, count=1, flags=re.M)
    assert changed == 1, 'Readable-plan intro anchor changed; review before updating'
    protocol_rows = '\n'.join('| ' + name + ' | ' + str(ids[name]) + ' |' for name in NAMES)
    table_pattern = r'(\| 消息 \| msgid\.def注册号 \|\n\|---\|---:\|\n)(?:\|[^\n]+\|\n?)+'
    doc, changed = re.subn(table_pattern, lambda m: m[1] + protocol_rows + '\n', doc, count=1)
    assert changed == 1, 'Protocol table anchor changed; review before updating'
    doc = re.sub(r'MESSAGE_VERSION=\d+，MESSAGE_FILE_MD5=`[^`]+`',
                 'MESSAGE_VERSION=' + str(version_number) + '，MESSAGE_FILE_MD5=`' + md5 + '`', doc, count=1)
    heading = '## 相对基座完整差量清单'
    assert doc.count(heading) == 1, 'Readable inventory heading changed'
    sections = []
    for category in dict.fromkeys(f['category'] for f in files):
        sections.append('### ' + category + '\n\n```text\n'
                        + '\n'.join(f['status'] + ' ' + f['path'] for f in files if f['category'] == category)
                        + '\n```')
    doc = doc.split(heading, 1)[0] + heading + '\n\n差量来源：`git diff --no-renames --name-status '
    doc += base + '..' + candidate + ' -- client server gdconfig`。参考提交仍为`' + manifest['reference_commit']
    doc += '`；当前清单是候选源清单，实际叠加结果SHA待主对话冻结。\n\n' + '\n\n'.join(sections) + '\n'
    assert all(f['path'] in doc for f in files)
    if not args.check:
        manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding='utf-8')
        doc_path.write_text(doc, encoding='utf-8')
    print(json.dumps(summary, ensure_ascii=False))


if __name__ == '__main__':
    main()
