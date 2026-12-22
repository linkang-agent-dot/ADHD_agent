import sqlite3, json, sys
sys.stdout.reconfigure(encoding='utf-8')

conn = sqlite3.connect(r'C:\ADHD_agent\media-crawler-mcp\schema\sqlite_tables.db')
cur = conn.cursor()
cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = [r[0] for r in cur.fetchall()]
print('Tables:', tables)

for t in tables:
    try:
        cur.execute(f'SELECT COUNT(*) FROM {t}')
        count = cur.fetchone()[0]
        print(f'  {t}: {count} rows')
        if count > 0 and count < 20:
            cur.execute(f'SELECT * FROM {t} LIMIT 3')
            for row in cur.fetchall():
                print('   ', row)
    except Exception as e:
        print(f'  {t}: error - {e}')
conn.close()
