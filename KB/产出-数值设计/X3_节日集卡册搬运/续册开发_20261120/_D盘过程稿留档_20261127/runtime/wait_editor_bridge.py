import socket,time
from pathlib import Path
from datetime import datetime
root=Path(__file__).parent
deadline=time.time()+180
while time.time()<deadline:
    try:
        with socket.create_connection(('127.0.0.1',21891),timeout=1):pass
        print('Editor bridge port ready',datetime.now().isoformat(),flush=True)
        break
    except OSError:time.sleep(3)
else:raise RuntimeError('Editor bridge unavailable after 180s; inspect Editor log before retry')
