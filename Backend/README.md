# FIREGUARD AI - Backend

Plataforma de inteligencia de evidencia científica para seguridad contra incendios en microgravedad.  
Desarrollado para el reto **Flame in Freefall** - *NASA Space Apps Challenge 2026*.

---

## 1. Arquitectura y Tecnologías

- **Framework Web:** [FastAPI](https://fastapi.tiangolo.com/) (Python 3.11+)
- **Base de Datos:** [PostgreSQL](https://www.postgresql.org/) (Soporta local y [Neon Database](https://neon.tech/))
- **ORM:** [SQLAlchemy 2.0](https://www.sqlalchemy.org/) con tipado estricto `Mapped` y `mapped_column`
- **Migraciones:** [Alembic](https://alembic.sqlalchemy.org/)
- **Validación de Datos:** [Pydantic V2](https://docs.pydantic.dev/)
- **Procesamiento Científico:** [Pandas](https://pandas.pydata.org/) & [NumPy](https://numpy.org/)
- **Testing:** [Pytest](https://docs.pytest.org/) & [HTTPX](https://www.python-httpx.org/)
- **Documentación Interactiva:** OpenAPI (Swagger UI y ReDoc)

---

## 2. Requisitos Previos

- Python 3.11 o superior instalado.
- PostgreSQL en ejecución localmente o una base de datos en Neon.
- Git.

---

## 3. Instalación y Configuración Local

### Paso 1: Clonar el repositorio y ubicarse en la carpeta Backend
```bash
git checkout backend
cd Backend
```

### Paso 2: Crear y activar el entorno virtual
En Windows (PowerShell):
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```
En Linux / macOS:
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### Paso 3: Instalar dependencias
```bash
pip install -r requirements.txt
```

### Paso 4: Configurar variables de entorno
Crea tu archivo `.env` basado en `.env.example`:
```env
PROJECT_NAME="FIREGUARD AI"
PROJECT_VERSION="1.0.0"
API_PREFIX="/api"
DATABASE_URL="postgresql+psycopg://postgres:tu_password@localhost:5432/fireguard_db"
```

### Paso 5: Ejecutar migraciones de base de datos
Aplica todas las migraciones para inicializar las tablas `dataset_files` y `evidences`:
```bash
alembic upgrade head
```

---

## 4. Ejecución del Servidor

Inicia el servidor en modo desarrollo con recarga en vivo:
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

- **API Base:** `http://localhost:8000`
- **Documentación Swagger:** `http://localhost:8000/docs`
- **Documentación ReDoc:** `http://localhost:8000/redoc`
- **Health Check:** `http://localhost:8000/api/health`

---

## 5. Ejecución de Pruebas Automatizadas

El backend incluye una suite de pruebas aislada que no requiere base de datos externa (utiliza SQLite en memoria y carpetas temporales para el almacenamiento de archivos):

```bash
pytest -v
```

Cobertura de pruebas:
- Subida, inspección y validación de datasets CSV/XLSX.
- Rechazo de formatos no válidos y archivos vacíos.
- Búsqueda tolerante por columnas (case-insensitive) y en texto libre.
- Creación e ingesta automática de `Evidence`.
- Consultas y filtros combinados por parámetros físicos (O2, Presión, Flujo, Gravedad, Combustible, Resultado).
- **Filtros genéricos sobre columnas arbitrarias no estandarizadas (`raw_data`).**
- Resumen y auditoría de variables (distinción entre cero y valores no reportados).
- Comparación lado a lado de 2 a 5 experimentos.
- Preflight y cabeceras de CORS.

---

## 6. Estructura del Proyecto

```text
Backend/
├── app/
│   ├── core/               # Configuraciones globales y variables de entorno
│   ├── database/           # Conexión SQLAlchemy, Base declarativa y sesiones
│   ├── data_import/        # Inspección criptográfica (SHA256), lectura y validación
│   ├── models/             # Modelos de base de datos (DatasetFile, Evidence)
│   ├── routers/            # Endpoints API (upload, evidence)
│   ├── schemas/            # Esquemas de entrada y salida Pydantic
│   └── services/           # Lógica de negocio e ingesta de evidencia científica
├── data/
│   ├── raw/                # Archivos de datos subidos (identificados por UUID)
│   └── processed/          # Espacio para datasets transformados
├── migrations/             # Historial y scripts de migración Alembic
├── tests/                  # Suite de pruebas unitarias y de integración
├── alembic.ini             # Configuración de migraciones
├── BITACORA_MODULOS.txt    # Bitácora técnica y justificación de módulos
├── CONTRATOS_API_FRONTEND.md # Guía y contratos JSON para el frontend
├── requirements.txt        # Dependencias fijadas del proyecto
└── pytest.ini              # Configuración de pruebas
```

---

## 7. Despliegue en Producción (Render + Neon)

Conforme al acuerdo del equipo, el backend se despliega en **Render** conectado a **Neon PostgreSQL**:

### En Render (Web Service):
1. **Environment:** `Python 3`
2. **Root Directory:** `Backend`
3. **Build Command:**
   ```bash
   pip install -r requirements.txt && alembic upgrade head
   ```
4. **Start Command:**
   ```bash
   uvicorn app.main:app --host 0.0.0.0 --port $PORT
   ```
5. **Environment Variables:**
   - `DATABASE_URL`: URL de conexión proporcionada por Neon (usar prefijo `postgresql+psycopg://...`).
   - `PROJECT_NAME`: `FIREGUARD AI`
   - `PYTHON_VERSION`: `3.11.8` o compatible.
