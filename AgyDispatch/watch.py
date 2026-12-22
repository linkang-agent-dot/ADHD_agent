"""Watch Agy reports using the same status-line format as CodexDispatch."""
import argparse
import re
import time

from common import ROOT, session_name

KEY = re.compile(r'\[(完成|阻塞|卡住|已提交|失败)\]|待leader|待 leader|交验|待用户|请转用户|已交')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('sessions', nargs='+')
    parser.add_argument('--interval', type=float, default=5)
    args = parser.parse_args()
    for name in args.sessions:
        session_name(name)
    seen, pending = {}, {}
    for name in args.sessions:
        for path in (ROOT / 'reports').glob(name + '*.md'):
            seen[path] = path.stat().st_size
    print(f'watching Agy reports: {", ".join(args.sessions)}', flush=True)
    try:
        while True:
            for name in args.sessions:
                for path in (ROOT / 'reports').glob(name + '*.md'):
                    size = path.stat().st_size
                    old = seen.get(path, 0)
                    if size < old:
                        old, pending[path] = 0, b''
                    if size > old:
                        with path.open('rb') as handle:
                            handle.seek(old)
                            data = pending.get(path, b'') + handle.read()
                        lines = data.split(b'\n')
                        pending[path] = lines.pop()
                        for line in lines:
                            text = line.decode('utf-8', errors='replace')
                            if KEY.search(text):
                                print(f'[{path.stem}] {text}', flush=True)
                    seen[path] = size
            time.sleep(max(0.1, args.interval))
    except KeyboardInterrupt:
        return


if __name__ == '__main__':
    main()
