import sys
from pathlib import Path

# Add backend directory to path
backend_dir = Path(__file__).resolve().parent
sys.path.insert(0, str(backend_dir))

from app.database.connection import engine
from app.database.base import Base
import app.models  # Load all models

print("Creating all tables in database:", engine.url)
Base.metadata.create_all(bind=engine)
print("Tables created successfully!")

import sqlite3
conn = sqlite3.connect(r"C:\Users\PROBOOK\HackatonNASA\FireGuard_Curie-X\Backend\fireguard_dev.db")
print("Verified tables in sqlite:", conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall())
