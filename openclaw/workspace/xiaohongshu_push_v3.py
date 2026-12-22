import requests, json, sys, os, urllib.request
from datetime import datetime

sys.stdout.reconfigure(encoding='utf-8')
sys.stderr.reconfigure(encoding='utf-8')

MCP_BASE = 'http://localhost:18080'
UPLOAD_DIR = r'C:\Users\linkang\.openclaw\workspace\uploads'
os.makedirs(UPLOAD_DIR, exist_ok=True)

# 飞书 webhook（从 workspace 读取）
WEBHOOK_FILE = r'C:\Users\linkang\.openclaw\workspace\MCP_CONFIG.md'
FEISHU_WEBHOOK = None

def get_webhook():
    global FEISHU_WEBHOOK
    if FEISHU_WEBHOOK:
        return FEISHU_WEBHOOK
    try:
        import re
        content = open(WEBHOOK_FILE, 'r', encoding='utf-8').read()
        m = re.search(r'https://open[^\s"]+feishu[^\s"]+', content)
        if m:
            FEISHU_WEBHOOK = m.group()
    except:
        pass
    return FEISHU_WEBHOOK

def init_mcp():
    """连接 MediaCrawler MCP SSE，获取 session_id"""
    s = requests.Session()
    r = s.get(f'{MCP_BASE}/sse', stream=True, timeout=10)
    endpoint = None
    for line in r.iter_lines():
        line = line.decode()
        if line.startswith('data:'):
            endpoint = line[5:].strip()
            break
    r.close()
    if not endpoint:
        raise Exception('无法获取 MCP session_id')
    # 去掉前缀 /messages/?
    session_id = endpoint.split('session_id=')[1]
    return s, session_id

def call_mcp(s, session_id, tool_name, arguments, timeout=120):
    """调用 MCP 工具"""
    endpoint = f'{MCP_BASE}/messages/?session_id={session_id}'
    resp = s.post(endpoint, json={
        'jsonrpc': '2.0', 'id': 99, 'method': 'tools/call',
        'params': {'name': tool_name, 'arguments': arguments}
    }, timeout=timeout)
    return json.loads(resp.json()['result']['content'][0]['text'])

def get_travel_feeds(s, session_id):
    kws = ['旅游', '旅行', '出游', '攻略', '打卡']
    results = []
    seen_ids = set()

    for kw in kws:
        try:
            raw = call_mcp(s, session_id, 'crawl_search', {
                'platform': 'xhs',
                'store_type': 'json',
                'keywords': kw
            }, timeout=120)
            # MediaCrawler 返回结构: {items: [...]}
            items = raw.get('items', []) if isinstance(raw, dict) else []
        except Exception as e:
            print(f'搜索 {kw} 出错: {e}', file=sys.stderr)
            continue

        for item in items:
            if isinstance(item, dict):
                note_id = item.get('id', '') or item.get('note_id', '')
                if not note_id or note_id in seen_ids:
                    continue
                seen_ids.add(note_id)

                title = item.get('title', '') or item.get('display_title', '')
                liked = item.get('liked_count', item.get('likedCount', 0))
                try:
                    liked = int(liked)
                except:
                    liked = 0
                user = item.get('nickname', item.get('user', {}).get('nickname', ''))
                cover_url = (item.get('cover_url', '') or item.get('cover', {})
                             or item.get('image_list', [{}])[0].get('url', '') if item.get('image_list') else '')

                if not title:
                    continue

                results.append({
                    'id': note_id,
                    'title': title,
                    'cover_url': cover_url,
                    'like': liked,
                    'user': user,
                })

        if len(results) >= 15:
            break

    results.sort(key=lambda x: x['like'], reverse=True)
    return results[:5]

def download(url, path):
    if not url:
        return False
    try:
        r = requests.get(url, timeout=15)
        if r.status_code == 200:
            with open(path, 'wb') as f:
                f.write(r.content)
            return True
    except:
        pass
    return False

def send_feishu_text(text):
    webhook = get_webhook()
    if not webhook:
        print('未找到飞书 webhook，无法推送', file=sys.stderr)
        return False
    try:
        payload = json.dumps({'msg_type': 'text', 'content': {'text': text}}).encode('utf-8')
        req = urllib.request.Request(webhook, data=payload,
                                     headers={'Content-Type': 'application/json'})
        urllib.request.urlopen(req, timeout=10)
        return True
    except Exception as e:
        print(f'飞书推送失败: {e}', file=sys.stderr)
        return False

def main():
    print('=== 小红书旅游推送开始 ===')
    s, session_id = init_mcp()
    print(f'MCP session: {session_id[:16]}...')

    feeds = get_travel_feeds(s, session_id)
    print(f'获取到 {len(feeds)} 条内容')

    today = datetime.now().strftime('%Y-%m-%d')
    lines = [f'📊 小红书旅游热度Top5（{today}）', '']

    push_texts = []
    for i, f in enumerate(feeds, 1):
        title = f['title']
        like = f['like']
        user = f['user']
        cover_url = f['cover_url']

        line = f'{i}. {title}\n   👍 {like} | @{user}'
        lines.append(line)
        push_texts.append(f'📌 {title}\n👍 {like} | @{user}')

        if cover_url:
            img_path = os.path.join(UPLOAD_DIR, f'push_{i}.jpg')
            if download(cover_url, img_path):
                print(f'  封面已下载: {img_path}', file=sys.stderr)

    lines.append('')
    lines.append('---每日11:30自动推送')
    body = '\n'.join(lines)
    print(body)

    # 发飞书（文字 + 图片）
    if push_texts:
        header = f'📊 小红书旅游热度Top5（{today}）\n'
        for i, t in enumerate(push_texts, 1):
            img_path = os.path.join(UPLOAD_DIR, f'push_{i}.jpg')
            send_feishu_text(header + t)

    # 保存
    with open(os.path.join(UPLOAD_DIR, 'push_data.json'), 'w', encoding='utf-8') as fp:
        json.dump({'feeds': feeds, 'body': body}, fp, ensure_ascii=False, indent=2)

    print('=== 完成 ===', file=sys.stderr)

if __name__ == '__main__':
    main()
