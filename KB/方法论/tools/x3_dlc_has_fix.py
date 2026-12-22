"""X3 某个 DLC 号包不包含某个修复提交（线上「已修好的 BUG 又被报」先跑它）。
⚠️ 2026-12-19：Jenkins res_bundle 已停用（只剩 12-12 #1161），本工具结果不可信；改查 GitLab CI publish_*_dlc_m4 job，见 memory x3-dlc-check-use-ci-not-jenkins。
从 Jenkins(172.20.110.29，匿名可读) 的资源构建 job 里扫最近 N 次构建 console，取 DLC 号(0.10.xxxx)与 gitCommitID，
再用 git merge-base --is-ancestor 判每个 DLC 是否包含 --fix（以及可选 --bug）提交。
用法: python x3_dlc_has_fix.py --fix 9160b3137cf [--bug 1bab20d8b9d] [--dlc 4627] [--platform android|ios] [--n 12]
玩家 DLC 号看客服单 version 字段 0.10.<包号>.<DLC号>。
"""
import argparse, json, re, subprocess, urllib.request, datetime
ap = argparse.ArgumentParser()
ap.add_argument('--fix', required=True); ap.add_argument('--bug'); ap.add_argument('--dlc', type=int)
ap.add_argument('--platform', default='android', choices=['android', 'ios']); ap.add_argument('--n', type=int, default=12)
ap.add_argument('--repo', default=r'C:\x3-project')
a = ap.parse_args()
J = 'http://172.20.110.29:8080/job/x3_%s_res_bundle' % a.platform
get = lambda u: urllib.request.urlopen(u, timeout=60).read().decode('utf-8', 'replace')
builds = json.loads(get(J + '/api/json?tree=builds%5Bnumber,result,timestamp%5D%7B0,' + str(a.n) + '%7D'))['builds']
anc = lambda c, s: subprocess.run(['git', '-C', a.repo, 'merge-base', '--is-ancestor', c, s]).returncode == 0
subprocess.run(['git', '-C', a.repo, 'fetch', '-q', 'origin'], capture_output=True)
for b in builds:
    if b.get('result') != 'SUCCESS': continue
    con = get('%s/%d/consoleText' % (J, b['number']))
    vers = re.findall(r'0\.10\.(\d{4})', con); sha = re.search(r'gitCommitID=([0-9a-f]+)', con)
    if not vers or not sha: continue
    dlc = max(set(vers), key=vers.count)
    if a.dlc and int(dlc) != a.dlc: continue
    t = datetime.datetime.fromtimestamp(b['timestamp'] / 1000).strftime('%m-%d %H:%M')
    s = sha.group(1)
    line = '#%d %s DLC %s @%s  fix=%s' % (b['number'], t, dlc, s, 'Y' if anc(a.fix, s) else 'N')
    if a.bug: line += '  bug=%s' % ('Y' if anc(a.bug, s) else 'N')
    print(line)
