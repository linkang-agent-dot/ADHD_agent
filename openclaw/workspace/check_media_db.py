
import sqlite3, os

db = r'C:\ADHD_agent\media-crawler-mcp\schema\sqlite_tables.db'
conn = sqlite3.connect(db)
c = conn.cursor()
c.execute("SELECT name FROM sqlite_master WHERE type='table'")
print([r[0] for r in c.fetchall()])

# Check if there's data in any xhs table
for table in c.fetchall():
    tname = table[0]
    if 'xhs' in tname.lower() or 'note' in tname.lower():
        c.execute(f"SELECT COUNT(*) FROM {tname}")
        print(f"{tname}: {c.fetchone()[0]} rows")
conn.close()
