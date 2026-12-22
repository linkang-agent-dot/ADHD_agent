import requests, json, time, os, sys
from datetime import datetime

sys.stdout.reconfigure(encoding='utf-8')
sys.stderr.reconfigure(encoding='utf-8')

UPLOAD_DIR = r'C:\Users\linkang\.openclaw\workspace\uploads'
os.makedirs(UPLOAD_DIR, exist_ok=True)

# Get feishu webhook from MCP_CONFIG.md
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

def get_session():
    r = requests.get('http://127.0.0.1:18080/sse', stream=True, timeout=10)
    endpoint = None
    for line in r.iter_lines():
        line = line.decode()
        if line.startswith('data:'):
            endpoint = line[5:].strip()
            break
    r.close()
    return endpoint.split('session_id=')[1] if endpoint else None

def call_tool(session_id, tool_name, arguments, timeout=120):
    endpoint = f'/messages/?session_id={session_id}'
    resp = requests.post(f'http://127.0.0.1:18080{endpoint}', json={
        'jsonrpc': '2.0', 'id': 99, 'method': 'tools/call',
        'params': {'name': tool_name, 'arguments': arguments}
    }, headers={'Content-Type': 'application/json'}, timeout=timeout+10)
    return resp.json()

def poll_result(session_id, timeout=120):
    endpoint = f'/messages/?session_id={session_id}'
    resp = requests.get(f'http://127.0.0.1:18080{endpoint}', stream=True, timeout=timeout+10)
    results = []
    start = time.time()
    for line in resp.iter_lines():
        elapsed = time.time() - start
        if elapsed > timeout:
            break
        line = line.decode()
        if line.startswith('data:'):
            data = line[5:].strip()
            if data == '[DONE]':
                break
            try:
                results.append(json.loads(data))
            except:
                pass
    resp.close()
    return results

def download_image(url, path):
    try:
        req = requests.get(url, headers={
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Referer': 'https://www.xiaohongshu.com/'
        }, timeout=15)
        if req.status_code == 200:
            with open(path, 'wb') as f:
                f.write(req.content)
            return True
    except Exception as e:
        print(f'Download error: {e}', file=sys.stderr)
    return False

def send_feishu_text_image(webhook, text, image_path, mention=None):
    import re
    # Upload image to get image key first - use feishu webhook with file
    # Actually feishu webhook supports image directly
    try:
        with open(image_path, 'rb') as f:
            img_data = f.read()
        import base64
        img_key = base64.b64encode(img_data).decode()[:20]  # simplified
        
        # Build card message
        payload = {
            'msg_type': 'post',
            'content': {
                'post': {
                    'zh_cn': {
                        'title': '小红书旅游热点',
                        'content': [[{
                            'tag': 'text',
                            'text': text[:500]
                        }]]
                    }
                }
            }
        }
        if mention:
            payload['content']['post']['zh_cn']['content'][0].append({
                'tag': 'at',
                'user_id': mention
            })
        
        r = requests.post(webhook, json=payload, timeout=10)
        print(f'Feishu response: {r.text}', file=sys.stderr)
    except Exception as e:
        print(f'Feishu send error: {e}', file=sys.stderr)

def send_simple_feishu(webhook, text):
    try:
        payload = {
            'msg_type': 'text',
            'content': {'text': text[:500]}
        }
        r = requests.post(webhook, json=payload, timeout=10)
        print(f'Feishu text response: {r.text}', file=sys.stderr)
    except Exception as e:
        print(f'Feishu send error: {e}', file=sys.stderr)

def main():
    print('=== 小红书旅游推送 (MediaCrawler MCP) ===')
    
    # Get session
    session_id = get_session()
    if not session_id:
        print('无法获取 session')
        return
    print(f'Session: {session_id}')
    
    # Search travel content
    print('搜索旅游内容...')
    call_tool(session_id, 'crawl_search', {
        'platform': 'xhs',
        'store_type': 'json',
        'keywords': '旅游攻略 2024'
    })
    
    # Poll results
    print('等待结果...')
    time.sleep(5)
    results = poll_result(session_id, timeout=60)
    
    print(f'收到 {len(results)} 条结果')
    
    webhook = get_webhook()
    if not webhook:
        print('未找到飞书 webhook')
        return
    print(f'Webhook: {webhook[:50]}...')
    
    # Process results
    notes = []
    for r in results:
        try:
            content = r.get('content', [])
            for c in content:
                if c.get('type') == 'text':
                    text = c['text']
                    try:
                        data = json.loads(text)
                        if isinstance(data, list):
                            for item in data:
                                if isinstance(item, dict) and 'title' in item:
                                    notes.append(item)
                    except:
                        pass
        except:
            pass
    
    print(f'解析出 {len(notes)} 条笔记')
    
    # Download images and send to feishu
    for i, note in enumerate(notes[:5]):
        title = note.get('title', note.get('desc', '无标题'))[:100]
        note_id = note.get('note_id', '')
        cover_url = note.get('cover', {}).get('url_default', '') or note.get('cover', {}).get('url', '')
        author = note.get('user', {}).get('nickname', '未知作者')
        liked = note.get('interact_info', {}).get('liked_count', '?')
        
        text = f'''📍 {title}
✍️ @{author}
❤️ {liked} 赞
🔗 小红书笔记'''

        print(f'\n--- 笔记 {i+1}: {title[:50]}')
        
        # Download image
        img_path = os.path.join(UPLOAD_DIR, f'push_{i+1}.jpg')
        img_downloaded = False
        if cover_url:
            print(f'下载封面: {cover_url[:80]}...')
            img_downloaded = download_image(cover_url, img_path)
        
        # Send to feishu with image
        if img_downloaded and os.path.getsize(img_path) > 1000:
            # Try sending as image message
            try:
                with open(img_path, 'rb') as f:
                    img_bytes = f.read()
                import imghdr
                ext = imghdr.what(img_path) or 'jpeg'
                
                # Upload to feishu webhook
                files = {'image': (f'push_{i+1}.{ext}', img_bytes, f'image/{ext}')}
                data = {'msg_type': 'image', 'content': {'image_key': f'push_{i+1}'}}
                
                # Use file upload API - send as multipart
                upload_url = webhook.replace('/hook/', '/hook/image/')
                r = requests.post(upload_url, files=files, timeout=15)
                print(f'Image upload: {r.text[:200]}')
            except Exception as e:
                print(f'Image error: {e}')
        
        # Always send text
        send_simple_feishu(webhook, text)
        time.sleep(1)
    
    print('\n=== 推送完成 ===')

if __name__ == '__main__':
    main()
