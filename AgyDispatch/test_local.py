import json
from pathlib import Path
import subprocess
import sys
import time
import unittest
import uuid

from common import ROOT, SessionLease, live_state, prepare_dirs, process_alive, session_name
from process_guard import ProcessGuard


class LocalTests(unittest.TestCase):
    def test_names_cannot_escape_dispatch_root(self):
        for name in ['../oops', 'C:\\escape', '..', 'a/b', 'x.', 'a b']:
            with self.subTest(name=name), self.assertRaises(ValueError):
                session_name(name)
        self.assertEqual(session_name('Gemini-测试_1'), 'Gemini-测试_1')

    def test_exclusive_session_lease(self):
        prepare_dirs()
        name = 'lease-' + uuid.uuid4().hex[:8]
        first = SessionLease(name)
        try:
            with self.assertRaises(RuntimeError):
                SessionLease(name)
        finally:
            first.close()
        second = SessionLease(name)
        second.close()

    def test_stale_heartbeat_is_not_live(self):
        self.assertFalse(live_state({'active': True, 'heartbeat': time.time() - 60, 'pid': 4}))

    def test_offline_send_is_durable(self):
        name = 'offline-test-' + uuid.uuid4().hex[:8]
        source = ROOT / 'evidence' / (name + '.md')
        source.write_text('离线派单测试：pong\n', encoding='utf-8')
        result = subprocess.run([sys.executable, str(ROOT / 'send.py'), name, str(source)],
                                capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=10)
        self.assertEqual(result.returncode, 0, result.stderr)
        files = list((ROOT / 'inbox' / name).glob('*.md'))
        self.assertEqual(len(files), 1)
        self.assertEqual(files[0].read_text(encoding='utf-8'), source.read_text(encoding='utf-8'))

    def test_job_close_kills_root_and_descendant(self):
        guard = ProcessGuard([sys.executable, str(ROOT / 'test_support_process.py'), 'tree'], str(ROOT))
        try:
            guard.process.stdin.write(b'go\n')
            guard.process.stdin.flush()
            ids = json.loads(guard.process.stdout.readline())
            self.assertTrue(all(process_alive(pid) for pid in ids.values()))
            owned = guard.pids()
            self.assertTrue(set(ids.values()).issubset(owned))  # Windows may also create an owned conhost.
            self.assertGreater(guard.private_bytes(), 0)
        finally:
            guard.close()
            for pipe in [guard.process.stdin, guard.process.stdout, guard.process.stderr]:
                pipe.close()
        for _ in range(40):
            if all(not process_alive(pid) for pid in owned):
                break
            time.sleep(0.05)
        self.assertTrue(all(not process_alive(pid) for pid in owned))

    def test_owner_abrupt_exit_also_kills_tree(self):
        owner = subprocess.Popen([sys.executable, str(ROOT / 'test_support_process.py'), 'owner'],
                                 stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        try:
            ids = json.loads(owner.stdout.readline())
            owner.stdin.write(b'exit\n')
            owner.stdin.flush()
            owner.wait(timeout=10)
            for _ in range(40):
                if all(not process_alive(pid) for pid in ids.values()):
                    break
                time.sleep(0.05)
            self.assertTrue(all(not process_alive(pid) for pid in ids.values()))
        finally:
            if owner.poll() is None:
                owner.kill()
                owner.wait()
            for pipe in [owner.stdin, owner.stdout, owner.stderr]:
                pipe.close()


if __name__ == '__main__':
    unittest.main(verbosity=2)
