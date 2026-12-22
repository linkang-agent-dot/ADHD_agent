"""Launch an already-built local server without opening a console; called by start_local_*.bat.

Build/deployment stays in the official startup scripts. This helper only launches
the process and reports its PID; the caller must still verify fresh ready logs.
"""
import argparse
import datetime
import json
import os
from pathlib import Path
import shutil
import subprocess


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('project', choices=['GameServer', 'MapServer', 'CenterServer'])
    parser.add_argument('sid', type=int)
    parser.add_argument('nid', type=int)
    parser.add_argument('csid', type=int)
    parser.add_argument('--dkvk', type=int)
    args = parser.parse_args()
    server_root = Path(__file__).resolve().parent.parent
    project = server_root / args.project
    assembly = project / 'bin/Debug/net8.0' / (args.project + '.dll')
    if not assembly.is_file():
        raise RuntimeError(f'Missing official build output: {assembly}')
    dotnet = shutil.which('dotnet')
    if not dotnet:
        raise RuntimeError('dotnet is not available')
    log_root = Path(os.environ.get('X3_START_LOG_DIR', str(project / 'bin/Debug/net8.0/logs'))).resolve()
    log_root.mkdir(parents=True, exist_ok=True)
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    prefix = {'GameServer': 'game', 'MapServer': 'map', 'CenterServer': 'center'}[args.project]
    runtime_log = 'logs/center.log' if args.project == 'CenterServer' else f'logs/{prefix}-{args.sid}.log'
    command = [dotnet, 'run', '--project', str(project), '--no-build', '--',
               '-sid', str(args.sid), '-nid', str(args.nid), '-csid', str(args.csid),
               '-e', 'local', '-ll', 'debug', '-lf', runtime_log]
    if args.dkvk is not None:
        if args.project != 'CenterServer':
            raise RuntimeError('--dkvk only applies to CenterServer')
        command.extend(['-dkvk', str(args.dkvk)])
    stdout_log = log_root / f'bootstrap-{prefix}-{args.sid}-{stamp}.log'
    flags = subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0
    started = datetime.datetime.now(datetime.timezone.utc).isoformat()
    with stdout_log.open('xb') as stream:
        process = subprocess.Popen(command, cwd=server_root, stdout=stream,
                                   stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
                                   creationflags=flags)
    receipt = {'status': 'STARTED_NOT_READY', 'pid': process.pid, 'project': args.project,
               'sid': args.sid, 'nid': args.nid, 'csid': args.csid, 'started_utc': started,
               'stdout': str(stdout_log), 'command': command,
               'ready_requires': 'Expected live child process plus Server Start Success after this timestamp.'}
    (log_root / f'bootstrap-{prefix}-{args.sid}-{stamp}.json').write_text(
        json.dumps(receipt, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(receipt, ensure_ascii=False), flush=True)


if __name__ == '__main__':
    main()
