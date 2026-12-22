import requests, json, sys, os, threading, queue, time

sys.stdout.reconfigure(encoding='utf-8')
sys.stderr.reconfigure(encoding='utf-8')

MCP_BASE = 'http://localhost:18080'
UPLOAD_DIR = r'C:\ADHD_agent\openclaw\workspace\uploads'
os.makedirs(UPLOAD_DIR, exist_ok=True)

q = queue.Queue()


def sse_listener():
    r = requests.get(f'{MCP_BASE}/sse', stream=True, timeout=600)
    for line in r.iter_lines():
        if not line:
            continue
        line = line.decode('utf-8', 'ignore')
        if line.startswith('data:'):
            data = line[5:].strip()
            if data.startswith('{'):
                try:
                    msg = json.loads(data)
                except Exception:
                    continue
                if 'id' in msg and ('result' in msg or 'error' in msg):
                    q.put(msg)


def main():
    t = threading.Thread(target=sse_listener, daemon=True)
    t.start()
    time.sleep(2)
    s = requests.Session()
    sid = None
    # find session id from first data line is inside listener; instead read endpoint
    # re-open: we captured messages only. Use a second lightweight probe.
    r = requests.get(f'{MCP_BASE}/sse', stream=True, timeout=10)
    for line in r.iter_lines():
        line = line.decode()
        if line.startswith('data:'):
            ep = line[5:].strip()
            sid = ep.split('session_id=')[1]
            break
    r.close()
    print('session:', sid)

    def call(name, args, timeout=180):
        s.post(f'{MCP_BASE}/messages/?session_id={sid}', json={
            'jsonrpc': '2.0', 'id': 99, 'method': 'tools/call',
            'params': {'name': name, 'arguments': args}}, timeout=30)
        deadline = time.time() + timeout
        while time.time() < deadline:
            try:
                msg = q.get(timeout=5)
            except queue.Empty:
                continue
            if msg.get('id') == 99:
                res = msg.get('result', {})
                if 'content' in res:
                    txt = res['content'][0]['text']
                    try:
                        return json.loads(txt)
                    except Exception:
                        return {'raw': txt}
                return res
        raise TimeoutError('timeout ' + name)

    kws = ['旅游', '旅行', '出游', '攻略', '打卡']
    feeds = []
    seen = set()
    for kw in kws:
        try:
            raw = call('crawl_search', {'platform': 'xhs', 'store_type': 'json', 'keywords': kw})
        except Exception as e:
            print(f'搜索 {kw} 出错: {e}', file=sys.stderr)
            continue
        items = []
        if isinstance(raw, dict):
            for k in ('items', 'data', 'results', 'notes'):
                v = raw.get(k)
                if isinstance(v, list):
                    items = v
                    break
            if not items and isinstance(raw.get('data'), dict):
                for k in ('items', 'notes'):
                    v = raw['data'].get(k)
                    if isinstance(v, list):
                        items = v
                        break
        print(f'  {kw}: {len(items)} 条 (keys={list(raw.keys()) if isinstance(raw,dict) else type(raw)})', file=sys.stderr)
        for it in items:
            if not isinstance(it, dict):
                continue
            nid = str(it.get('note_id') or it.get('id') or it.get('noteId') or '')
            if not nid or nid in seen:
                continue
            seen.add(nid)
            title = it.get('title') or it.get('display_title') or ''
            if not title:
                continue
            user = it.get('nickname', '')
            if not user and isinstance(it.get('user'), dict):
                user = it['user'].get('nickname', '')
            like = it.get('liked_count', it.get('likedCount', 0))
            try:
                like = int(like)
            except Exception:
                like = 0
            cover = ''
            for key in ('cover_url', 'cover'):
                v = it.get(key)
                if isinstance(v, str) and v.startswith('http'):
                    cover = v
                    break
            if not cover:
                il = it.get('image_list') or it.get('imageList') or []
                if il and isinstance(il, list):
                    c0 = il[0]
                    if isinstance(c0, dict):
                        cover = c0.get('url') or c0.get('url_default') or ''
                    elif isinstance(c0, str):
                        cover = c0
            if not cover and isinstance(it.get('cover'), dict):
                cover = it['cover'].get('url_default') or it['cover'].get('url') or ''
            feeds.append({'id': nid, 'title': title, 'like': like, 'user': user, 'cover_url': cover})

    print(f'共 {len(feeds)} 条', file=sys.stderr)
    feeds.sort(key=lambda x: x['like'], reverse=True)
    feeds = feeds[:5]
    for f in feeds:
        print(json.dumps(f, ensure_ascii=False))

    with open(os.path.join(UPLOAD_DIR, 'push_data.json'), 'w', encoding='utf-8') as fp:
        json.dump({'feeds': feeds}, fp, ensure_ascii=False, indent=2)


if __name__ == '__main__':
    main()
