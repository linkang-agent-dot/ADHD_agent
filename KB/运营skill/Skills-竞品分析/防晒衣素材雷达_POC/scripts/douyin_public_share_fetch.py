"""Fetch public Douyin share-page metadata without browser cookies.

Parsing route adapted from the Apache-2.0 project:
https://github.com/yzfly/douyin-mcp-server
"""

import argparse
import json
import re
import subprocess
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import requests


HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (iPhone; CPU iPhone OS 17_2 like Mac OS X) "
        "AppleWebKit/605.1.15 (KHTML, like Gecko) EdgiOS/121.0.2277.107 "
        "Version/17.0 Mobile/15E148 Safari/604.1"
    )
}

DOUYIN_WTF_API = "https://douyin.wtf/api/douyin/web/fetch_one_video"
BUGPK_API = "https://api.bugpk.com/api/douyin"
PUBLIC_STREAM_PROXY = "https://proxy.thiruhostinger.workers.dev/"


def extract_video_id(value: str) -> str:
    match = re.search(r"/video/(\d+)", value)
    if match:
        return match.group(1)
    if value.isdigit():
        return value
    raise ValueError("无法从输入中提取抖音 video ID")


def candidate_compact_key(url: str) -> tuple[int, int]:
    """Prefer compact streams but keep ByteVC2 behind standard codecs.

    Douyin's ``cs=5`` candidates can use the proprietary ``bvc2`` codec, which
    stock FFmpeg/OpenCV builds cannot decode. If a standard alternative exists,
    even at a higher bitrate, it must win before content analysis begins.
    """
    try:
        query = parse_qs(urlparse(url).query)
        values = query.get("br") or []
        bitrate = int(values[0]) if values else 10**9
        codec_stack = (query.get("cs") or [""])[0]
        return (1 if codec_stack == "5" else 0, bitrate)
    except (TypeError, ValueError):
        return (0, 10**9)


def fetch_info(video_id: str, timeout: int = 20) -> dict:
    share_url = f"https://www.iesdouyin.com/share/video/{video_id}"
    response = requests.get(share_url, headers=HEADERS, timeout=timeout)
    response.raise_for_status()
    match = re.search(r"window\._ROUTER_DATA\s*=\s*(.*?)</script>", response.text, re.DOTALL)
    if not match:
        raise RuntimeError("公开分享页未包含 _ROUTER_DATA")
    router_data = json.loads(match.group(1).strip())
    loader = router_data.get("loaderData", {})
    page = loader.get("video_(id)/page") or loader.get("note_(id)/page")
    if not page:
        raise RuntimeError("_ROUTER_DATA 中没有视频页面数据")
    item_list = page.get("videoInfoRes", {}).get("item_list") or []
    if not item_list:
        raise RuntimeError("公开视频信息 item_list 为空")
    item = item_list[0]
    video = item.get("video", {})
    candidates = video.get("play_addr", {}).get("url_list") or []
    if not candidates:
        raise RuntimeError("公开分享页未返回播放地址")
    urls = [url.replace("playwm", "play") for url in candidates]
    all_video_urls = []

    def collect_urls(value):
        if isinstance(value, dict):
            for nested in value.values():
                collect_urls(nested)
        elif isinstance(value, list):
            for nested in value:
                collect_urls(nested)
        elif isinstance(value, str) and value.startswith(("http://", "https://")):
            if value not in all_video_urls:
                all_video_urls.append(value)

    collect_urls(video)
    return {
        "video_id": video_id,
        "title": (item.get("desc") or "").strip(),
        "duration_ms": item.get("duration"),
        "share_url": share_url,
        "candidate_hosts": [urlparse(url).hostname for url in urls],
        "candidate_urls": urls,
        "all_video_hosts": sorted(
            {urlparse(url).hostname for url in all_video_urls if urlparse(url).hostname}
        ),
        "all_video_urls": all_video_urls,
    }


def fetch_public_api_info(video_id: str, timeout: int = 30) -> dict:
    """Fetch richer public metadata and CDN mirrors from the open-source demo API."""
    response = requests.get(
        DOUYIN_WTF_API,
        params={"aweme_id": video_id},
        headers=HEADERS,
        timeout=timeout,
    )
    response.raise_for_status()
    payload = response.json()
    item = payload.get("data", {}).get("aweme_detail") or {}
    if not item:
        raise RuntimeError("douyin.wtf 未返回 aweme_detail")
    video = item.get("video") or {}
    urls = []

    def append_urls(value):
        if isinstance(value, str):
            candidates = value.split() if " " in value else [value]
        elif isinstance(value, list):
            candidates = value
        else:
            candidates = []
        for candidate in candidates:
            if isinstance(candidate, str) and candidate.startswith(("http://", "https://")):
                if candidate not in urls:
                    urls.append(candidate)

    for key in ("play_addr_h264", "play_addr", "download_addr"):
        append_urls((video.get(key) or {}).get("url_list"))
    for entry in video.get("bit_rate") or []:
        append_urls((entry.get("play_addr") or {}).get("url_list"))
    if not urls:
        raise RuntimeError("douyin.wtf 未返回媒体候选")
    urls.sort(key=lambda url: ("zjcdn.com" not in urlparse(url).hostname, "douyin.com" in url))
    return {
        "video_id": video_id,
        "title": (item.get("desc") or "").strip(),
        "duration_ms": item.get("duration") or video.get("duration"),
        "share_url": f"https://www.douyin.com/video/{video_id}",
        "candidate_hosts": [urlparse(url).hostname for url in urls],
        "candidate_urls": urls,
        "provider": "douyin.wtf",
    }


def fetch_bugpk_info(video_id: str, timeout: int = 60) -> dict:
    """Fetch current public metadata and media ladders from BugPk's public parser."""
    page_url = f"https://www.douyin.com/video/{video_id}"
    response = requests.get(
        BUGPK_API,
        params={"url": page_url},
        headers=HEADERS,
        timeout=timeout,
    )
    response.raise_for_status()
    payload = response.json()
    item = payload.get("data") or {}
    if payload.get("code") != 200 or item.get("type") != "video":
        raise RuntimeError(f"BugPk 未返回视频：{payload.get('msg') or 'unknown error'}")
    urls = []
    if item.get("url"):
        urls.append(item["url"])
    for entry in item.get("video_backup") or []:
        url = entry.get("url")
        if url and url not in urls:
            urls.append(url)
    if not urls:
        raise RuntimeError("BugPk 未返回媒体候选")
    return {
        "video_id": video_id,
        "title": (item.get("title") or item.get("desc") or "").strip(),
        "duration_ms": item.get("duration") or (item.get("extra") or {}).get("duration_ms"),
        "share_url": page_url,
        "author": item.get("author") or {},
        "statistics": (item.get("extra") or {}).get("statistics") or {},
        "cover": item.get("cover"),
        "candidate_hosts": [urlparse(url).hostname for url in urls],
        "candidate_urls": urls,
        "provider": "bugpk",
    }


def download_video(info: dict, output: Path, timeout: int = 180) -> dict:
    """Download the first working public playback candidate."""
    errors = []
    for candidate in info["candidate_urls"]:
        try:
            with requests.get(
                candidate,
                headers={**HEADERS, "Referer": info["share_url"]},
                timeout=timeout,
                stream=True,
                allow_redirects=True,
            ) as response:
                response.raise_for_status()
                content_type = response.headers.get("content-type", "")
                if "video" not in content_type and "octet-stream" not in content_type:
                    raise RuntimeError(f"unexpected content-type: {content_type}")
                output.parent.mkdir(parents=True, exist_ok=True)
                with output.open("wb") as handle:
                    for chunk in response.iter_content(chunk_size=1024 * 1024):
                        if chunk:
                            handle.write(chunk)
                if output.stat().st_size < 1024:
                    raise RuntimeError("downloaded file is too small")
                return {
                    "download_path": str(output),
                    "download_bytes": output.stat().st_size,
                    "resolved_url": response.url,
                    "content_type": content_type,
                }
        except Exception as exc:  # Try the next public candidate.
            errors.append(f"{candidate}: {exc}")
            if output.exists():
                output.unlink()
    raise RuntimeError("所有公开播放候选均下载失败：" + " | ".join(errors))


def download_video_via_public_proxy(info: dict, output: Path, timeout: int = 300) -> dict:
    """Proxy only the public media URL when local networks reset Douyin CDN traffic.

    curl is deliberate here: on this Windows host, requests intermittently
    raises SSL EOF against the stream proxy while curl completes the same file.
    """
    errors = []
    for candidate in info["candidate_urls"]:
        try:
            proxy_url = requests.Request(
                "GET", PUBLIC_STREAM_PROXY, params={"url": candidate}
            ).prepare().url
            output.parent.mkdir(parents=True, exist_ok=True)
            result = subprocess.run(
                [
                    "curl.exe",
                    "-4",
                    "--http1.1",
                    "-L",
                    "--retry",
                    "3",
                    "--retry-all-errors",
                    "--connect-timeout",
                    "20",
                    "--max-time",
                    str(timeout),
                    "-A",
                    HEADERS["User-Agent"],
                    "-o",
                    str(output),
                    proxy_url,
                ],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                check=False,
            )
            if result.returncode != 0:
                raise RuntimeError(result.stderr.strip() or f"curl exit {result.returncode}")
            if output.stat().st_size < 1024 * 1024:
                raise RuntimeError(f"proxied file is too small ({output.stat().st_size} bytes)")
            return {
                "download_path": str(output),
                "download_bytes": output.stat().st_size,
                "resolved_url": proxy_url,
                "content_type": "video/mp4",
                "download_route": "public_stream_proxy_curl",
            }
        except Exception as exc:
            errors.append(f"{candidate}: {exc}")
    raise RuntimeError("所有公共流代理候选均下载失败：" + " | ".join(errors))


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("value", help="抖音详情 URL 或 video ID")
    parser.add_argument("--output", type=Path, help="可选 JSON 输出路径")
    parser.add_argument("--download", type=Path, help="可选视频输出路径")
    parser.add_argument(
        "--provider",
        choices=("share", "douyin-wtf", "bugpk", "auto"),
        default="auto",
        help="元数据来源；auto 在需要下载时优先使用公开 API 镜像",
    )
    parser.add_argument(
        "--download-route",
        choices=("auto", "direct", "proxy"),
        default="auto",
        help="媒体下载路由；bugpk + auto 会直接走公共流代理",
    )
    parser.add_argument(
        "--prefer-compact",
        action="store_true",
        help="优先下载低码率公开候选；用于批量内容分析，减少超大文件和超时",
    )
    args = parser.parse_args()
    video_id = extract_video_id(args.value)
    if args.provider == "share" or (args.provider == "auto" and not args.download):
        info = fetch_info(video_id)
    elif args.provider == "bugpk":
        info = fetch_bugpk_info(video_id)
    else:
        try:
            info = fetch_public_api_info(video_id)
        except Exception:
            if args.provider == "douyin-wtf":
                raise
            info = fetch_bugpk_info(video_id)
    if args.prefer_compact:
        info["candidate_urls"] = sorted(
            info["candidate_urls"], key=candidate_compact_key
        )
        info["candidate_hosts"] = [
            urlparse(url).hostname for url in info["candidate_urls"]
        ]
    if args.download:
        if args.download_route == "proxy" or (
            args.download_route == "auto" and info.get("provider") == "bugpk"
        ):
            info.update(download_video_via_public_proxy(info, args.download))
        elif args.download_route == "direct":
            info.update(download_video(info, args.download))
        else:
            try:
                info.update(download_video(info, args.download))
            except Exception:
                info.update(download_video_via_public_proxy(info, args.download))
    text = json.dumps(info, ensure_ascii=False, indent=2)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(text + "\n", encoding="utf-8")
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
