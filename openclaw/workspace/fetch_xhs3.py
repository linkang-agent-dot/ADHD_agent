#!/usr/bin/env python
"""Fetch XHS travel content via MediaCrawler MCP."""
import requests, json, sys, os, time

sys.stdout.reconfigure(encoding='utf-8')
sys.stderr.reconfigure(encoding='utf-8')

MCP_BASE = 'http://localhost:18080'
UPLOAD_DIR = r'C:\ADHD_agent\openclaw\workspace\uploads'
os.makedirs(UPLOAD_DIR, exist_ok=True)

def init_mcp():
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
    session_id = endpoint.split('session_id=')[1]
    return s, session_id

def call_mcp(s, session_id, tool_name, arguments, timeout=120):
    endpoint = f'{MCP_BASE}/messages/?session_id={session_id}'
    resp = s.post(endpoint, json={
        'jsonrpc': '2.0', 'id': 99, 'method': 'tools/call',
        'params': {'name': tool_name, 'arguments': arguments}
    }, timeout=timeout)
    result_text = resp.json()['result']['content'][0]['text']
    return json.loads(result_text)

def main():
    print('=== 小红书旅游推送开始 ===')
    try:
        s, session_id = init_mcp()
        print(f'MCP session: {session_id[:16]}...')
    except Exception as e:
        print(f'MCP初始化失败: {e}')
        return

    kws = ['旅游', '旅行', '出游', '攻略', '打卡']
    all_items = []
    seen_ids = set()

    for kw in kws:
        try:
            raw = call_mcp(s, session_id, 'crawl_search', {
                'platform': 'xhs', 'store_type': 'json', 'keywords': kw
            }, timeout=120)
            items = raw.get('items', []) if isinstance(raw, dict) else []
            print(f'关键词「{kw}」返回 {len(items)} 条', file=sys.stderr)
        except Exception as e:
            print(f'搜索 {kw} 出错: {e}', file=sys.stderr)
            continue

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
                'id': note_id,
                'title': title,
                'cover_url': cover_url,
                'like': liked,
                'user': user,
            })

        if len(all_items) >= 15:
            break

    all_items.sort(key=lambda x: x['like'], reverse=True)
    top5 = all_items[:5]
    print(f'获取到 {len(top5)} 条内容', file=sys.stderr)

    today = '2026-10-05'
    lines = [f'📊 小红书旅游热度Top5（{today}）', '']
    push_texts = []

    for i, f in enumerate(top5, 1):
        title = f['title']
        like = f['like']
        user = f['user']
        cover_url = f['cover_url']

        line = f'{i}. {title}\n   👍 {like} | @{user}'
        lines.append(line)
        push_texts.append({'title': title, 'like': like, 'user': user, 'cover_url': cover_url})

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

    # 保存数据
    with open(os.path.join(UPLOAD_DIR, 'push_data.json'), 'w', encoding='utf-8') as fp:
        json.dump({'feeds': push_texts, 'body': body}, fp, ensure_ascii=False, indent=2)

    print('=== 完成 ===', file=sys.stderr)

if __name__ == '__main__':
    main()
