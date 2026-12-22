import requests, json

session_id = '7a23fe1b51084289acd09caf7f9bff4f'
endpoint = f'/messages/?session_id={session_id}'

keywords_list = ['旅游', '旅行', '出游', '攻略', '打卡']
all_results = []

for kw in keywords_list:
    try:
        resp = requests.post(f'http://127.0.0.1:18080{endpoint}', json={
            'jsonrpc': '2.0', 'id': 1, 'method': 'tools/call',
            'params': {'name': 'crawl_search', 'arguments': {
                'platform': 'xhs',
                'store_type': 'json',
                'keywords': kw
            }}
        }, timeout=30)
        data = resp.json()
        if 'result' in data:
            content = data['result'].get('content', [])
            for item in content[:5]:
                text = item.get('content', '') if isinstance(item, dict) else str(item)
                if text and len(text) > 20:
                    all_results.append(text)
            print(f'关键词[{kw}]获取到{len(content)}条')
        else:
            print(f'关键词[{kw}]无结果')
    except Exception as e:
        print(f'关键词[{kw}]出错: {e}')

# 去重
seen = set()
unique = []
for r in all_results:
    key = r[:50]
    if key not in seen:
        seen.add(key)
        unique.append(r)

print(f'\n总共去重后获取到 {len(unique)} 条内容\n')
for i, r in enumerate(unique[:5], 1):
    print(f'--- 内容{i} ---')
    print(r[:300])
    print()
