
import sqlite3, os

db = r'C:\ADHD_agent\media-crawler-mcp\schema\sqlite_tables.db'
conn = sqlite3.connect(db)
c = conn.cursor()

# Check xhs_note schema and data
c.execute("PRAGMA table_info(xhs_note)")
print("xhs_note columns:")
for col in c.fetchall():
    print(" ", col)

c.execute("SELECT COUNT(*) FROM xhs_note")
print(f"\nxhs_note rows: {c.fetchone()[0]}")

# Get recent travel-related notes
c.execute("""
    SELECT note_id, title, nickname, liked_count, cover_url, desc
    FROM xhs_note 
    ORDER BY ROWID DESC 
    LIMIT 20
""")
print("\nRecent notes:")
for row in c.fetchall():
    print(row)
conn.close()
