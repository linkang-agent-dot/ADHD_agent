#!/usr/bin/env python3
"""GRFal API Caller - Direct HTTP interface to GRFal AI tools.

Calls GRFal tools via the single-envelope task API (2026-06):
    POST /api/tasks {tool, params, wait}  → {success, task_id, status, result?, long_running?}
    GET  /api/tasks/{task_id}             → {…, status, progress, result?(terminal only)}
Short tasks complete inline within the wait window (one round trip); long_running tools
are forced to wait=0 server-side (echoed via `long_running: true`) and default to
background mode here (--check-task to poll). No client-side tool lists — routing is
entirely server-driven.
Supports local file → base64 conversion for file inputs.
Supports long-lived token auth with auto-refresh and automatic device flow.

Usage:
    python call_grfal.py --tool generate_image --params '{"prompt": "a cat", "model": "gemini"}'
    python call_grfal.py --tool remove_background --file image_paths=C:/path/photo.png
    python call_grfal.py --tool generate_video --params '{"prompt":"sunset"}' --timeout 600
    python call_grfal.py --list-tools
    python call_grfal.py --report-feedback feedback.json

Auth (zero-config):
    First run automatically opens browser for device flow authorization.
    Use --no-auth-interactive to disable auto browser auth.

Auth setup (manual/headless):
    python call_grfal.py --auth-bootstrap          # Get tokens via active login session
    python call_grfal.py --set-refresh-token <tok>  # Or manually save a refresh token
"""

import argparse
import atexit
import base64
import json
import mimetypes
import os
import re
import socket
import ssl
import sys
import tempfile
import time
import urllib.request
import urllib.error
import urllib.parse
import webbrowser

# 内网固定域名（DNS → 公司代理 172.20.90.129 → 后端 172.20.90.45:6018）
# 使用公司代理的 DigiCert 正式证书，无需跳过验证
DEFAULT_API_URL = "https://grfal.tap4fun.com"
# 和域名指向同一后端的 IP（可以互相重写 URL）
SAME_HOST_IP = "http://172.20.90.45:6018"
# 回退 URL 列表（按优先级排序）。
# 历史：曾含旧服务器 172.20.90.200（独立机器）——2026-06 实测端口已死、自 initial commit
# 即为遗留，随单信封化一并移除。
FALLBACK_URLS = [
    "http://172.20.90.45:6018",   # 主后端 IP（和域名同后端，可重写）
]
DEFAULT_TIMEOUT = 300  # 5 minutes
MAX_FILE_SIZE_MB = 20  # Warn above this size
MAX_RETRIES = 2  # Retry on transient network errors
RETRY_DELAY = 2  # Seconds between retries

# POST /api/tasks 的默认阻塞窗口（秒）：对齐服务端旧 /api/call 短路窗口（60s），且在服务端
# clamp 上限（GRFAL_TASKS_WAIT_MAX_S，默认 90）与 Cloudflare ~100s 空闲切断之内。
# 短任务在窗口内完成 → 一次往返拿终态；long_running 工具服务端强制 wait=0（CLI 不用判断）。
DEFAULT_WAIT_S = 60

# 历史：这里曾维护 VIDEO_TOOLS / ASYNC_TOOLS / BACKGROUND_TOOLS 三张静态 long_running 名单
# 做客户端路由。单信封化后路由完全服务端化（@tool(long_running=True) → 信封回显），名单作废。

# 轮询配置
POLL_INITIAL_WAIT = 30    # 轮询预算下限的组成部分（历史：提交后首次等待）
POLL_INTERVAL = 15        # 轮询间隔

ALL_TOOLS = [
    "generate_image", "generate_video", "generate_3d",
    "upscale_image", "remove_background", "replace_background",
    "image_resize", "image_remove_lighting",
    "image_group_photo", "image_camera_angle", "image_keyframe",
    "image_layered", "image_split",
    "lora_generation",
    "video_upscale", "video_modify", "video_to_audio",
    "video_lipsync", "video_portrait", "video_avatar",
    "video_reframe", "video_remove_background", "video_speed",
    "export_sbs_video",
    "virtual_tryon", "describe_media", "synthesize_card",
    "correct_yellow_tint", "vector_generation",
    "screenshot_localization", "pdf_enhancement", "pdf_compression",
    "reduce_face", "train_model", "creative_workflow", "auto_prompt_full_auto",
    # 图像/视频处理补充
    "restore_image", "image_batch_edit", "image_mask_edit", "image_erase",
    "generate_panorama", "video_inpainting", "video_remove_watermark",
    "video_layer", "extract_video_frames", "video_compression",
    "url_video_download", "seedance_prompt_reverse",
    # 精灵图
    "video_to_sprite_sheet", "character_sprite_pipeline",
    # 3D / 材质
    "segment_3d_model", "remesh_3d_model", "generate_motion", "generate_pbr_material",
    # 音频
    "text_to_speech", "voice_clone", "generate_music", "generate_sound_effect",
    "separate_stems", "analyze_audio",
    # 人脸 / 表情
    "face_swap", "liveportrait",
    # LoRA 训练查询
    "query_training_status",
]

# Skill 版本（2026-11-25 版本检查）：每个请求带 X-GRFal-Skill-Version，服务端响应头
# X-GRFal-Skill-Latest / X-GRFal-Skill-Min 来自 grfal 仓库 config/skill_version.json。
# 落后时退出前往 stderr 打一行 {"skill_update": {...}}（stdout 结果 JSON 不变）。
# 发版值得提醒用户时：把这里和 grfal 的 config/skill_version.json `latest` 改成同一个值；
# 格式 YYYY.MM.DD（同日多次加 .N）。
SKILL_VERSION = "2026.11.25"
SKILL_VERSION_HEADER = "X-GRFal-Skill-Version"
SKILL_UPDATE_REMIND_INTERVAL_S = 24 * 3600  # recommended 级提示节流；required 每次都提示

# Token cache file for long-lived auth
TOKEN_STORE_DIR = os.path.join(os.path.expanduser("~"), ".config", "grfal-api")
TOKEN_STORE_PATH = os.path.join(TOKEN_STORE_DIR, "token_store.json")
UPDATE_NOTICE_PATH = os.path.join(TOKEN_STORE_DIR, "update_notice.json")
# Refresh early: treat token as expired 5 minutes before actual expiry
TOKEN_EXPIRY_BUFFER = 300

# Device flow polling config
DEVICE_POLL_DEFAULT_INTERVAL = 5  # seconds between polls
DEVICE_POLL_MAX_WAIT = 300  # 5 minutes max wait for user authorization


MIME_MAP = {
    ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
    ".webp": "image/webp", ".gif": "image/gif", ".bmp": "image/bmp",
    ".tiff": "image/tiff", ".tif": "image/tiff",
    ".mp4": "video/mp4", ".webm": "video/webm", ".mov": "video/quicktime",
    ".avi": "video/x-msvideo", ".mkv": "video/x-matroska",
    ".mp3": "audio/mpeg", ".wav": "audio/wav", ".ogg": "audio/ogg",
    ".flac": "audio/flac", ".aac": "audio/aac",
    ".glb": "model/gltf-binary", ".gltf": "model/gltf+json",
    ".obj": "text/plain", ".fbx": "application/octet-stream",
    ".pdf": "application/pdf", ".zip": "application/zip",
}


def get_base_url(args_url):
    """Resolve base URL: --url > env var > default (domain URL)."""
    if args_url:
        return args_url.rstrip("/")
    env_url = os.environ.get("GRFAL_API_URL")
    if env_url:
        return env_url.rstrip("/")
    return DEFAULT_API_URL


def _load_token_store():
    """Load cached tokens from disk. Returns dict or empty dict."""
    try:
        with open(TOKEN_STORE_PATH, "r") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError, OSError):
        return {}


def _save_token_store(data):
    """Atomically save token store to disk."""
    os.makedirs(TOKEN_STORE_DIR, mode=0o700, exist_ok=True)
    tmp_fd, tmp_path = tempfile.mkstemp(dir=TOKEN_STORE_DIR, suffix=".tmp")
    try:
        with os.fdopen(tmp_fd, "w") as f:
            json.dump(data, f, indent=2)
        os.replace(tmp_path, TOKEN_STORE_PATH)
        os.chmod(TOKEN_STORE_PATH, 0o600)
    except Exception:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise


def _cached_access_token():
    """Return cached access_token if it exists and is not expired."""
    store = _load_token_store()
    access = store.get("access_token")
    expires_at = store.get("expires_at", 0)
    if access and time.time() < expires_at - TOKEN_EXPIRY_BUFFER:
        return access
    return None


def _refresh_token_value():
    """Return refresh token from env or cache."""
    env_rt = os.environ.get("GRFAL_REFRESH_TOKEN")
    if env_rt:
        return env_rt
    store = _load_token_store()
    return store.get("refresh_token")


def _do_token_refresh(base_url, refresh_token, insecure=False):
    """Call /auth/agent-token/refresh to get new access+refresh tokens.

    Returns (access_token, refresh_token, expires_in) or None on failure.
    """
    url = f"{base_url}/auth/agent-token/refresh"
    payload = json.dumps({"refresh_token": refresh_token}).encode("utf-8")
    req = urllib.request.Request(
        url, data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    ssl_context = None
    if base_url.startswith("https://"):
        ssl_context = ssl.create_default_context()
        if insecure:
            ssl_context.check_hostname = False
            ssl_context.verify_mode = ssl.CERT_NONE

    try:
        with _urlopen(req, timeout=30, context=ssl_context) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except Exception as e:
        print(json.dumps({"warning": f"Token refresh failed: {e}"}), file=sys.stderr)
        return None

    new_access = data.get("access_token")
    new_refresh = data.get("refresh_token")
    expires_in = data.get("expires_in", 43200)  # default 12h

    if not new_access:
        print(json.dumps({"warning": f"Token refresh returned no access_token: {data}"}), file=sys.stderr)
        return None

    # Save to cache
    store = _load_token_store()
    store["access_token"] = new_access
    if new_refresh:
        store["refresh_token"] = new_refresh
    store["expires_at"] = int(time.time()) + expires_in
    _save_token_store(store)

    print(json.dumps({"info": "Token refreshed and cached successfully"}), file=sys.stderr)
    return new_access


def _do_auth_bootstrap(base_url, insecure=False):
    """Call /auth/agent-token to get initial access+refresh tokens.

    Requires an active login session (cookie-based). For same-machine usage.
    Returns True on success.
    """
    url = f"{base_url}/auth/agent-token"
    req = urllib.request.Request(url, method="GET")

    ssl_context = None
    if base_url.startswith("https://"):
        ssl_context = ssl.create_default_context()
        if insecure:
            ssl_context.check_hostname = False
            ssl_context.verify_mode = ssl.CERT_NONE

    try:
        with _urlopen(req, timeout=30, context=ssl_context) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")
        print(json.dumps({
            "success": False,
            "error": f"Auth bootstrap failed (HTTP {e.code}): {body[:500]}. "
                     "Ensure you have an active login session on this machine."
        }))
        return False
    except Exception as e:
        print(json.dumps({"success": False, "error": f"Auth bootstrap failed: {e}"}))
        return False

    access = data.get("access_token")
    refresh = data.get("refresh_token")
    expires_in = data.get("expires_in", 43200)

    if not access or not refresh:
        print(json.dumps({
            "success": False,
            "error": f"Auth bootstrap returned incomplete tokens: {data}"
        }))
        return False

    store = {
        "access_token": access,
        "refresh_token": refresh,
        "expires_at": int(time.time()) + expires_in,
    }
    _save_token_store(store)

    # Try upgrading to long-lived token (silently fails if server doesn't support it)
    _try_upgrade_to_long_lived_token(base_url, access, insecure=insecure)

    # Re-read store in case upgrade succeeded
    final_store = _load_token_store()
    final_expires_in = final_store.get("expires_at", 0) - int(time.time())

    print(json.dumps({
        "success": True,
        "message": "Auth bootstrap successful. Tokens cached.",
        "token_store": TOKEN_STORE_PATH,
        "access_expires_in": f"{final_expires_in // 86400}d" if final_expires_in > 86400 else f"{expires_in // 3600}h",
        "refresh_note": "Refresh token is valid for 30 days and will auto-renew.",
    }, indent=2))
    return True


def _is_interactive():
    """Check if we're in an interactive environment (stdin is a tty)."""
    try:
        return sys.stdin.isatty()
    except Exception:
        return False


def _do_device_flow_auth(base_url, insecure=False):
    """Automatic interactive auth via device flow.

    1. POST /auth/agent-token/device/start → device_code, verification_url, etc.
    2. Open browser to verification_url (or print URL on failure)
    3. Poll POST /auth/agent-token/device/poll with device_code
    4. On success, save tokens to token_store.json and return access_token
    """
    ssl_context = _get_ssl_context(base_url, insecure)

    # Step 1: Start device flow
    start_url = f"{base_url}/auth/agent-token/device/start"
    req = urllib.request.Request(
        start_url, data=b"{}",
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with _urlopen(req, timeout=30, context=ssl_context) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except Exception as e:
        print(json.dumps({"warning": f"Device flow start failed: {e}"}), file=sys.stderr)
        return None

    device_code = data.get("device_code")
    verification_url = data.get("verification_url")
    user_code = data.get("user_code")
    interval = data.get("interval", DEVICE_POLL_DEFAULT_INTERVAL)
    expires_in = data.get("expires_in", DEVICE_POLL_MAX_WAIT)

    if not device_code or not verification_url:
        print(json.dumps({"warning": f"Device flow returned incomplete data: {data}"}), file=sys.stderr)
        return None

    # Step 2: Try to open browser, fall back to printing URL
    browser_opened = False
    try:
        browser_opened = webbrowser.open(verification_url)
    except Exception:
        pass

    if browser_opened:
        print(json.dumps({"info": "Browser opened for authorization."}), file=sys.stderr)
    else:
        print(json.dumps({"info": "Could not open browser automatically."}), file=sys.stderr)

    print(f"\n  Please visit: {verification_url}", file=sys.stderr)
    if user_code:
        print(f"  Enter code:   {user_code}", file=sys.stderr)
    print("  Waiting for authorization...\n", file=sys.stderr)

    # Step 3: Poll for authorization
    poll_url = f"{base_url}/auth/agent-token/device/poll"
    start_time = time.time()

    while time.time() - start_time < expires_in:
        time.sleep(interval)

        poll_payload = json.dumps({"device_code": device_code}).encode("utf-8")
        poll_req = urllib.request.Request(
            poll_url, data=poll_payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )

        try:
            with _urlopen(poll_req, timeout=30, context=ssl_context) as resp:
                poll_data = json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", errors="replace")
            try:
                poll_data = json.loads(body)
            except json.JSONDecodeError:
                print(json.dumps({"warning": f"Device poll error: HTTP {e.code}"}), file=sys.stderr)
                continue

            # Handle standard device flow error codes
            error_code = poll_data.get("error")
            if error_code == "authorization_pending":
                continue
            elif error_code == "slow_down":
                interval = min(interval + 5, 30)
                continue
            elif error_code == "expired_token":
                print(json.dumps({"warning": "Device code expired. Please try again."}), file=sys.stderr)
                return None
            elif error_code == "access_denied":
                print(json.dumps({"warning": "Authorization denied by user."}), file=sys.stderr)
                return None
            else:
                print(json.dumps({"warning": f"Device poll error: {poll_data}"}), file=sys.stderr)
                continue
        except Exception as e:
            print(json.dumps({"warning": f"Device poll failed: {e}"}), file=sys.stderr)
            continue

        # Success - got tokens
        access = poll_data.get("access_token")
        refresh = poll_data.get("refresh_token")
        exp_in = poll_data.get("expires_in", 43200)

        if access:
            store = {
                "access_token": access,
                "expires_at": int(time.time()) + exp_in,
            }
            if refresh:
                store["refresh_token"] = refresh
            _save_token_store(store)
            print(json.dumps({
                "info": "Device flow auth successful. Tokens cached.",
                "token_store": TOKEN_STORE_PATH,
            }), file=sys.stderr)
            # Try upgrading to long-lived token (silently fails if server doesn't support it)
            _try_upgrade_to_long_lived_token(base_url, access, insecure=insecure)
            return _cached_access_token() or access

    print(json.dumps({"warning": "Device flow timed out waiting for authorization."}), file=sys.stderr)
    return None


def _try_upgrade_to_long_lived_token(base_url, access_token, insecure=False):
    """Try to upgrade access_token to a long-lived token via /auth/agent-token/upgrade.

    On success, overwrites token_store with the long-lived token.
    On failure (server doesn't support it, network error), silently returns without changes.
    """
    url = f"{base_url}/auth/agent-token/upgrade"
    req = urllib.request.Request(
        url, data=b"{}",
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {access_token}",
        },
        method="POST",
    )

    ssl_context = _get_ssl_context(base_url, insecure)

    try:
        with _urlopen(req, timeout=30, context=ssl_context) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except Exception as e:
        print(json.dumps({"info": f"Long-lived token upgrade skipped: {e}"}), file=sys.stderr)
        return

    long_access = data.get("access_token")
    long_expires_in = data.get("expires_in")
    if not long_access or not long_expires_in:
        return

    store = {
        "access_token": long_access,
        "expires_at": int(time.time()) + long_expires_in,
    }
    _save_token_store(store)
    print(json.dumps({
        "info": f"Upgraded to long-lived token ({long_expires_in // 86400}d).",
    }), file=sys.stderr)


def _sign_jwt():
    """Auto-sign a short-lived JWT using GRFAL_AGENT_JWT_SECRET."""
    try:
        import jwt
    except ImportError:
        print(json.dumps({
            "warning": "PyJWT not installed, cannot auto-sign JWT. pip install PyJWT"
        }), file=sys.stderr)
        return None

    secret = os.environ.get("GRFAL_AGENT_JWT_SECRET")
    if not secret:
        return None

    now = int(time.time())
    ttl = int(os.environ.get("GRFAL_AGENT_JWT_TTL", "300"))
    username = os.environ.get("GRFAL_AGENT_USERNAME", "openclaw-skill")

    claims = {
        "sub": os.environ.get("GRFAL_AGENT_USER_ID", "openclaw-skill"),
        "username": username,
        "name": username,
        "iat": now,
        "exp": now + ttl,
    }

    # scopes: comma or space separated
    scopes_raw = os.environ.get("GRFAL_AGENT_SCOPES", "")
    if scopes_raw:
        claims["scopes"] = [s.strip() for s in scopes_raw.replace(",", " ").split() if s.strip()]
    else:
        claims["scopes"] = []

    # optional issuer / audience
    iss = os.environ.get("GRFAL_AGENT_JWT_ISSUER")
    if iss:
        claims["iss"] = iss
    aud = os.environ.get("GRFAL_AGENT_JWT_AUDIENCE")
    if aud:
        claims["aud"] = aud

    return jwt.encode(claims, secret, algorithm="HS256")


def get_bearer_token(cli_token=None, base_url=None, insecure=False, auth_interactive=True):
    """Resolve bearer token (priority high→low):
    1. --bearer-token CLI arg
    2. GRFAL_BEARER_TOKEN env
    3. Cached access_token (if not expired)
    4. Refresh via GRFAL_REFRESH_TOKEN or cached refresh_token
    5. Fallback: auto-sign JWT (legacy)
    6. Interactive device flow (if auth_interactive=True and tty available)
    """
    # 1. CLI
    if cli_token:
        return cli_token
    # 2. Env
    env_token = os.environ.get("GRFAL_BEARER_TOKEN")
    if env_token:
        return env_token
    # 3. Cached access token
    cached = _cached_access_token()
    if cached:
        return cached
    # 4. Refresh flow
    rt = _refresh_token_value()
    if rt and base_url:
        refreshed = _do_token_refresh(base_url, rt, insecure=insecure)
        if refreshed:
            _try_upgrade_to_long_lived_token(base_url, refreshed, insecure=insecure)
            return _cached_access_token() or refreshed
    # 5. Legacy JWT signing
    jwt_token = _sign_jwt()
    if jwt_token:
        return jwt_token
    # 6. Interactive device flow (automatic browser authorization)
    if auth_interactive and base_url:
        if _is_interactive():
            print(json.dumps({
                "info": "No token available. Starting automatic device flow authorization..."
            }), file=sys.stderr)
            device_token = _do_device_flow_auth(base_url, insecure=insecure)
            if device_token:
                return device_token
        else:
            print(json.dumps({
                "warning": "No token available. Non-interactive environment detected. "
                           "Run interactively to auto-authorize via browser, "
                           "or use --auth-bootstrap / --set-refresh-token."
            }), file=sys.stderr)
    return None


def _build_headers(content_type="application/json", bearer_token=None):
    """Build HTTP headers with optional Authorization."""
    headers = {}
    if content_type:
        headers["Content-Type"] = content_type
    if bearer_token:
        headers["Authorization"] = f"Bearer {bearer_token}"
    return headers


# ============== Skill 版本检查 ==============

_server_skill_policy = {}  # 最近一次响应头里的 {"latest": ..., "min": ...}


def _parse_skill_version(value):
    """'2026.11.25' / '2026.11.25.2' → 整数元组；非法 → None（不参与比较）。与服务端同口径。"""
    if not isinstance(value, str):
        return None
    m = re.fullmatch(r"(\d{4})\.(\d{1,2})\.(\d{1,2})(?:\.(\d+))?", value.strip())
    if not m:
        return None
    return tuple(int(g) if g is not None else 0 for g in m.groups())


def _skill_version_lt(a, b):
    pa, pb = _parse_skill_version(a), _parse_skill_version(b)
    return pa is not None and pb is not None and pa < pb


def _record_skill_policy(headers):
    if headers is None:
        return
    try:
        latest = headers.get("X-GRFal-Skill-Latest")
        minimum = headers.get("X-GRFal-Skill-Min")
    except Exception:
        return
    if latest or minimum:
        _server_skill_policy.clear()
        _server_skill_policy.update(latest=latest, min=minimum)


def _urlopen(req, *args, **kwargs):
    """所有请求的统一出口：带上 skill 版本头，并从响应（含 HTTPError）记下服务端版本策略。"""
    if isinstance(req, urllib.request.Request):
        req.add_header(SKILL_VERSION_HEADER, SKILL_VERSION)
    try:
        resp = urllib.request.urlopen(req, *args, **kwargs)
    except urllib.error.HTTPError as e:
        _record_skill_policy(getattr(e, "headers", None))
        raise
    _record_skill_policy(getattr(resp, "headers", None))
    return resp


# 导入时就算好：atexit 钩子在解释器收尾阶段跑，那时 __main__.__file__ 已被清掉（NameError）。
_SKILL_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace("\\", "/")


def _skill_dir():
    return _SKILL_DIR


def _skill_update_notice(policy, now=None, state_path=None):
    """据服务端策略决定是否提示更新；返回 notice dict 或 None。recommended 级按 latest 节流。"""
    latest, minimum = policy.get("latest"), policy.get("min")
    command = f'git -C "{_skill_dir()}" pull --ff-only'
    if _skill_version_lt(SKILL_VERSION, minimum):
        return {
            "level": "required", "current": SKILL_VERSION, "min": minimum, "latest": latest,
            "message": f"grfal-api skill 版本 {SKILL_VERSION} 低于服务端最低兼容版本 {minimum}，"
                       "部分调用可能失败：请先运行 command 更新 skill，再重试。",
            "command": command,
        }
    if not _skill_version_lt(SKILL_VERSION, latest):
        return None
    now = time.time() if now is None else now
    state_path = state_path or UPDATE_NOTICE_PATH
    try:
        with open(state_path, "r", encoding="utf-8") as f:
            state = json.load(f)
    except (OSError, ValueError):
        state = {}
    if (isinstance(state, dict) and state.get("latest") == latest
            and now - float(state.get("notified_at", 0)) < SKILL_UPDATE_REMIND_INTERVAL_S):
        return None
    try:
        os.makedirs(os.path.dirname(state_path), exist_ok=True)
        with open(state_path, "w", encoding="utf-8") as f:
            json.dump({"latest": latest, "notified_at": now}, f)
    except OSError:
        pass  # 记不下节流状态只会多提示，不影响调用
    return {
        "level": "recommended", "current": SKILL_VERSION, "latest": latest,
        "message": f"grfal-api skill 有新版本 {latest}（当前 {SKILL_VERSION}），建议更新。",
        "command": command,
    }


def _emit_skill_update_notice():
    """atexit 钩子：有提示就往 stderr 打一行 JSON。任何异常都吞掉，绝不影响退出码。"""
    try:
        if not _server_skill_policy:
            return
        notice = _skill_update_notice(_server_skill_policy)
        if notice:
            print(json.dumps({"skill_update": notice}, ensure_ascii=False), file=sys.stderr)
    except Exception:
        pass


def _format_auth_error(status_code, body):
    """Format helpful error message for 401/403 auth failures."""
    hint = ""
    if status_code == 401:
        hint = (
            " | Auth hint: re-run the command in an interactive terminal — "
            "the script will automatically open a browser for authorization. "
            "Use --no-auth-interactive to disable auto browser auth. "
            "Alternative: --auth-bootstrap (requires active login session), "
            "--set-refresh-token <token>, or GRFAL_BEARER_TOKEN env var."
        )
    elif status_code == 403:
        hint = (
            " | Scope hint: token may be expired. Try re-authorizing via device flow "
            "(re-run in interactive terminal) or --auth-bootstrap to re-bootstrap. "
            "Check GRFAL_AGENT_SCOPES and permissions for this operation."
        )
    return f"HTTP {status_code}: {body[:500]}{hint}"


def rewrite_urls(result, from_url, to_url):
    """Rewrite URLs in result (for fallback mode where IP was used)."""
    if not result or not from_url or not to_url:
        return result
    json_str = json.dumps(result, ensure_ascii=False)
    json_str = json_str.replace(from_url, to_url)
    return json.loads(json_str)


def absolutize_output_urls(result, prefix_url):
    """给后端返回的 /api/output/... 相对路径前缀为 prefix_url，得到可直达 URL。

    自建 runtime 引擎下，/api/call 返回的是相对路径（如
    "/api/output/xxx.png"），需要由客户端按请求来源补全 host。
    """
    if not result or not prefix_url:
        return result
    prefix = prefix_url.rstrip("/")
    json_str = json.dumps(result, ensure_ascii=False)
    # 只对以 / 开头且 host 段缺失的 /api/output/... 前缀化
    json_str = re.sub(
        r'"(\\?/api/output/[^"]+)"',
        lambda m: f'"{prefix}{m.group(1)}"',
        json_str,
    )
    return json.loads(json_str)


def postprocess_result_urls(result, source_url, public_url=None):
    """统一对成功结果里的 URL 做后处理，供「同步 /api/call」与「后台 --check-task」两条路共用：
      ① fallback IP / 同机 IP → 域名重写（rewrite_urls）
      ② 自建 runtime 返回的 /api/output/... 相对路径 → 绝对 URL（absolutize_output_urls）

    历史坑：这段后处理过去只内联在同步路里，--check-task 路直接打印 get_task_result 原样结果，
    导致**同一工具走短路内联拿到绝对 URL、走后台轮询拿到相对路径**，形态不一致（多形态派生 bug）。
    抽成共用函数后两条路对齐。逻辑与原同步路内联块逐行等价（prefix 选取规则不变）。
    """
    if not isinstance(result, dict) or not result.get("success"):
        return result
    if public_url and public_url.lower() != "none":
        # 用户显式指定 public URL：先把源 URL 重写过去，再以它作绝对化前缀
        result = rewrite_urls(result, source_url, public_url.rstrip("/"))
        prefix = public_url.rstrip("/")
    else:
        # 只对和域名同机器的 IP 重写为域名；其他 IP（旧服务器，文件在别的机器）保持原样
        if source_url == SAME_HOST_IP:
            result = rewrite_urls(result, source_url, DEFAULT_API_URL)
        prefix = source_url
    result = absolutize_output_urls(result, prefix)
    return result


def file_to_base64(file_path):
    """Convert local file to base64 data URI."""
    abs_path = os.path.abspath(file_path)
    if not os.path.exists(abs_path):
        raise FileNotFoundError(f"File not found: {abs_path}")

    # Check file size
    size_mb = os.path.getsize(abs_path) / (1024 * 1024)
    if size_mb > MAX_FILE_SIZE_MB:
        print(
            json.dumps({
                "warning": f"File is {size_mb:.1f}MB (>{MAX_FILE_SIZE_MB}MB). "
                           f"Consider using a public URL instead for better performance."
            }),
            file=sys.stderr,
        )

    # Determine MIME type
    mime_type, _ = mimetypes.guess_type(abs_path)
    if not mime_type:
        ext = os.path.splitext(abs_path)[1].lower()
        mime_type = MIME_MAP.get(ext, "application/octet-stream")

    with open(abs_path, "rb") as f:
        data = f.read()

    encoded = base64.b64encode(data).decode("ascii")
    return f"data:{mime_type};base64,{encoded}"


def inject_files(params, file_args):
    """Inject local files as base64 data URIs into params.

    file_args: list of "param_key=file_path" strings.
    Multiple files with the same key are collected into a list.
    """
    if not file_args:
        return params

    file_map = {}
    for entry in file_args:
        if "=" not in entry:
            raise ValueError(
                f"Invalid --file format: '{entry}'. Expected: param_key=file_path"
            )
        key, path = entry.split("=", 1)
        b64 = file_to_base64(path)

        if key in file_map:
            if isinstance(file_map[key], list):
                file_map[key].append(b64)
            else:
                file_map[key] = [file_map[key], b64]
        else:
            file_map[key] = b64

    # Merge into params (file values override existing keys)
    for key, value in file_map.items():
        # If param already has a list value and we have a single file, wrap in list
        existing = params.get(key)
        if isinstance(existing, list) and not isinstance(value, list):
            existing.append(value)
        else:
            params[key] = value

    return params


def _is_unaccepted_conn_error(reason) -> bool:
    """连接错误是否【可证明请求未被服务端受理】——只有这类才能安全重试/换 fallback 重提交。

    拒绝（refused）/ DNS 解析失败 / 握手前失败 = 请求根本没送出去，重发零风险；
    reset / broken pipe / 响应读取中断 = 请求可能已被受理（任务可能已起工作流），
    重发会以新 task_id 再起一条 → 长任务双跑双计费。
    """
    if isinstance(reason, (ConnectionRefusedError, socket.gaierror)):
        return True
    text = str(reason).lower()
    return ("refused" in text or "getaddrinfo" in text or "name or service not known"
            in text or "nodename nor servname" in text)


def _seedance_resolution_params(tool_name, params):
    """Apply the skill's preview default and compatibility cap before submission."""
    model_key = {"generate_video": "model", "shot_composer_generate": "video_model"}.get(tool_name)
    if model_key is None:
        return params
    model = params.get(model_key, "seadance25")
    is_draft_model = model in ("seadance25", "seedance", "jimeng", "doubao", "即梦", "bytedance")
    if not is_draft_model and model not in ("seadance", "seadance_mini", "jimeng_v2"):
        return params
    resolution = params.get("resolution")
    token = resolution.strip().lower() if isinstance(resolution, str) else resolution
    if token in ("768p", "1080p", "true_1080p", "2k", "4k"):
        return {**params, "resolution": "720p"}
    if is_draft_model and (token is None or token == ""):
        return {**params, "resolution": "draft"}
    return params


def submit_task(base_url, tool_name, params, wait, insecure=False, bearer_token=None):
    """POST /api/tasks {tool, params, wait} → 单信封 {success, task_id, status, result?, long_running?}。

    wait>0 时短任务在窗口内完成 → status=completed/failed + result 内联（一次往返）；
    long_running 工具服务端强制 wait=0 并回显。

    重试纪律（防双跑双计费）：只重试【可证明未受理】的连接错误（refused/DNS/SSL 握手）；
    reset 等中途断连不重试，并在返回 dict 标 `submitted_maybe: true` 让 main() 跳过
    fallback 重提交——task_id 由服务端生成，盲目重发 = 同一任务（可能是 40min 训练）跑多份。
    """
    url = f"{base_url}/api/tasks"
    params = _seedance_resolution_params(tool_name, params)
    payload = json.dumps({"tool": tool_name, "params": params, "wait": wait}).encode("utf-8")

    req = urllib.request.Request(
        url,
        data=payload,
        headers=_build_headers(bearer_token=bearer_token),
        method="POST",
    )

    ssl_context = _get_ssl_context(base_url, insecure)

    # socket 超时 = 阻塞窗口 + 余量，与 --timeout（轮询预算）解耦：
    # 协议上服务端最多 hold wait 秒（long_running 秒回），更大的 socket 超时只会让
    # 隧道半开/服务端 hang 的失败从 ~90s 拖到几分钟才报。
    http_timeout = wait + 30

    last_error = None
    for attempt in range(MAX_RETRIES + 1):
        try:
            with _urlopen(req, timeout=http_timeout, context=ssl_context) as resp:
                # 原样返回单信封。非终态的轮询【不在这里做】——放到 main() 的 fallback 之后，
                # 避免「提交已成功但轮询阶段瞬时断网」被 fallback 当成连接失败而在 fallback url
                # 上重提交同一任务（双跑/双计费）。
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            # HTTP errors are not retryable (business logic errors)
            body = e.read().decode("utf-8", errors="replace")
            if e.code in (401, 403):
                return {"success": False, "error": _format_auth_error(e.code, body)}
            try:
                parsed = json.loads(body)
            except json.JSONDecodeError:
                return {"success": False, "error": f"HTTP {e.code}: {body[:500]}"}
            if isinstance(parsed, dict) and ("success" in parsed or "error" in parsed):
                return parsed       # 真信封形错误体原样透传
            # FastAPI 默认 detail 形（如旧服务端无 /api/tasks 的 404）→ 归一成可读信封
            return {"success": False, "error": f"HTTP {e.code}: {body[:500]}"}
        except urllib.error.URLError as e:
            reason = e.reason
            reason_str = str(reason)
            # SSL certificate errors - give helpful message
            if "CERTIFICATE_VERIFY_FAILED" in reason_str or "certificate" in reason_str.lower():
                return {
                    "success": False,
                    "error": f"SSL certificate error: {reason_str}. "
                             f"Use --insecure to skip verification, or install the CA certificate.",
                }
            if _is_unaccepted_conn_error(reason):
                # 未受理的连接失败：安全重试（同旧 call_api 语义），耗尽后允许 fallback
                last_error = f"Connection failed: {reason_str}. Is GRFal running at {base_url}?"
                if attempt < MAX_RETRIES:
                    time.sleep(RETRY_DELAY)
                    continue
                return {"success": False, "error": last_error}
            # 中途断连（reset 等）：请求可能已被受理，不重试、不允许 fallback 重提交
            return {"success": False, "submitted_maybe": True,
                    "error": f"Connection interrupted mid-request: {reason_str}. "
                             f"任务可能已被服务端受理，请勿盲目重提交；可稍后用任务中心核对。"}
        except Exception as e:
            error_name = type(e).__name__
            error_str = str(e).lower()
            if "timeout" in error_name.lower() or "timed out" in error_str:
                # 超时不可重试：请求大概率已送达（任务可能在跑），标记防 fallback 重提交
                return {
                    "success": False, "submitted_maybe": True,
                    "error": f"Request timed out after {http_timeout}s. "
                             f"任务可能仍在服务端跑，请勿盲目重提交。",
                }
            # 其余本地异常（构造请求失败等）：未发出，安全重试
            last_error = f"{error_name}: {e}"
            if attempt < MAX_RETRIES:
                time.sleep(RETRY_DELAY)
                continue
            return {"success": False, "error": last_error}

    return {"success": False, "error": last_error or "Unknown error"}


def _get_ssl_context(base_url, insecure=False):
    """获取 SSL 上下文"""
    if not base_url.startswith("https://"):
        return None
    ssl_context = ssl.create_default_context()
    if insecure:
        ssl_context.check_hostname = False
        ssl_context.verify_mode = ssl.CERT_NONE
    return ssl_context


def get_task(base_url, task_id, insecure=False, bearer_token=None):
    """GET /api/tasks/{task_id} → 单信封（status + 终态 result 一次拿全）。"""
    url = f"{base_url}/api/tasks/{task_id}"
    req = urllib.request.Request(url, method="GET",
                                headers=_build_headers(content_type=None, bearer_token=bearer_token))

    ssl_context = _get_ssl_context(base_url, insecure)

    try:
        with _urlopen(req, timeout=60, context=ssl_context) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")
        if e.code in (401, 403):
            return {"success": False, "error": _format_auth_error(e.code, body)}
        return {"success": False, "error": f"Poll failed: HTTP {e.code}: {body[:500]}"}
    except Exception as e:
        return {"success": False, "error": f"Poll failed: {e}"}


def report_feedback(base_url, report, insecure=False, bearer_token=None):
    """Send the reviewed report once and return the issue receipt."""
    if not bearer_token:
        return {"success": False, "error": _format_auth_error(401, "GRFal login required")}
    req = urllib.request.Request(
        f"{base_url}/api/feedback", method="POST",
        data=json.dumps(report, ensure_ascii=False).encode("utf-8"),
        headers=_build_headers(bearer_token=bearer_token),
    )
    try:
        with _urlopen(req, timeout=30, context=_get_ssl_context(base_url, insecure)) as resp:
            return json.load(resp)
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")
        if e.code in (401, 403):
            return {"success": False, "error": _format_auth_error(e.code, body)}
        if e.code == 404:
            return {"success": False, "error": "This GRFal deployment does not expose /api/feedback."}
        try:
            result = json.loads(body)
        except ValueError:
            result = None
        if isinstance(result, dict) and result.get("success") is False:
            return result
        return {"success": False, "error": f"Feedback failed: HTTP {e.code}"}
    except (OSError, ValueError):
        return {"success": False, "status": "delivery_unconfirmed",
                "error": "No feedback receipt. Keep the report and retry with the same JSON."}


def list_tasks(base_url, status=None, limit=20, insecure=False, bearer_token=None):
    """GET /api/tasks?status=&limit= — 当前用户的任务列表（运行中 + 已完成）。

    status: 可选筛选 running / pending / completed / failed；不传返回全部。
    返回 {"success": True, "count": N, "tasks": [...]}，失败时 {"success": False, "error": ...}。
    （2026-06 由旧 /api/async/list 正名而来，形状不变。）
    """
    params = {"limit": str(limit)}
    if status:
        params["status"] = status
    url = f"{base_url}/api/tasks?{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(url, method="GET",
                                headers=_build_headers(content_type=None, bearer_token=bearer_token))
    ssl_context = _get_ssl_context(base_url, insecure)
    try:
        with _urlopen(req, timeout=60, context=ssl_context) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")
        if e.code in (401, 403):
            return {"success": False, "error": _format_auth_error(e.code, body)}
        return {"success": False, "error": f"List tasks failed: HTTP {e.code}: {body[:500]}"}
    except Exception as e:
        return {"success": False, "error": f"List tasks failed: {e}"}


def list_animations(base_url, insecure=False, bearer_token=None):
    """GET /api/animation-pack — Mixamo 动画包当前清单（服务器 assets/animations/mixamo/ 扫描）。

    返回 {"success": True, "count": N, "animations": [{id,label,category}]}。
    每个 id 拼成 generate_3d 的 animation="mixamo:<id>"。随美术补货变化，故运行时查、不写死文档。
    注：这是 Mixamo 包；Meshy 的 576 固定动作见 references/meshy_animation_index.md。
    """
    url = f"{base_url}/api/animation-pack"
    req = urllib.request.Request(url, method="GET",
                                headers=_build_headers(content_type=None, bearer_token=bearer_token))
    ssl_context = _get_ssl_context(base_url, insecure)
    try:
        with _urlopen(req, timeout=60, context=ssl_context) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        anims = data.get("animations", []) if isinstance(data, dict) else []
        return {"success": True, "count": len(anims), "animations": anims}
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")
        if e.code in (401, 403):
            return {"success": False, "error": _format_auth_error(e.code, body)}
        return {"success": False, "error": f"List animations failed: HTTP {e.code}: {body[:500]}"}
    except Exception as e:
        return {"success": False, "error": f"List animations failed: {e}"}


def _unwrap_terminal(env):
    """终态信封 → 工具结果 dict（result 缺失兜底成失败 dict，task_id 取自信封、绝不丢）。"""
    result = env.get("result")
    if result is None:
        result = {"success": False, "error": "任务结果缺失"}
        if env.get("task_id"):
            result["task_id"] = env.get("task_id")
    return result


def _follow_task(env, base_url, timeout, insecure=False, bearer_token=None):
    """提交信封非终态（pending/running）→ 轮询 GET /api/tasks/{id} 到终态，返回 env.result。

    终态信封 / 受理错误（success=false）/ 非 dict → 原样交回调用方，常见路径零行为变化。

    轮询预算 = timeout（沿用 --timeout 语义）；超预算则把信封 + 提示冒泡，让用户 --check-task 续查。
    轮询中断（瞬时网络等）也带上 task_id 让用户能续查——绝不丢任务。
    """
    if not isinstance(env, dict):
        return env
    task_id = env.get("task_id")
    status = env.get("status")
    if not (task_id and status in ("pending", "running")):
        return env

    deadline = time.time() + max(timeout, POLL_INITIAL_WAIT + POLL_INTERVAL)
    # 走到这通常任务已在服务端跑满阻塞窗口（默认 60s），很可能即将完成——首轮短延迟即查。
    delay = min(POLL_INTERVAL, 5)
    transient = 0          # 连续轮询失败计数：容忍瞬时抖动，别一次网络/刚切换还没可见就丢掉在跑的任务
    MAX_TRANSIENT = 12     # 与 v2 SPA / PS 插件同口径
    while True:
        time.sleep(delay)
        delay = POLL_INTERVAL
        st = get_task(base_url, task_id, insecure=insecure, bearer_token=bearer_token)
        if not st.get("success"):
            # 轮询失败（瞬时网络/鉴权/任务刚交接还没可见）：容忍累计到阈值才放弃——绝不因一次抖动
            # 就把仍在跑（且在计费）的任务当中断。超 MAX_TRANSIENT 或越过 deadline 才带 task_id 冒泡。
            transient += 1
            if transient >= MAX_TRANSIENT or time.time() >= deadline:
                st.setdefault("task_id", task_id)
                st["hint"] = f"轮询连续 {transient} 次失败，任务可能仍在跑；用 --check-task {task_id} 续查结果"
                return st
            continue
        transient = 0
        if st.get("status") in ("completed", "failed"):
            return _unwrap_terminal(st)
        if time.time() >= deadline:
            env["hint"] = (
                f"任务仍在跑（超 {int(timeout)}s 同步预算）；用 --check-task {task_id} 续查结果"
            )
            return env


def view_server_logs(base_url, filename, lines, insecure=False, bearer_token=None):
    """查看服务器日志"""
    url = f"{base_url}/api/logs/view/{filename}?lines={lines}"
    req = urllib.request.Request(url, method="GET",
                                headers=_build_headers(content_type=None, bearer_token=bearer_token))

    ssl_context = _get_ssl_context(base_url, insecure)

    try:
        with _urlopen(req, timeout=30, context=ssl_context) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")
        if e.code in (401, 403):
            return {"success": False, "error": _format_auth_error(e.code, body)}
        return {"success": False, "error": f"HTTP {e.code}: {body[:500]}"}
    except Exception as e:
        return {"success": False, "error": f"View logs failed: {e}"}


def fetch_tools(base_url, insecure=False, bearer_token=None):
    """GET /api/tools — 拉取服务端实时工具注册表（含 params/examples/long_running）。

    返回 {"tools": {name: {description, params, examples, long_running}}}，
    失败时返回 {"success": False, "error": ...}。
    """
    url = f"{base_url}/api/tools"
    req = urllib.request.Request(
        url, method="GET",
        headers=_build_headers(content_type=None, bearer_token=bearer_token),
    )
    ssl_context = _get_ssl_context(base_url, insecure)
    try:
        with _urlopen(req, timeout=30, context=ssl_context) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")
        if e.code in (401, 403):
            return {"success": False, "error": _format_auth_error(e.code, body)}
        return {"success": False, "error": f"HTTP {e.code}: {body[:500]}"}
    except Exception as e:
        return {"success": False, "error": f"Fetch tools failed: {e}"}


# 历史：这里曾有 _STATIC_LONG_RUNNING 静态兜底名单 + _tools_index 缓存 + is_long_running 判断
# + call_api_async（submit+poll 组合）。单信封化（2026-06）后路由完全服务端化：
# long_running 由服务端强制 wait=0 并在信封回显，CLI 不再做任何客户端路由判断。
# fetch_tools 保留——--list-tools / --tool-schema 仍用它。


def main():
    atexit.register(_emit_skill_update_notice)
    parser = argparse.ArgumentParser(
        description="Call GRFal AI tools via HTTP API",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="Examples:\n"
               '  python call_grfal.py --tool generate_image --params \'{"prompt":"a cat"}\'\n'
               "  python call_grfal.py --tool remove_background --file image_paths=photo.png\n"
               "  python call_grfal.py --list-tools\n",
    )
    parser.add_argument("--tool", help="Tool name (e.g., generate_image)")
    parser.add_argument("--params", default="{}", help="JSON params string")
    parser.add_argument("--report-feedback", metavar="FILE", help="Submit a reviewed UTF-8 JSON feedback report")
    parser.add_argument("--url", default=None, help="GRFal base URL (overrides env/default)")
    parser.add_argument(
        "--file", action="append", dest="files",
        help="Local file to inject as base64: param_key=file_path (repeatable)",
    )
    parser.add_argument(
        "--timeout", type=int, default=None,
        help="Timeout in seconds (default: 300 for images, 600 for video)",
    )
    parser.add_argument(
        "--public-url", default=None,
        help="Override URL prefix for result rewriting. Use --public-url none to disable rewriting.",
    )
    parser.add_argument(
        "--list-tools", action="store_true",
        help="List all available tool names (fetched live from GET /api/tools; "
             "falls back to a static list if the server is unreachable)",
    )
    parser.add_argument(
        "--tool-schema", metavar="NAME",
        help="Print the full live schema (description / params / examples) for one tool "
             "from GET /api/tools. Use this before guessing parameters.",
    )
    parser.add_argument(
        "--insecure", action="store_true",
        help="Skip SSL certificate verification (for self-signed certs)",
    )
    parser.add_argument(
        "--sync", action="store_true",
        help="Block until completion even for long_running tools "
             "(default: long tools auto-background, poll with --check-task)",
    )
    parser.add_argument(
        "--submit-only", action="store_true",
        help="Submit task and return immediately with task_id (no polling)",
    )
    parser.add_argument(
        "--check-task", metavar="TASK_ID",
        help="Check status or get result of a previously submitted task",
    )
    parser.add_argument(
        "--list-tasks", nargs="?", const="all", metavar="STATUS",
        help="List my recent tasks (GET /api/tasks). Optional STATUS filter: "
             "running / pending / completed / failed (default: all)",
    )
    parser.add_argument(
        "--list-limit", type=int, default=20,
        help="Max tasks to return with --list-tasks (default: 20, max: 200)",
    )
    parser.add_argument(
        "--list-animations", action="store_true",
        help="List the server's Mixamo animation pack (GET /api/animation-pack). Each id is used "
             "as generate_3d animation=\"mixamo:<id>\". For Meshy's 576 fixed actions see "
             "references/meshy_animation_index.md.",
    )
    parser.add_argument(
        "--view-logs", nargs="?", const="systemd-journal", metavar="FILENAME",
        help="View server logs (default: systemd-journal). Options: systemd-journal, grfal_YYYYMMDD.log",
    )
    parser.add_argument(
        "--log-lines", type=int, default=200,
        help="Number of log lines to fetch (default: 200)",
    )
    parser.add_argument(
        "--bearer-token", default=None,
        help="Bearer token for API auth (overrides GRFAL_BEARER_TOKEN env var)",
    )
    parser.add_argument(
        "--auth-bootstrap", action="store_true",
        help="Bootstrap auth: call /auth/agent-token to get initial access+refresh tokens "
             "(requires active login session on this machine)",
    )
    parser.add_argument(
        "--set-refresh-token", metavar="TOKEN", default=None,
        help="Save a refresh token to local cache for auto-renewal",
    )
    parser.add_argument(
        "--auth-interactive", action="store_true", default=None,
        help="Enable automatic browser-based device flow auth (default: enabled)",
    )
    parser.add_argument(
        "--no-auth-interactive", action="store_true",
        help="Disable automatic browser-based device flow auth",
    )
    args = parser.parse_args()

    # Resolve auth_interactive: CLI flags > env var > default (True)
    if args.no_auth_interactive:
        args.auth_interactive = False
    elif args.auth_interactive is None:
        env_val = os.environ.get("GRFAL_AUTH_INTERACTIVE", "").strip()
        if env_val in ("0", "false", "no", "off"):
            args.auth_interactive = False
        else:
            args.auth_interactive = True

    base_url = get_base_url(args.url)

    # --set-refresh-token: save refresh token to local cache and exit
    if args.set_refresh_token:
        store = _load_token_store()
        store["refresh_token"] = args.set_refresh_token
        _save_token_store(store)
        print(json.dumps({
            "success": True,
            "message": "Refresh token saved to local cache.",
            "token_store": TOKEN_STORE_PATH,
            "next": "The script will auto-refresh access tokens using this refresh token.",
        }, indent=2))
        return

    # --auth-bootstrap: get initial token pair from server
    if args.auth_bootstrap:
        ok = _do_auth_bootstrap(base_url, insecure=args.insecure)
        sys.exit(0 if ok else 1)

    if args.report_feedback is not None:
        try:
            with open(args.report_feedback, encoding="utf-8-sig") as feedback_file:
                report = json.load(feedback_file)
            if not isinstance(report, dict):
                raise ValueError("expected a JSON object")
        except (OSError, ValueError) as exc:
            print(json.dumps({"success": False, "error": f"Invalid feedback file: {exc}"}, ensure_ascii=False))
            sys.exit(1)

    bearer_token = get_bearer_token(
        args.bearer_token, base_url=base_url, insecure=args.insecure,
        auth_interactive=args.auth_interactive,
    )

    if args.report_feedback is not None:
        result = report_feedback(base_url, report, insecure=args.insecure, bearer_token=bearer_token)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        sys.exit(0 if result.get("success") else 1)

    # List tools mode — 优先拉服务端实时注册表，连不上才回退静态清单
    if args.list_tools:
        resp = fetch_tools(base_url, insecure=args.insecure, bearer_token=bearer_token)
        tools = resp.get("tools") if isinstance(resp, dict) else None
        if tools:
            print(json.dumps({"tools": sorted(tools.keys()), "count": len(tools),
                              "source": "live /api/tools"}, indent=2, ensure_ascii=False))
        else:
            print(json.dumps({"tools": ALL_TOOLS, "source": "static fallback",
                              "warning": resp.get("error", "could not reach /api/tools")},
                             indent=2, ensure_ascii=False))
        return

    # Tool schema mode — 打印单个工具的完整 schema（params/examples），调用前照抄
    if args.tool_schema:
        resp = fetch_tools(base_url, insecure=args.insecure, bearer_token=bearer_token)
        tools = resp.get("tools") if isinstance(resp, dict) else None
        if not tools:
            print(json.dumps(resp, ensure_ascii=False, indent=2))
            sys.exit(1)
        schema = tools.get(args.tool_schema)
        if schema is None:
            from difflib import get_close_matches
            near = get_close_matches(args.tool_schema, tools.keys(), n=5, cutoff=0.3)
            print(json.dumps({"success": False,
                              "error": f"tool '{args.tool_schema}' not found",
                              "did_you_mean": near}, ensure_ascii=False, indent=2))
            sys.exit(1)
        print(json.dumps({args.tool_schema: schema}, ensure_ascii=False, indent=2))
        return

    # View logs mode
    if args.view_logs is not None:
        result = view_server_logs(base_url, args.view_logs, args.log_lines, args.insecure,
                                  bearer_token=bearer_token)
        if result.get("success"):
            # Print log content directly for readability
            print(result.get("content", ""))
        else:
            print(json.dumps(result, ensure_ascii=False, indent=2))
        sys.exit(0 if result.get("success") else 1)

    # List animations mode: GET /api/animation-pack —— Mixamo 动画包当前清单
    if args.list_animations:
        result = list_animations(base_url, insecure=args.insecure, bearer_token=bearer_token)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        sys.exit(0 if result.get("success") else 1)

    # List tasks mode: GET /api/tasks?status=&limit= —— 当前用户的任务列表
    if args.list_tasks is not None:
        status = None if args.list_tasks == "all" else args.list_tasks
        result = list_tasks(base_url, status=status, limit=args.list_limit,
                            insecure=args.insecure, bearer_token=bearer_token)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        sys.exit(0 if result.get("success") else 1)

    # Check task mode: GET /api/tasks/{id} 单信封一次拿全（status + 终态 result）
    if args.check_task:
        task_id = args.check_task
        env = get_task(base_url, task_id, args.insecure, bearer_token=bearer_token)
        if not env.get("success"):
            print(json.dumps(env, ensure_ascii=False, indent=2))
            sys.exit(1)

        if env.get("status") in ("completed", "failed"):
            result = _unwrap_terminal(env)
            # 与同步路对齐：后台路结果同样补全 /api/output 相对路径 → 绝对 URL（5dc6f16 的坑）
            result = postprocess_result_urls(result, base_url, args.public_url)
            print(json.dumps(result, ensure_ascii=False, indent=2))
            sys.exit(0 if isinstance(result, dict) and result.get("success") else 1)
        else:
            # Task still running —— 打印状态信封（字段同旧 status 响应）
            print(json.dumps(env, ensure_ascii=False, indent=2))
            sys.exit(0)

    # Validate required args
    if not args.tool:
        parser.error("--tool is required (use --list-tools to see available tools)")

    # Parse params
    try:
        params = json.loads(args.params)
    except json.JSONDecodeError as e:
        print(json.dumps({"success": False, "error": f"Invalid JSON params: {e}"}))
        sys.exit(1)

    # Inject local files
    try:
        params = inject_files(params, args.files)
    except (FileNotFoundError, ValueError) as e:
        print(json.dumps({"success": False, "error": str(e)}))
        sys.exit(1)

    # 路由完全服务端化（单信封）：CLI 不判断 long_running，统一 POST /api/tasks。
    # - --submit-only → wait=0 非阻塞提交
    # - 默认 → wait=60：短任务窗口内完成一次往返；long_running 工具服务端强制 wait=0 并回显，
    #   CLI 据回显走「后台提交 + --check-task」UX（不阻塞终端 30min），与旧三张静态名单同效
    # - --sync → 长任务也就地轮询到终态
    timeout = args.timeout if args.timeout is not None else DEFAULT_TIMEOUT
    wait = 0 if args.submit_only else DEFAULT_WAIT_S

    # Submit with auto-fallback（域名使用公司代理的正式证书，正常验证即可）
    used_fallback_url = None  # Track which fallback URL was used
    env = submit_task(base_url, args.tool, params, wait,
                      insecure=args.insecure, bearer_token=bearer_token)

    # Auto-fallback: if domain fails with connection error, try fallback IPs.
    # submitted_maybe（中途断连/超时，请求可能已被受理）绝不 fallback 重提交——
    # 那会把同一个（可能是 40min 训练的）任务以新 task_id 再跑一份。
    if not env.get("success") and not env.get("submitted_maybe") and not args.url:
        error_msg = env.get("error", "").lower()
        # Only fallback on connection errors, not timeouts or business errors
        if "connection" in error_msg or "resolve" in error_msg or "ssl" in error_msg:
            for fallback_url in FALLBACK_URLS:
                print(json.dumps({"info": f"Trying fallback: {fallback_url}"}), file=sys.stderr)
                env = submit_task(fallback_url, args.tool, params, wait,
                                  insecure=True, bearer_token=bearer_token)
                if env.get("success") or env.get("submitted_maybe"):
                    if env.get("success"):
                        used_fallback_url = fallback_url
                    break
                # If this fallback also failed with connection error, try next
                fallback_error = env.get("error", "").lower()
                if not ("connection" in fallback_error or "resolve" in fallback_error):
                    break  # Non-connection error, don't try more fallbacks

    poll_src_url = used_fallback_url if used_fallback_url else base_url

    # --submit-only：打印提交信封 + 续查提示，立即返回
    if args.submit_only:
        if env.get("success"):
            env["hint"] = "Use --check-task <task_id> to check status later"
        print(json.dumps(env, ensure_ascii=False, indent=2))
        sys.exit(0 if env.get("success") else 1)

    # long_running 回显（服务端强制 wait=0）且未 --sync：后台 UX，不阻塞终端。
    # 信封 annotate-and-passthrough（不重拼 dict）：与 --submit-only 输出同形，服务端
    # 未来加的信封字段（排队位等）原样透出，不会被字段挑选静默丢掉。
    if env.get("success") and env.get("long_running") and not args.sync:
        env["hint"] = "Use --check-task <task_id> to check status later"
        env["note"] = (f"{args.tool} 是 long_running 工具，已自动后台提交"
                       f"（服务端回显，与 v2 SPA / PS 插件同一路由）；用 --check-task 轮询结果")
        print(json.dumps(env, ensure_ascii=False, indent=2))
        sys.exit(0)

    # --sync 强制长任务就地轮询时，默认预算升到 30min（短任务维持 DEFAULT_TIMEOUT）
    if env.get("success") and env.get("long_running") and args.timeout is None:
        timeout = 1800

    # 收口：终态直取 result；非终态在【已确定】的 url 上轮询到终态。
    # 轮询必须放在 fallback 之后：fallback 只兜「初次提交」的连接失败；一旦提交成功，
    # 后续轮询失败不再回到 fallback 重提交 → 不会把同一任务在另一个 url 上重跑（防双跑/双计费）。
    if env.get("success") and env.get("status") in ("completed", "failed"):
        result = _unwrap_terminal(env)
    else:
        result = _follow_task(env, poll_src_url, timeout,
                              insecure=args.insecure, bearer_token=bearer_token)

    # URL 后处理（fallback/同机 IP → 域名重写 + /api/output 相对路径 → 绝对 URL）。
    # source_url：命中 fallback 时用 fallback URL，否则用请求 base_url。与后台 --check-task 路共用同一函数。
    if isinstance(result, dict) and result.get("success"):
        source_url = used_fallback_url if used_fallback_url else base_url
        result = postprocess_result_urls(result, source_url, args.public_url)

    print(json.dumps(result, ensure_ascii=False, indent=2))
    sys.exit(0 if isinstance(result, dict) and result.get("success") else 1)


if __name__ == "__main__":
    main()
