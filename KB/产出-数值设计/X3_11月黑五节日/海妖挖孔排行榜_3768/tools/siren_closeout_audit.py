"""Re-run official merge audits and exporter in a specified isolated worktree.

Exports go to a new evidence directory; never replace a shared client's bytes.
Usage: --repo <wt> --out <evidence> --phase export|post --base <sha> --ours <sha>
"""
import argparse
from datetime import datetime, timedelta
import json
import os
from pathlib import Path
import subprocess
import sys

TOOLS = Path(r'C:\ADHD_agent\KB\方法论\tools')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--repo', type=Path, required=True)
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--phase', choices=['export', 'post', 'l4'], required=True)
    p.add_argument('--base', required=True)
    p.add_argument('--ours', required=True)
    a = p.parse_args()
    if a.phase == 'export' and not str(a.out).isascii():
        raise SystemExit('Windows protoc requires an ASCII --out path, e.g. D:/X3Export/<case>.')
    a.out.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, PYTHONUTF8='1', PYTHONIOENCODING='utf-8',
               X3_CLIENT_ROOT=str(a.repo / 'client'))
    results = []

    def run(label, argv, cwd=a.repo):
        with (a.out / (label + '.log')).open('wb') as f:
            r = subprocess.run(argv, cwd=cwd, env=env, stdout=f, stderr=subprocess.STDOUT)
        results.append({'label': label, 'exit_code': r.returncode,
                        'command': argv, 'log': str(a.out / (label + '.log'))})
        (a.out / ('summary_' + a.phase + '.json')).write_text(
            json.dumps(results, ensure_ascii=False, indent=2), encoding='utf-8')
        print(label, 'exit', r.returncode, flush=True)
        return r.returncode

    def tool(label, filename, *args):
        return run(label, [sys.executable, str(TOOLS / filename), *map(str, args)])

    if a.phase == 'export':
        output = a.out / 'official_export'
        if output.exists():
            raise SystemExit('Choose a new --out; existing export is retained.')
        exporter = a.repo / 'gdconfig/Tools/table_exporter'
        # The official engine is called unchanged. Generated source/manifest are
        # redirected too, so no existing worktree file or shared runtime is touched.
        code = ('import sys;sys.path.insert(0,' + repr(str(exporter)) + ');'
                'import ExportTable,Const;'
                'Const.OUTPUT_TABLE_CFG_I18N_PARTIAL=' + repr(str(a.out / 'CfgProtoTextEx.cs')) + ';'
                'Const.OUTPUT_DEPEND_RES_FILE_PATH=' + repr(str(a.out / 'tableResInfo.txt')) + ';'
                'ExportTable.export_tables(' + repr(str(output)) + ','
                + repr(str(a.repo / 'gdconfig/tsv')) + ',[])')
        rc = run('ExportTable', [sys.executable, '-c', code], exporter)
        if rc:
            raise SystemExit(rc)
        text = (a.out / 'ExportTable.log').read_text(encoding='utf-8', errors='replace')
        markers = ['protoc 编译成功', 'generate localization bytes success', 'MD5 values generated']
        assert all(x in text for x in markers), 'Missing official exporter success signatures'
        raise SystemExit(0)

    mc = subprocess.check_output(['git', '-C', str(a.repo), 'rev-parse', 'HEAD']).decode().strip()
    args = ['--repo', a.repo]
    commit_time = subprocess.check_output(['git', '-C', str(a.repo), 'show', '-s', '--format=%cI', mc]).decode().strip()
    cutoff = (datetime.fromisoformat(commit_time) - timedelta(seconds=1)).isoformat()
    covered = subprocess.check_output(['git', '-C', str(a.repo), 'log', '--first-parent', '--merges',
                                       '--format=%H', '--since=' + cutoff, mc]).decode().splitlines()
    assert mc in covered, 'L4 date filter excludes the merge under audit'
    (a.out / 'L4_coverage.json').write_text(json.dumps({'merge': mc, 'cutoff': cutoff,
        'scanned_merge_shas': covered, 'target_merge_covered': True}, indent=2), encoding='utf-8')
    if a.phase == 'l4':
        for family in ['Reward', 'Pack', 'Item', 'ActvOnline']:
            tool('L4_collide_' + family, 'x3_merge_id_collide.py', cutoff, mc, *args, '--family', family)
        raise SystemExit(1 if any(x['exit_code'] for x in results) else 0)
    tool('L2_value', 'x3_merge_valueaudit.py', mc, *args)
    for family in ['Reward', 'Pack', 'Item', 'ActvOnline']:
        table = 'gdconfig/tsv/' + family + '__' + family + '.tsv'
        tool('L3_serial_' + family, 'x3_merge_serial_scan.py', mc + '^1', mc + '^2', mc,
             *args, '--table', table)
        tool('L4_collide_' + family, 'x3_merge_id_collide.py', cutoff, mc,
             *args, '--family', family)
    for n in [1, 2]:
        tool('i18n_parent_' + str(n), 'x3_i18n_key_diff.py', mc + '^' + str(n), mc, *args)
    tool('untouched_rows', 'x3_merge_untouched_rows_check.py', *args,
         '--base', a.base, '--ours', a.ours, '--target', mc + '^2', '--rev', mc)
    tool('asset_loss', 'x3_merge_asset_loss_check.py', mc)
    run('pre_push', [sys.executable, str(a.repo / 'gdconfig/scripts/pre_push_check.py'),
                     '--dry-run', mc, mc + '^2'])
    failed = [x['label'] for x in results if x['exit_code']]
    print('FAILED', failed, flush=True)
    raise SystemExit(1 if failed else 0)


if __name__ == '__main__':
    main()
