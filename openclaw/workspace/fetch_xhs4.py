#!/usr/bin/env python
"""Fetch XHS travel content via MediaCrawler MCP - disk result approach."""
import requests, json, sys, os, time

sys.stdout.reconfigure(encoding='utf-8')
sys.stderr.reconfigure(encoding='utf-8')

MCP_BASE = 'http://localhost:18080'
UPLOAD_DIR = r'C:\ADHD_agent\openclaw\workspace\uploads'
os.makedirs(UPLOAD_DIR, exist_ok=True)

DATA_DIR = r'C:\ADHD_agent\media-crawler-mcp\data'

def get_sse_endpoint():
    r = requests.get(f'{MCP_BASE}/sse', stream=True, timeout=10)
    endpoint = None
    for line in r.iter_lines():
        line = line.decode()
        if line.startswith('data:'):
            endpoint = line[5:].strip()
            break
    r.close()
    if not endpoint:
        raise Exception('无法获取 MCP session_id')
    return endpoint

def submit_tool_call(endpoint, tool_name, arguments):
    url = f'{MCP_BASE}{endpoint}'
    payload = {
        'jsonrpc': '2.0', 'id': 1, 'method': 'tools/call',
        'params': {'name': tool_name, 'arguments': arguments}
    }
    resp = requests.post(url, json=payload, timeout=30)
    return resp.text.strip()

def get_latest_json_files():
    """Find the latest XHS json file in data directory."""
    xhs_dir = os.path.join(DATA_DIR, 'xhs')
    if not os.path.exists(xhs_dir):
        return None
    
    json_files = []
    for root, dirs, files in os.walk(xhs_dir):
        for f in files:
            if f.endswith('.json'):
                full = os.path.join(root, f)
                json_files.append((os.path.getmtime(full), full))
    
    if not json_files:
        return None
    json_files.sort(key=lambda x: x[1], reverse=True)
    return json_files[0][1]

def read_xhs_json(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        data = json.load(f)
    if isinstance(data, list):
        return data
    return [data]

def main():
    print('=== 小红书旅游推送开始 ===')
    
    # Remember existing json files before crawling
    before = set()
    xhs_dir = os.path.join(DATA_DIR, 'xhs')
    if os.path.exists(xhs_dir):
        for root, dirs, files in os.walk(xhs_dir):
            for f in files:
                if f.endswith('.json'):
                    before.add(f)
    
    kws = ['旅游', '旅行', '出游', '攻略', '打卡']
    all_items = []
    seen_ids = set()

    for kw in kws:
        try:
            endpoint = get_sse_endpoint()
            print(f'搜索「{kw}」...', file=sys.stderr)
            
            result = submit_tool_call(endpoint, 'crawl_search', {
                'platform': 'xhs', 'store_type': 'json', 'keywords': kw
            })
            print(f'  → {result}', file=sys.stderr)
            
            # Wait for crawl to finish and save to disk
            time.sleep(8)
            
            # Find new JSON files
            new_files = []
            if os.path.exists(xhs_dir):
                for root, dirs, files in os.walk(xhs_dir):
                    for f in files:
                        if f.endswith('.json') and f not in before:
                            new_files.append(os.path.join(root, f))
            
            for fpath in new_files:
                print(f'  新文件: {fpath}', file=sys.stderr)
                try:
                    items = read_xhs_json(fpath)
                    print(f'  → {len(items)} 条', file=sys.stderr)
                    for item in items:
                        if not isinstance(item, dict):
                            continue
                        note_id = (item.get('id') or item.get('note_id') or '').strip()
                        if not note_id or note_id in seen_ids:
                            continue
                        seen_ids.add(note_id)
                        
                        title = item.get('title') or item.get('display_title') or ''
                        liked = int(item.get('liked_count') or item.get('likedCount') or 0)
                        user = (item.get('nickname') or item.get('user', {}).get('nickname', ''))
                        cover_url = (item.get('cover_url') or item.get('cover', {})
                                     or (item.get('image_list', [{}])[0].get('url', '') if item.get('image_list') else ''))
                        if not title:
                            continue
                        
                        all_items.append({
                            'id': note_id, 'title': title,
                            'cover_url': cover_url, 'like': liked, 'user': user,
                        })
                        before.add(os.path.basename(fpath))
                except Exception as e:
                    print(f'  读取失败: {e}', file=sys.stderr)
                    
        except Exception as e:
            print(f'搜索 {kw} 出错: {e}', file=sys.stderr)
            continue

        if len(all_items) >= 15:
            break

    all_items.sort(key=lambda x: x['like'], reverse=True)
    top5 = all_items[:5]
    print(f'获取到 {len(top5)} 条内容', file=sys.stderr)

    today = '2026-10-05'
    lines = [f'📊 小红书旅游热度Top5（{today}）', '']

    for i, f in enumerate(top5, 1):
        title = f['title']
        like = f['like']
        user = f['user']
        cover_url = f['cover_url']
        line = f'{i}. {title}\n   👍 {like} | @{user}'
        lines.append(line)
        
        if cover_url:
            img_path = os.path.join(UPLOAD_DIR, f'push_{i}.jpg')
            try:
                r = requests.get(cover_url, timeout=15)
                if r.status_code == 200:
                    with open(img_path, 'wb') as fp:
                        fp.write(r.content)
                    print(f'  封面已下载: {img_path}', file=sys.stderr)
            except Exception as e:
                print(f'  下载封面失败: {e}', file=sys.stderr)

    lines.append('')
    lines.append('---每日11:30自动推送')
    body = '\n'.join(lines)
    print(body)

    with open(os.path.join(UPLOAD_DIR, 'push_data.json'), 'w', encoding='utf-8') as fp:
        json.dump({'feeds': top5, 'body': body}, fp, ensure_ascii=False, indent=2)

    print('=== 完成 ===', file=sys.stderr)

if __name__ == '__main__':
    main()
