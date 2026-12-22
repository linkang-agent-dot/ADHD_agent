#!/usr/bin/env python3
"""
File Tail Reader — 通过轮询文件新增内容获取 NDJSON 事件。

替代 NdjsonStreamReader 用于窗口模式（agent_window.py 写文件，本模块读文件）。
支持与 NdjsonStreamReader 相同的 3 层超时逻辑。

Dependencies: stdlib only, Python 3.8+.
"""

import json
import os
import time
from typing import Dict, Iterator, List, Optional

from ndjson_parser import NdjsonTimeoutError, TimeoutType, NdjsonStreamReader


class FileTailReader:
    """通过轮询文件尾部读取 NDJSON 事件。

    agent_window.py 以 append 模式写入 NDJSON 文件，本类以 read 模式
    从上次读取位置继续读取新增内容，解析为事件 dict。

    同时支持 stderr 文件读取（用于 rate limit 检测）和 sentinel 文件检测
    （用于判断窗口进程是否已退出）。
    """

    POLL_INTERVAL = 0.3  # 轮询间隔（秒）

    def __init__(self, ndjson_path: str, stderr_path: str, sentinel_path: str, process=None) -> None:
        self._ndjson_path = ndjson_path
        self._stderr_path = stderr_path
        self._sentinel_path = sentinel_path
        self._process = process  # 可选：窗口进程，用于检测进程退出
        self._ndjson_offset = 0   # 字节偏移量
        self._stderr_offset = 0
        self._stopped = False
        self._line_buffer = ""    # 不完整行缓冲

    def iter_events(
        self,
        startup_timeout: float = 180.0,
        idle_timeout: float = 600.0,
        total_timeout: float = 3600.0,
    ) -> Iterator[dict]:
        """迭代 NDJSON 事件，与 NdjsonStreamReader.iter_events 语义一致。

        Args:
            startup_timeout: 启动后首个事件的等待上限（秒）。
            idle_timeout: 两个事件之间的最大间隔（秒）。
            total_timeout: 总时间上限（秒）。

        Yields:
            解析后的 JSON event dict。

        Raises:
            NdjsonTimeoutError: 带 timeout_type 指示哪个超时被触发。
        """
        start_time = time.monotonic()
        last_activity = time.monotonic()
        first_event_received = False

        while not self._stopped:
            # 判断进程是否还活着（有进程引用且未退出）
            process_alive = (self._process is not None
                             and self._process.poll() is None)

            # 读取新增内容（优先读数据，再判断超时）
            new_lines = self._read_new_ndjson_lines()

            if new_lines:
                for line in new_lines:
                    try:
                        event = json.loads(line)
                    except (json.JSONDecodeError, ValueError):
                        continue

                    if isinstance(event, dict):
                        first_event_received = True
                        last_activity = time.monotonic()
                        yield event
            else:
                # 无新内容

                # 优先检查 sentinel 文件（进程正常完成）
                if self._check_sentinel():
                    remaining = self._read_new_ndjson_lines()
                    for line in remaining:
                        try:
                            event = json.loads(line)
                        except (json.JSONDecodeError, ValueError):
                            continue
                        if isinstance(event, dict):
                            yield event
                    # Fix 5.6: 退出前刷 _line_buffer 残留(末尾无 \n 的最后一行)
                    for ev in self._flush_line_buffer():
                        yield ev
                    return

                # 检查窗口进程是否已退出（被 terminate/kill 或用户关闭）
                if not process_alive and self._process is not None:
                    # R3 P-WORK-3.8: 与 R1 5.3 修复后 agent_runner 内的 sentinel 轮询
                    # （最多 3s）叠加，旧 0.5s 固定 sleep 让每个正常退出的 windowed
                    # worker 多等 0.5s。改用 0.3s 与其他轮询保持一致节奏。
                    time.sleep(0.3)
                    if self._check_sentinel():
                        remaining = self._read_new_ndjson_lines()
                        for line in remaining:
                            try:
                                event = json.loads(line)
                            except (json.JSONDecodeError, ValueError):
                                continue
                            if isinstance(event, dict):
                                yield event
                        for ev in self._flush_line_buffer():
                            yield ev
                        return
                    remaining = self._read_new_ndjson_lines()
                    for line in remaining:
                        try:
                            event = json.loads(line)
                        except (json.JSONDecodeError, ValueError):
                            continue
                        if isinstance(event, dict):
                            yield event
                    for ev in self._flush_line_buffer():
                        yield ev
                    return

                # 超时检查
                # 有 --include-partial-messages 后，stream_event 会持续刷新 last_activity，
                # 所以 idle timeout 能精确区分"在工作"和"真的卡死"。
                # total timeout 仅在无进程引用时生效（任务可以跑几个小时）。
                idle_elapsed = time.monotonic() - last_activity
                total_elapsed = time.monotonic() - start_time

                # total timeout — 始终生效（窗口模式下进程卡死但不退出时也能兜底）
                if total_elapsed >= total_timeout:
                    raise NdjsonTimeoutError(
                        "总执行时间超过 {:.0f} 秒上限".format(total_timeout),
                        TimeoutType.TOTAL,
                    )

                # startup timeout — 始终生效（进程活着但从未输出过任何事件）
                if not first_event_received and idle_elapsed >= startup_timeout:
                    raise NdjsonTimeoutError(
                        "启动后 {:.0f} 秒未收到任何事件".format(idle_elapsed),
                        TimeoutType.STARTUP,
                    )

                # idle timeout — 始终生效
                # 有 --include-partial-messages 后 stream_event 持续输出，
                # 只有真正卡死（无任何 NDJSON 输出）才会触发
                if first_event_received and idle_elapsed >= idle_timeout:
                    raise NdjsonTimeoutError(
                        "已 {:.0f} 秒无新事件输出".format(idle_elapsed),
                        TimeoutType.IDLE,
                    )

                time.sleep(self.POLL_INTERVAL)

    def _flush_line_buffer(self):
        """Fix 5.6: 退出前刷 _line_buffer 残留(末尾无 \\n 的最后一行)。
        agent_window kill 时 NDJSON 写入若缺最后 \\n,最后一条 result 事件会丢,
        与 ndjson_parser 的 drain bug 联动。退出前尝试解析 buffer 内的不完整行。
        """
        if not self._line_buffer.strip():
            return
        try:
            event = json.loads(self._line_buffer)
            self._line_buffer = ""
            if isinstance(event, dict):
                yield event
        except (json.JSONDecodeError, ValueError):
            self._line_buffer = ""  # 无效 JSON 直接丢弃
            return

    def _read_new_ndjson_lines(self) -> List[str]:
        """从 NDJSON 文件读取新增的完整行。
        使用二进制模式 + 手动 decode，确保偏移量是真正的字节偏移，
        避免 Python 文本模式下 tell() 返回不透明位置标记的问题（尤其是 Windows）。
        """
        if not os.path.isfile(self._ndjson_path):
            return []

        try:
            file_size = os.path.getsize(self._ndjson_path)
            # Fix 10: 文件被截断或重写时（如 cleanup），重置 offset 避免读到半行 JSON
            if file_size < self._ndjson_offset:
                self._ndjson_offset = 0
                self._line_buffer = ""
            with open(self._ndjson_path, "rb") as f:
                f.seek(self._ndjson_offset)
                new_data_bytes = f.read()
                self._ndjson_offset = f.tell()
        except (IOError, OSError):
            return []

        if not new_data_bytes:
            return []

        new_data = new_data_bytes.decode("utf-8", errors="replace")

        # 拼接缓冲区
        data = self._line_buffer + new_data
        self._line_buffer = ""

        lines = data.split("\n")

        # 最后一个元素可能是不完整行
        if not data.endswith("\n"):
            self._line_buffer = lines[-1]
            lines = lines[:-1]

        # 过滤空行
        return [l.strip() for l in lines if l.strip()]

    def read_new_stderr(self) -> List[str]:
        """读取 stderr 文件新增内容，返回新行列表。
        使用二进制模式确保字节偏移精确。
        """
        if not os.path.isfile(self._stderr_path):
            return []

        try:
            with open(self._stderr_path, "rb") as f:
                f.seek(self._stderr_offset)
                new_data_bytes = f.read()
                self._stderr_offset = f.tell()
        except (IOError, OSError):
            return []

        if not new_data_bytes:
            return []

        new_data = new_data_bytes.decode("utf-8", errors="replace")
        lines = new_data.split("\n")
        return [l.strip() for l in lines if l.strip()]

    def _check_sentinel(self) -> bool:
        """检查 sentinel 文件是否存在（窗口进程已退出）。"""
        return os.path.isfile(self._sentinel_path)

    def check_sentinel(self) -> bool:
        """公开接口：检查 sentinel 文件是否存在。"""
        return self._check_sentinel()

    def get_exit_info(self) -> Optional[dict]:
        """读取 sentinel 文件内容。返回 dict 或 None。
        P-WORK-1.3: JSONDecodeError 时 sleep 50ms 重试 1 次（防止写入未完成的竞争窗口）。
        """
        if not os.path.isfile(self._sentinel_path):
            return None
        for _attempt in range(2):
            try:
                with open(self._sentinel_path, "r", encoding="utf-8") as f:
                    return json.load(f)
            except json.JSONDecodeError:
                if _attempt == 0:
                    import time as _time
                    _time.sleep(0.05)
            except IOError:
                return None
        return None

    def stop(self) -> None:
        """停止轮询。"""
        self._stopped = True

    # ------------------------------------------------------------------
    # 静态方法：复用 NdjsonStreamReader 的解析逻辑
    # ------------------------------------------------------------------

    @staticmethod
    def extract_text(event):
        return NdjsonStreamReader.extract_text(event)

    @staticmethod
    def extract_tool_uses(event):
        return NdjsonStreamReader.extract_tool_uses(event)

    @staticmethod
    def is_result_event(event):
        return NdjsonStreamReader.is_result_event(event)

    @staticmethod
    def extract_session_id(event):
        return NdjsonStreamReader.extract_session_id(event)
