import sqlite3, json, os

db_path = r'C:\ADHD_agent\media-crawler-mcp\schema\sqlite_tables.db'
conn = sqlite3.connect(db_path)
cur = conn.cursor()

# List tables
cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = cur.fetchall()
print("Tables:", tables)

# Check for xhs data
for table in tables:
    tname = table[0]
    cur.execute(f"SELECT COUNT(*) FROM {tname}")
    count = cur.fetchone()[0]
    print(f"  {tname}: {count} rows")
    
# If there's xhs data, show some
for table in tables:
    tname = table[0]
    if 'xhs' in tname.lower() or 'xiaohong' in tname.lower():
        cur.execute(f"SELECT * FROM {tname} LIMIT 2")
        cols = [d[0] for d in cur.description]
        print(f"\n{tname} columns: {cols}")
        rows = cur.fetchall()
        for row in rows:
            print(f"  {row}")
conn.close()
