"""使用 MediaCrawler MCP (port 18080) 获取小红书旅游内容并推送到飞书"""
import requests, json, sys, os, urllib.request
from datetime import datetime

sys.stdout.reconfigure(encoding='utf-8')
sys.stderr.reconfigure(encoding='utf-8')

MCP_URL = 'http://127.0.0.1:18080'
UPLOAD_DIR = r'C:\Users\linkang\.openclaw\workspace\uploads'
os.makedirs(UPLOAD_DIR, exist_ok=True)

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

def get_sse_session():
    """连接SSE获取session_id"""
    r = requests.get(f'{MCP_URL}/sse', stream=True, timeout=10)
    endpoint = None
    for line in r.iter_lines():
        line = line.decode()
        if line.startswith('data:'):
            data = line[5:].strip()
            if 'session_id' in data:
                try:
                    obj = json.loads(data)
                    endpoint = obj.get('endpoint', '')
                    if endpoint:
                        break
                except:
                    pass
    r.close()
    return endpoint

def call_mcp(endpoint, tool_name, arguments, timeout=120):
    """调用MCP工具"""
    resp = requests.post(f'{MCP_URL}{endpoint}', json={
        'jsonrpc': '2.0', 'id': 1, 'method': 'tools/call',
        'params': {'name': tool_name, 'arguments': arguments}
    }, timeout=timeout)
    result = resp.json()
    if 'result' in result:
        content = result['result'].get('content', [])
        if content:
            return json.loads(content[0]['text'])
    return {}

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
        print('未找到飞书 webhook', file=sys.stderr)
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

def send_feishu_image(image_path, text=None):
    """发送图片到飞书（通过上传图片再发消息）"""
    webhook = get_webhook()
    if not webhook:
        return False
    try:
        # 先上传图片
        with open(image_path, 'rb') as f:
            img_data = f.read()
        import base64
        img_base64 = base64.b64encode(img_data).decode()

        payload = {
            'msg_type': 'image',
            'content': {'image_base64': img_base64}
        }
        if text:
            payload['msg_type'] = 'post'
            payload['content'] = {
                'post': {
                    'zh_cn': {
                        'title': '小红书旅游热度',
                        'content': [[{'tag': 'text', 'text': text}]]
                    }
                }
            }

        data = json.dumps(payload).encode('utf-8')
        req = urllib.request.Request(webhook, data=data,
                                     headers={'Content-Type': 'application/json'})
        urllib.request.urlopen(req, timeout=15)
        return True
    except Exception as e:
        print(f'飞书图片推送失败: {e}', file=sys.stderr)
        return False

def main():
    print('=== 小红书旅游推送开始 ===')

    # 获取SSE session
    print('连接 MediaCrawler MCP...')
    endpoint = get_sse_session()
    if not endpoint:
        print('无法获取 session_id，退出', file=sys.stderr)
        sys.exit(1)
    print(f'Session endpoint: {endpoint}')

    # 搜索小红书旅游内容
    kws = ['旅游', '旅行', '出游', '攻略', '打卡']
    all_feeds = []

    for kw in kws:
        print(f'搜索关键词: {kw}')
        try:
            raw = call_mcp(endpoint, 'crawl_search', {
                'platform': 'xhs',
                'store_type': 'json',
                'keywords': kw
            }, timeout=120)
            print(f'  -> 原始返回: {str(raw)[:200]}')
            # 尝试从raw中提取feeds
            if isinstance(raw, dict):
                data = raw.get('data', raw)
                if isinstance(data, list):
                    all_feeds.extend(data)
        except Exception as e:
            print(f'  搜索 {kw} 出错: {e}', file=sys.stderr)

        if len(all_feeds) >= 20:
            break

    print(f'共获取 {len(all_feeds)} 条原始数据')

    # 解析并排序
    notes = []
    seen_ids = set()
    for item in all_feeds:
        if not isinstance(item, dict):
            continue
        # 尝试多种ID字段
        note_id = item.get('note_id', item.get('id', item.get('item_id', '')))
        if not note_id or note_id in seen_ids:
            continue
        seen_ids.add(note_id)

        title = item.get('title', item.get('display_title', item.get('desc', '')))
        liked = item.get('liked_count', item.get('like_count', item.get('liked', 0)))
        try:
            liked = int(liked) if liked else 0
        except:
            liked = 0

        # 封面图
        cover = item.get('cover', item.get('cover_url', item.get('image_list', [])))
        if isinstance(cover, list) and cover:
            cover = cover[0]
        if isinstance(cover, dict):
            cover = cover.get('url', cover.get('url_default', str(cover)))

        user = item.get('nickname', item.get('user_nickname', item.get('user', {}).get('nickname', '')))
        if isinstance(user, dict):
            user = user.get('nickname', '')

        if not title:
            continue

        notes.append({
            'id': note_id,
            'title': title,
            'cover_url': str(cover) if cover else '',
            'like': liked,
            'user': str(user),
        })

    notes.sort(key=lambda x: x['like'], reverse=True)
    top5 = notes[:5]
    print(f'Top5 内容: {[n["title"] for n in top5]}')

    today = datetime.now().strftime('%Y-%m-%d')

    for i, note in enumerate(top5, 1):
        title = note['title']
        like = note['like']
        user = note['user']
        cover_url = note['cover_url']
        note_id = note['id']

        # 下载封面
        img_path = os.path.join(UPLOAD_DIR, f'push_{i}.jpg')
        ok = download(cover_url, img_path)

        # 推送文字
        push_text = f'📊 小红书旅游热度 #{i}（{today}）\n\n✏️ {title}\n👤 @{user}\n❤️ {like} 赞\n🔗 https://www.xiaohongshu.com/explore/{note_id}'
        send_feishu_text(push_text)
        print(f'已推送 #{i}: {title}')

        # 推送图片
        if ok:
            send_feishu_image(img_path)
            print(f'  -> 图片已推送')
        else:
            print(f'  -> 图片下载失败，跳过')

    print('=== 小红书旅游推送完成 ===')

if __name__ == '__main__':
    main()
