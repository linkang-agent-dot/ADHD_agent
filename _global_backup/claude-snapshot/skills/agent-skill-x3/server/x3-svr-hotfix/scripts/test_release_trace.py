"""发布登记的离线回归：不访问实表，不读 OAuth，不发钉钉。"""

import contextlib
import copy
import importlib.util
import io
import json
import re
import sys
import tempfile
import types
import unittest
import urllib.parse
from pathlib import Path
from unittest.mock import patch


spec = importlib.util.spec_from_file_location("release_trace", Path(__file__).with_name("record-release.py"))
trace = importlib.util.module_from_spec(spec)
spec.loader.exec_module(trace)


class SheetStub:
    """执行实际 Sheets 适配层，替换网络，模拟 append 当口有同事插行。"""

    def __init__(self, rows=None, exists=True, concurrent=False):
        self.rows = copy.deepcopy(rows if rows is not None else [trace.HEADERS])
        self.exists, self.concurrent, self.ops = exists, concurrent, []
        self.backend = trace.Sheets.__new__(trace.Sheets)
        self.backend.rest = types.SimpleNamespace(
            read=self.read, _row_bg=lambda tab, n: (0.89, 0.95, 0.99), _BLUE_RGB=(0.89, 0.95, 0.99),
        )
        self.backend.g = types.SimpleNamespace(
            SSID="offline", BATCH_BLUE="#E3F2FD", BATCH_ORANGE="#FFF3E0",
            sheets_batch_update=self.batch,
            format_filled_rows=lambda *a, **kw: self.ops.append(("format", a, kw)),
            set_wrap=lambda *a: self.ops.append(("wrap", a)),
        )
        self.backend.request = self.request

    def batch(self, requests):
        assert requests[0]["addSheet"]["properties"]["title"] == trace.TAB
        self.exists = True
        self.ops.append(("addSheet",))
        return {"replies": [{"addSheet": {"properties": {"sheetId": 42}}}]}

    def read(self, rng):
        assert rng.startswith(f"'{trace.TAB}'!")
        match = re.search(r"A(\d+):L\d+$", rng)
        rows = self.rows[int(match[1]) - 1:int(match[1])] if match else self.rows
        return copy.deepcopy(rows)

    def request(self, method, suffix, body=None):
        if method == "GET":
            return {"sheets": [{"properties": {"title": trace.TAB, "sheetId": 42}}]} if self.exists else {"sheets": []}
        assert "valueInputOption=RAW" in suffix  # 内容以文本写入，不解释为公式。
        values = body["values"][0]
        if method == "POST":
            if self.concurrent:
                self.rows.append(["beta-other", "colleague"])
                self.concurrent = False
            self.rows.append(copy.deepcopy(values))
            row_no = len(self.rows)
            self.ops.append(("append", row_no))
            return {"updates": {"updatedRange": f"'{trace.TAB}'!A{row_no}:L{row_no}"}}
        match = re.search(r"A(\d+):L\d+", urllib.parse.unquote(suffix))
        row_no = int(match[1])
        while len(self.rows) < row_no:
            self.rows.append([])
        self.rows[row_no - 1] = copy.deepcopy(values)
        self.ops.append(("update", row_no))
        return {}


class ReleaseTraceTests(unittest.TestCase):
    def setUp(self):
        self.row = trace.load_row(dict(zip(trace.FIELDS, [
            "gold-123", "2026-10-28T14:00:00+08:00", "gold", "tester", "PlayService all",
            "a" * 40, "b" * 40, "build #1; release #2", "fix example", "待执行", "未执行", "local evidence",
        ])))

    def test_create_dedicated_sheet_and_header(self):
        stub = SheetStub([], exists=False)
        receipt = trace.register(stub.backend, self.row)
        self.assertEqual(stub.rows, [trace.HEADERS, self.row])
        self.assertEqual(receipt["row"], 2)

    def test_append_uses_actual_row_after_concurrent_insert(self):
        stub = SheetStub(concurrent=True)
        receipt = trace.register(stub.backend, self.row)
        self.assertEqual(receipt["row"], 3)
        self.assertEqual(stub.rows[1], ["beta-other", "colleague"])
        self.assertTrue(any(op[0] == "format" and op[1][1:3] == (3, 3) for op in stub.ops))

    def test_retry_updates_same_batch_without_duplicate(self):
        stub = SheetStub()
        trace.register(stub.backend, self.row)
        updated = self.row.copy()
        updated[9:12] = ["成功", "canary PASS; observe PASS; coverage 2/2", "logs/run"]
        trace.register(stub.backend, updated)
        self.assertEqual(stub.rows, [trace.HEADERS, updated])
        self.assertEqual(sum(op[0] == "append" for op in stub.ops), 1)

    def test_duplicate_batch_is_not_overwritten(self):
        stub = SheetStub([trace.HEADERS, self.row, self.row])
        with self.assertRaises(ValueError):
            trace.register(stub.backend, self.row)
        self.assertEqual(stub.ops, [])

    def test_foreign_header_is_not_overwritten(self):
        stub = SheetStub([["unknown header"]])
        with self.assertRaises(ValueError):
            trace.register(stub.backend, self.row)
        self.assertEqual(stub.rows, [["unknown header"]])
        self.assertEqual(stub.ops, [])

    def test_same_batch_cannot_replace_another_commit(self):
        stub = SheetStub([trace.HEADERS, self.row])
        altered = self.row.copy()
        altered[6] = "c" * 40
        with self.assertRaises(ValueError):
            trace.register(stub.backend, altered)
        self.assertEqual(stub.rows[1], self.row)
        self.assertEqual(stub.ops, [])

    def test_moved_row_is_not_overwritten(self):
        stub = SheetStub([trace.HEADERS, self.row])
        stub.backend.read_row = lambda n: ["beta-someone"]
        with self.assertRaises(RuntimeError):
            trace.register(stub.backend, self.row)
        self.assertEqual(stub.ops, [])

    def test_bad_readback_does_not_claim_success_or_format_foreign_row(self):
        stub = SheetStub()
        stub.backend.read_row = lambda n: ["unexpected"]
        with self.assertRaises(RuntimeError):
            trace.register(stub.backend, self.row)
        self.assertFalse(any(op[0] == "format" for op in stub.ops))

    def test_default_preview_never_creates_network_backend(self):
        with tempfile.TemporaryDirectory(prefix="x3-release-trace-") as directory:
            sample = Path(directory) / "trace.json"
            sample.write_text(json.dumps(dict(zip(trace.FIELDS, self.row))), encoding="utf-8")
            with patch.object(sys, "argv", ["record-release.py", "--file", str(sample)]), \
                    patch.object(trace, "Sheets", side_effect=AssertionError("preview attempted network")), \
                    contextlib.redirect_stdout(io.StringIO()) as output:
                trace.main()
                self.assertIn("DRY_RUN", output.getvalue())

    def test_missing_credentials_on_check_points_to_browser_fallback(self):
        exc = FileNotFoundError(2, "No such file or directory", "F:/gsheet-oauth/credentials.json")
        message = trace.failure_message(exc, check=True)
        self.assertIn("备用路径", message)
        self.assertNotIn("可能已落表", message)

    def test_missing_record_file_is_not_reported_as_missing_credentials(self):
        exc = FileNotFoundError(2, "No such file or directory", "release-20261117.json")
        message = trace.failure_message(exc, check=False)
        self.assertNotIn("凭据", message)

    def test_missing_credentials_on_apply_says_nothing_written(self):
        exc = FileNotFoundError(2, "No such file or directory", "F:/gsheet-oauth/token.json")
        message = trace.failure_message(exc, check=False)
        self.assertIn("备用路径", message)
        self.assertNotIn("可能已落表", message)

    def test_failed_apply_still_warns_write_may_have_landed(self):
        message = trace.failure_message(TimeoutError("timed out"), check=False)
        self.assertIn("可能已落表", message)


if __name__ == "__main__":
    unittest.main()
