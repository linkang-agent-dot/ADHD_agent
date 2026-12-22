import sqlite3, os

cookie_paths = [
    r'C:\Users\linkang\.xhs-profile\Default\Network\Cookies',
    r'C:\Users\linkang\AppData\Local\Google\Chrome\User Data\Default\Network\Cookies',
]

for cookie_path in cookie_paths:
    if not os.path.exists(cookie_path):
        print(f'NOT FOUND: {cookie_path}')
        continue
    print(f'\nSchema: {cookie_path}')
    try:
        con = sqlite3.connect(f'file:{cookie_path}?mode=ro', uri=True)
        cur = con.cursor()
        cur.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name='cookies'")
        row = cur.fetchone()
        if row:
            print('  CREATE:', row[0])
        else:
            cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = cur.fetchall()
            print('  Tables:', [t[0] for t in tables])
        con.close()
    except Exception as e:
        print(f'  Error: {e}')
