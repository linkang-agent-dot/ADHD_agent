"""用 MediaCrawler MCP (port 18080) 获取小红书旅游内容"""
import requests, json, sys, os, threading

sys.stdout.reconfigure(encoding='utf-8')
sys.stderr.reconfigure(encoding='utf-8')

UPLOAD_DIR = r'C:\ADHD_agent\openclaw\workspace\uploads'
os.makedirs(UPLOAD_DIR, exist_ok=True)

def get_sse_session():
    """在后台线程获取 SSE session"""
    r = requests.get('http://127.0.0.1:18080/sse', stream=True, timeout=15)
    endpoint = None
    for line in r.iter_lines():
        line = line.decode()
        if line.startswith('data:'):
            data = line[5:].strip()
            if not data or data == '':
                continue
            try:
                obj = json.loads(data)
                ep = obj.get('endpoint', '')
                if ep:
                    endpoint = ep
                    break
            except:
                pass
    r.close()
    return endpoint

print("=== 获取 SSE Session ===")
endpoint = get_sse_session()
if not endpoint:
    print("无法获取 session endpoint，尝试备用方式...")
    # 尝试不带 stream 快速检查
    try:
        r = requests.get('http://127.0.0.1:18080/sse', timeout=5)
        print(f"状态码: {r.status_code}, 内容: {r.text[:200]}")
    except Exception as e:
        print(f"备用检查失败: {e}")
    sys.exit(1)

print(f"Session endpoint: {endpoint}")
base_url = f'http://127.0.0.1:18080{endpoint}'

# 搜索小红书旅游内容
print("\n=== 搜索小红书旅游内容 ===")
try:
    resp = requests.post(base_url, json={
        'jsonrpc': '2.0', 'id': 1, 'method': 'tools/call',
        'params': {'name': 'crawl_search', 'arguments': {
            'platform': 'xhs',
            'store_type': 'json',
            'keywords': '旅游攻略'
        }}
    }, timeout=120)
    print(f"响应状态: {resp.status_code}")
    print(f"响应内容: {resp.text[:1000]}")
    
    if resp.status_code == 200:
        data = json.loads(resp.text)
        result = data.get('result', {})
        content = result.get('content', [])
        if content:
            text = json.loads(content[0].get('text', '{}'))
            print(f"解析结果: {json.dumps(text, ensure_ascii=False)[:500]}")
except Exception as e:
    print(f"搜索失败: {e}")
    import traceback; traceback.print_exc()
    sys.exit(1)
