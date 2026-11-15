import sqlite3

conn = sqlite3.connect(r"C:\Users\PROBOOK\HackatonNASA\FireGuard_Curie-X\Backend\fireguard_dev.db")
cursor = conn.cursor()
tables = cursor.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
print("Tables in fireguard_dev.db:", tables)
for t in tables:
    count = cursor.execute(f"SELECT COUNT(*) FROM {t[0]}").fetchone()[0]
    print(f"  Table {t[0]}: {count} rows")
