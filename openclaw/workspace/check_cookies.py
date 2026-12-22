import sqlite3, os, json

cookie_paths = [
    r'C:\Users\linkang\.xhs-profile\Default\Network\Cookies',
    r'C:\Users\linkang\.xhs-profile\Default\Cookies',
    r'C:\Users\linkang\AppData\Local\Google\Chrome\User Data\Default\Network\Cookies',
]

for cookie_path in cookie_paths:
    if not os.path.exists(cookie_path):
        print(f'NOT FOUND: {cookie_path}')
        continue
    print(f'Found: {cookie_path}')
    try:
        con = sqlite3.connect(f'file:{cookie_path}?mode=ro', uri=True)
        cur = con.cursor()
        cur.execute("SELECT host, name, value FROM cookies WHERE host LIKE '%xiaohongshu%' OR host LIKE '%xhs%' OR host LIKE '%redbook%'")
        rows = cur.fetchall()
        for r in rows:
            print(f'  host={r[0]}, name={r[1]}, value={r[2][:50] if r[2] else None}')
        con.close()
    except Exception as e:
        print(f'  Error: {e}')
