import sys
import os
from pathlib import Path
import psycopg

backend_dir = Path(__file__).resolve().parent
sql_file = backend_dir / "import_all_nasa_data.sql"

def main():
    password = sys.argv[1] if len(sys.argv) > 1 else input("Introduce tu contraseña de PostgreSQL (usuario postgres): ")
    dbname = sys.argv[2] if len(sys.argv) > 2 else "fireguard_db"
    user = sys.argv[3] if len(sys.argv) > 3 else "postgres"
    host = "127.0.0.1"
    port = 5432

    print(f"Conectando a PostgreSQL en {host}:{port}/{dbname} como {user}...")
    try:
        conn = psycopg.connect(dbname=dbname, user=user, password=password, host=host, port=port, autocommit=True)
    except Exception as e:
        print(f"❌ Error al conectar a PostgreSQL: {e}")
        return

    print("Conexión exitosa. Leyendo script SQL maestro (6.77 MB)...")
    sql_text = sql_file.read_text(encoding="utf-8")

    print("Ejecutando importación completa de las 12 investigaciones y sus documentos...")
    with conn.cursor() as cur:
        cur.execute(sql_text)
    
    print("✅ ¡Importación completada con éxito!")
    print("Ya puedes ir a pgAdmin, refrescar la tabla 'evidences' y verás todos los ensayos y documentos cargados.")

if __name__ == "__main__":
    main()
