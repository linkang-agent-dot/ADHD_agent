import os, json

f = r'C:\Users\linkang\.openclaw\workspace\uploads\push_data.json'
if os.path.exists(f):
    d = json.load(open(f, encoding='utf-8'))
    feeds = d.get('feeds', [])
    print(f'Found {len(feeds)} feeds in push_data.json')
    for i, feed in enumerate(feeds[:5], 1):
        print(f'{i}. title={feed.get("title","")} | likes={feed.get("like",0)} | user={feed.get("user","")}')
        print(f'   cover_url={feed.get("cover_url","")}')
else:
    print('No push_data.json found')
