import os, json

f = r'C:\Users\linkang\.openclaw\workspace\uploads\push_data.json'
if os.path.exists(f):
    with open(f, encoding='utf-8') as fp:
        d = json.load(fp)
    feeds = d.get('feeds', [])
    print(f'Found {len(feeds)} feeds')
    for i, feed in enumerate(feeds[:5], 1):
        print(f'{i}. title={feed.get("title","")} likes={feed.get("like",0)}')
        print(f'   cover={feed.get("cover_url","")}')
        print(f'   user={feed.get("user","")}')
else:
    print('No push_data.json found')

# Also check uploads directory for any push images
import glob
imgs = glob.glob(r'C:\Users\linkang\.openclaw\workspace\uploads\push_*.jpg')
imgs += glob.glob(r'C:\Users\linkang\.openclaw\workspace\uploads\xhs_*.jpg')
imgs += glob.glob(r'C:\Users\linkang\.openclaw\workspace\uploads\*push*.jpg')
print(f'\nPush images found: {imgs}')
