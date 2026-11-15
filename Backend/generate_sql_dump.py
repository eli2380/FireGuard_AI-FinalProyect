import sqlite3
import json
from pathlib import Path

backend_dir = Path(__file__).resolve().parent
sqlite_path = backend_dir / "fireguard_dev.db"
output_sql_path = backend_dir / "import_all_nasa_data.sql"

conn = sqlite3.connect(sqlite_path)
c = conn.cursor()

def sql_quote(val):
    if val is None:
        return 'NULL'
    if isinstance(val, (int, float)):
        return str(val)
    if isinstance(val, (dict, list)):
        val = json.dumps(val, ensure_ascii=False)
    s = str(val).replace("'", "''")
    return f"'{s}'"

print("Exportando datos a SQL para PostgreSQL...")
with open(output_sql_path, "w", encoding="utf-8") as f:
    f.write("-- =====================================================================\n")
    f.write("-- SCRIPT DE IMPORTACIÓN TOTAL DE NASA PSI PARA POSTGRESQL (PGADMIN)\n")
    f.write("-- Contiene: 12 Investigaciones, 3,798 Ensayos y 44 Documentos/PDFs (4,225 págs)\n")
    f.write("-- =====================================================================\n\n")
    f.write("BEGIN;\n\n")
    f.write("-- 1. Limpieza de datos antiguos\n")
    f.write("TRUNCATE TABLE document_chunks, experiment_documents, evidences, dataset_files RESTART IDENTITY CASCADE;\n\n")

    # 1. dataset_files
    print("1/4. Exportando dataset_files...")
    rows = c.execute("SELECT id, original_filename, stored_filename, extension, size_bytes, sha256, status, rows, columns_count, report, created_at FROM dataset_files").fetchall()
    for r in rows:
        rep_val = sql_quote(r[9])
        f.write(f"INSERT INTO dataset_files (id, original_filename, stored_filename, extension, size_bytes, sha256, status, rows, columns_count, report, created_at) VALUES ({r[0]}, {sql_quote(r[1])}, {sql_quote(r[2])}, {sql_quote(r[3])}, {r[4]}, {sql_quote(r[5])}, {sql_quote(r[6])}, {sql_quote(r[7])}, {sql_quote(r[8])}, {rep_val}::jsonb, {sql_quote(r[10])});\n")

    # 2. evidences
    print(f"2/4. Exportando evidences...")
    rows = c.execute("SELECT id, dataset_file_id, source_row_index, experiment_name, investigation, epistemic_status, fuel, oxygen_percentage, pressure_kpa, flow_velocity_cms, gravity_level, outcome, raw_data, metadata_info, created_at FROM evidences").fetchall()
    print(f"     Total ensayos: {len(rows)}")
    for r in rows:
        raw_val = sql_quote(r[12])
        meta_val = sql_quote(r[13])
        o2_val = r[7] if r[7] is not None else "NULL"
        p_val = r[8] if r[8] is not None else "NULL"
        flow_val = r[9] if r[9] is not None else "NULL"
        f.write(f"INSERT INTO evidences (id, dataset_file_id, source_row_index, experiment_name, investigation, epistemic_status, fuel, oxygen_percentage, pressure_kpa, flow_velocity_cms, gravity_level, outcome, raw_data, metadata_info, created_at) VALUES ({r[0]}, {r[1]}, {r[2]}, {sql_quote(r[3])}, {sql_quote(r[4])}, {sql_quote(r[5])}, {sql_quote(r[6])}, {o2_val}, {p_val}, {flow_val}, {sql_quote(r[10])}, {sql_quote(r[11])}, {raw_val}::jsonb, {meta_val}::jsonb, {sql_quote(r[14])});\n")

    # 3. experiment_documents
    print("3/4. Exportando experiment_documents...")
    rows = c.execute("SELECT id, original_filename, file_type, file_size_bytes, sha256, total_pages, total_chunks, evidence_id, experiment_name, investigation, title, description, created_at FROM experiment_documents").fetchall()
    print(f"     Total documentos/PDFs: {len(rows)}")
    for r in rows:
        ev_id = r[7] if r[7] is not None else "NULL"
        f.write(f"INSERT INTO experiment_documents (id, original_filename, file_type, file_size_bytes, sha256, total_pages, total_chunks, evidence_id, experiment_name, investigation, title, description, created_at) VALUES ({r[0]}, {sql_quote(r[1])}, {sql_quote(r[2])}, {r[3]}, {sql_quote(r[4])}, {r[5]}, {r[6]}, {ev_id}, {sql_quote(r[8])}, {sql_quote(r[9])}, {sql_quote(r[10])}, {sql_quote(r[11])}, {sql_quote(r[12])});\n")

    # 4. document_chunks
    print("4/4. Exportando document_chunks...")
    rows = c.execute("SELECT id, document_id, chunk_index, page_number, content, char_count, created_at FROM document_chunks").fetchall()
    print(f"     Total fragmentos RAG: {len(rows)}")
    for r in rows:
        f.write(f"INSERT INTO document_chunks (id, document_id, chunk_index, page_number, content, char_count, created_at) VALUES ({r[0]}, {r[1]}, {r[2]}, {r[3]}, {sql_quote(r[4])}, {r[5]}, {sql_quote(r[6])});\n")

    f.write("\n-- Actualizar secuencias autoincrementables\n")
    f.write("SELECT setval('dataset_files_id_seq', COALESCE((SELECT MAX(id) FROM dataset_files), 1));\n")
    f.write("SELECT setval('evidences_id_seq', COALESCE((SELECT MAX(id) FROM evidences), 1));\n")
    f.write("SELECT setval('experiment_documents_id_seq', COALESCE((SELECT MAX(id) FROM experiment_documents), 1));\n")
    f.write("SELECT setval('document_chunks_id_seq', COALESCE((SELECT MAX(id) FROM document_chunks), 1));\n\n")
    f.write("COMMIT;\n")

print(f"¡Script SQL generado exitosamente en: {output_sql_path} ({output_sql_path.stat().st_size / 1024 / 1024:.2f} MB)!")
