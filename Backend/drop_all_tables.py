import sqlite3
from pathlib import Path

db_path = Path(__file__).resolve().parent / "fireguard_dev.db"
conn = sqlite3.connect(db_path)
cur = conn.cursor()

tables = cur.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
for t in tables:
    name = t[0]
    if not name.startswith("sqlite_"):
        cur.execute(f"DROP TABLE IF EXISTS {name}")
        print(f"Dropped: {name}")

conn.commit()
conn.close()
print("All tables dropped successfully!")
