"""Local-only subprocess fixtures for verifying Windows process-tree ownership."""
import json
import os
from pathlib import Path
import subprocess
import sys
import time

from process_guard import ProcessGuard

if sys.argv[1] == 'tree':
    sys.stdin.readline()  # The parent assigns its Job Object before releasing this gate.
    child = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(120)'])
    print(json.dumps({'root': os.getpid(), 'descendant': child.pid}), flush=True)
    time.sleep(120)
elif sys.argv[1] == 'owner':
    guard = ProcessGuard([sys.executable, __file__, 'tree'], str(Path(__file__).parent))
    guard.process.stdin.write(b'go\n')
    guard.process.stdin.flush()
    print(guard.process.stdout.readline().decode('utf-8').strip(), flush=True)
    sys.stdin.readline()
    os._exit(0)  # Deliberately bypass Python cleanup: the OS must close the job handle.
