import requests, json, sys, os, threading, queue, time
from datetime import datetime

sys.stdout.reconfigure(encoding='utf-8')
sys.stderr.reconfigure(encoding='utf-8')

MCP_BASE = 'http://127.0.0.1:18080'
UPLOAD_DIR = r'C:\ADHD_agent\openclaw\workspace\uploads'
os.makedirs(UPLOAD_DIR, exist_ok=True)

WEBHOOK_FILE = r'C:\Users\linkang\.openclaw\workspace\MCP_CONFIG.md'
_webhook = None

def get_webhook():
    global _webhook
    if _webhook:
        return _webhook
    try:
        import re
        content = open(WEBHOOK_FILE, 'r', encoding='utf-8').read()
        m = re.search(r'https://open[^\s"]+feishu[^\s"]+', content)
        if m:
            _webhook = m.group()
    except Exception as e:
        print(f'读取 webhook 失败: {e}', file=sys.stderr)
    return _webhook


class MCPClient:
    """保持 SSE 长连接，后台线程读取 server->client 消息。"""
    def __init__(self):
        self.session = requests.Session()
        self.q = queue.Queue()
        self.endpoint = None
        self.ready = threading.Event()
        self._thread = None

    def connect(self):
        r = self.session.get(f'{MCP_BASE}/sse', stream=True, timeout=None,
                             headers={'Accept': 'text/event-stream'})
        self._thread = threading.Thread(target=self._reader, args=(r,), daemon=True)
        self._thread.start()
        if not self.ready.wait(20):
            raise Exception('SSE 连接超时')
        return self

    def _reader(self, resp):
        try:
            for raw in resp.iter_lines():
                if not raw:
                    continue
                line = raw.decode('utf-8', 'ignore')
                if line.startswith('data:'):
                    data = line[5:].strip()
                    if '/messages/' in data:
                        self.endpoint = data
                        self.ready.set()
                    else:
                        try:
                            self.q.put_nowait(json.loads(data))
                        except Exception:
                            pass
        except Exception as e:
            print(f'SSE reader 结束: {e}', file=sys.stderr)

    def call(self, tool, args, timeout=180):
        req_id = int(time.time() * 1000) % 100000
        payload = {'jsonrpc': '2.0', 'id': req_id, 'method': 'tools/call',
                   'params': {'name': tool, 'arguments': args}}
        resp = self.session.post(f'{MCP_BASE}{self.endpoint}', json=payload, timeout=60)
        resp.raise_for_status()
        deadline = time.time() + timeout
        while time.time() < deadline:
            try:
                msg = self.q.get(timeout=deadline - time.time())
            except queue.Empty:
                break
            if msg.get('id') == req_id:
                if 'error' in msg:
                    raise Exception(str(msg['error']))
                result = msg.get('result', {})
                content = result.get('content', [])
                if content and 'text' in content[0]:
                    return json.loads(content[0]['text'])
                return result
        raise Exception(f'等待工具返回超时 ({tool})')


def parse_items(raw):
    """兼容多种返回结构。"""
    items = []
    if isinstance(raw, list):
        items = raw
    elif isinstance(raw, dict):
        for k in ('items', 'data', 'notes', 'list', 'results'):
            if isinstance(raw.get(k), list):
                items = raw[k]
                break
        else:
            # 单条 dict
            if raw.get('title') or raw.get('note_id') or raw.get('id'):
                items = [raw]
    out = []
    for it in items:
        if isinstance(it, str):
            try:
                it = json.loads(it)
            except Exception:
                continue
        if isinstance(it, dict):
            out.append(it)
    return out


def extract_cover(item):
    for k in ('cover_url', 'cover', 'cover_url_list', 'image_list', 'images'):
        v = item.get(k)
        if isinstance(v, str) and v.startswith('http'):
            return v
        if isinstance(v, dict):
            for kk in ('url', 'url_default', 'url_pre'):
                if isinstance(v.get(kk), str) and v[kk].startswith('http'):
                    return v[kk]
        if isinstance(v, list) and v:
            first = v[0]
            if isinstance(first, str) and first.startswith('http'):
                return first
            if isinstance(first, dict):
                for kk in ('url', 'url_default', 'url_pre'):
                    if isinstance(first.get(kk), str) and first[kk].startswith('http'):
                        return first[kk]
    return ''


def get_travel_feeds(client):
    kws = ['旅游', '旅行', '出游', '攻略', '打卡']
    results, seen = [], set()
    for kw in kws:
        try:
            raw = client.call('crawl_search', {'platform': 'xhs', 'store_type': 'json',
                                              'keywords': kw})
        except Exception as e:
            print(f'搜索 {kw} 出错: {e}', file=sys.stderr)
            continue
        items = parse_items(raw)
        print(f'关键词 {kw}: {len(items)} 条', file=sys.stderr)
        for item in items:
            nid = str(item.get('id') or item.get('note_id') or item.get('noteId') or '')
            if not nid or nid in seen:
                continue
            seen.add(nid)
            title = item.get('title') or item.get('display_title') or ''
            title = str(title).strip()
            if not title:
                continue
            liked = item.get('liked_count', item.get('likedCount', 0))
            try:
                liked = int(str(liked).replace(',', ''))
            except Exception:
                liked = 0
            user = item.get('nickname') or ''
            if not user:
                u = item.get('user')
                if isinstance(u, dict):
                    user = u.get('nickname') or u.get('nick_name') or ''
            results.append({'id': nid, 'title': title,
                            'cover_url': extract_cover(item), 'like': liked,
                            'user': user or '小红书用户'})
        if len(results) >= 20:
            break
    results.sort(key=lambda x: x['like'], reverse=True)
    return results[:5]


def download(url, path):
    if not url:
        return False
    try:
        r = requests.get(url, timeout=20, headers={'User-Agent': 'Mozilla/5.0'})
        if r.status_code == 200 and r.content:
            with open(path, 'wb') as f:
                f.write(r.content)
            return True
    except Exception as e:
        print(f'下载失败 {url[:60]}: {e}', file=sys.stderr)
    return False


def send_feishu(text, img_path=None):
    webhook = get_webhook()
    if not webhook:
        print('未找到飞书 webhook', file=sys.stderr)
        return False
    try:
        if img_path and os.path.exists(img_path):
            import base64, uuid
            with open(img_path, 'rb') as f:
                b64 = base64.b64encode(f.read()).decode()
            payload = {'msg_type': 'image', 'content': {'image': b64}}
        else:
            payload = {'msg_type': 'text', 'content': {'text': text}}
        req = urllib.request.Request(webhook, data=json.dumps(payload).encode('utf-8'),
                                     headers={'Content-Type': 'application/json'})
        urllib.request.urlopen(req, timeout=15)
        return True
    except Exception as e:
        print(f'飞书推送失败: {e}', file=sys.stderr)
        return False


def main():
    print('=== 小红书旅游推送 v4 ===', file=sys.stderr)
    client = MCPClient().connect()
    print(f'SSE endpoint: {client.endpoint}', file=sys.stderr)

    feeds = get_travel_feeds(client)
    print(f'获取到 {len(feeds)} 条内容', file=sys.stderr)

    today = datetime.now().strftime('%Y-%m-%d')
    header = f'📊 小红书旅游热度Top5（{today}）'

    for i, f in enumerate(feeds, 1):
        img_path = os.path.join(UPLOAD_DIR, f'push_{i}.jpg')
        if f['cover_url']:
            ok = download(f['cover_url'], img_path)
            print(f'  {i}. 封面{"已下载" if ok else "下载失败"}: {img_path}', file=sys.stderr)
        else:
            print(f'  {i}. 无封面图', file=sys.stderr)

    text_msg = header + '\n\n' + '\n'.join(
        f'{i}. {f["title"]}\n   👍 {f["like"]} | @{f["user"]}' for i, f in enumerate(feeds, 1)
    ) + '\n\n---每日11:30自动推送'
    print(text_msg)

    # 推送：先一条总览文本，再每条笔记一张封面图
    if feeds:
        send_feishu(text_msg)
        for i, f in enumerate(feeds, 1):
            img_path = os.path.join(UPLOAD_DIR, f'push_{i}.jpg')
            send_feishu(f'{i}. {f["title"]}\n👍 {f["like"]} | @{f["user"]}', img_path)
            time.sleep(0.4)

    with open(os.path.join(UPLOAD_DIR, 'push_data.json'), 'w', encoding='utf-8') as fp:
        json.dump({'feeds': feeds, 'body': text_msg}, fp, ensure_ascii=False, indent=2)
    print('=== 完成 ===', file=sys.stderr)


if __name__ == '__main__':
    main()
