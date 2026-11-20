import sqlite3
import re
from pathlib import Path

backend_dir = Path(__file__).resolve().parent
sql_path = backend_dir / "import_all_nasa_data.sql"
db_path = backend_dir / "fireguard_dev.db"

print(f"Connecting to {db_path}...")
conn = sqlite3.connect(db_path)
c = conn.cursor()

print(f"Reading {sql_path}...")
with open(sql_path, "r", encoding="utf-8") as f:
    sql_text = f.read()

# Replace postgres specifics for sqlite
sql_text = sql_text.replace("::jsonb", "")
sql_text = re.sub(r"TRUNCATE TABLE [^;]+;", "DELETE FROM document_chunks; DELETE FROM experiment_documents; DELETE FROM evidences; DELETE FROM dataset_files;", sql_text)

print("Executing SQL script on SQLite...")
c.executescript(sql_text)
conn.commit()

# Verify counts
for table in ["dataset_files", "evidences", "experiment_documents", "document_chunks"]:
    cnt = c.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
    print(f"Table '{table}': {cnt} records")

conn.close()
print("All NASA PSI data successfully populated in SQLite!")
