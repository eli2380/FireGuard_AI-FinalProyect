# FIREGUARD AI — Frontend (Next.js + React + TypeScript)

Interfaz científica interactiva para el análisis y modelado visual del comportamiento de combustión en microgravedad.  
*Beyond Earth. Within Evidence.* — NASA Space Apps Challenge · **Flame in Freefall**.

---

## 1. Alcance Exclusivo del Proyecto Frontend

Este submódulo corresponde **única y exclusivamente al Frontend** de FireGuard AI:
- **Tecnologías:** Next.js 14 (App Router), React 18, TypeScript 5 (Strict Mode), TSX y CSS puro.
- **Sin Dependencias de Backend:** No incluye bases de datos, lógica de servidor, autenticaciones persistentes ni llamadas a APIs externas en vivo.
- **Datos Simulados (Mock Data):** Todo el comportamiento interactivo, KPIs, predicciones y simulaciones operan mediante datos simulados locales estructurados de acuerdo al contrato de integración de datos en `docs/api-contract.json`. Esto permite desacoplar totalmente el trabajo de frontend del equipo de backend.

---

## 2. Requisitos Previos

Asegúrate de contar con las siguientes herramientas instaladas en tu entorno local:
- **Node.js:** Versión `18.17.0` o superior (Recomendado Node.js LTS v20.x o superior).
- **npm:** Versión `9.x` o superior (incluido por defecto con Node.js).
- **Git:** Para control de versiones en la rama `Frontend`.
- **requirements.txt:** Documento formal con el detalle de versiones y requerimientos del sistema.

Verifica tus versiones ejecutando en la terminal:
```bash
node -v
npm -v
```

---

## 3. Instalación de Dependencias

Ubícate dentro del directorio `Frontend-Next` y ejecuta la instalación limpia de dependencias:

```bash
cd Frontend-Next
npm install
```

Este comando instalará de manera determinista las versiones especificadas en `package.json` y `package-lock.json`, incluyendo:
- `next`: Framework base (versión 14.2.x).
- `react` y `react-dom`: Librería de componentes (versión 18.3.x).
- `typescript` y definiciones de tipos (`@types/react`, `@types/react-dom`, `@types/node`).

---

## 4. Ejecución en Modo Desarrollo

Para iniciar el servidor local de desarrollo con hot-reload:

```bash
npm run dev
```

Abre tu navegador en:
```text
http://localhost:3000
```

Cualquier cambio realizado en los componentes `.tsx` o estilos `.css` se reflejará de forma instantánea en la interfaz.

---

## 5. Scripts Disponibles

Todos los comandos se ejecutan desde la raíz de `Frontend-Next`:

| Comando | Descripción |
| :--- | :--- |
| `npm run dev` | Inicia el servidor de desarrollo local en `http://localhost:3000`. |
| `npm run build` | Compila y optimiza el frontend para producción verificando tipos y estáticos. |
| `npm run start` | Inicia el servidor de producción con la compilación generada por `npm run build`. |
| `npm run typecheck` | Ejecuta el validador estático de TypeScript (`tsc --noEmit`) sin compilar archivos. |
| `npm run lint` | Ejecuta la verificación de estilo y buenas prácticas de Next.js. |

---

## 6. Arquitectura y Manejo de Datos Simulados (Mock Data)

Para garantizar que el frontend funcione de forma autónoma sin depender de servicios backend activos:
1. **Contrato de Integración (`docs/api-contract.json`):** Define el formato estándar para escenarios, análisis predictivo de combustión, estado de llama (`flame`), evidencias y brechas de conocimiento (`knowledge_gaps`).
2. **Fuentes de Datos Simulados:**
   - `utils/experimentsData.ts`: Catálogo estático de experimentos de combustión espacial (FLEX, ACME, CIR) y utilidades de filtrado.
   - `utils/simulatorLogic.ts`: Físicas matemáticas deterministas en microgravedad (0g), gravedad lunar (0.16g) y terrestre (1g) renderizadas en HTML5 Canvas.
   - `utils/dataVisualizations.ts`: Proyecciones matemáticas de gráficos 3D, isolíneas y matrices térmicas simuladas.
   - `utils/layoutStorage.ts`: Persistencia de orden y visibilidad de paneles del Home en `localStorage`.

Cuando el equipo de backend proporcione los endpoints definitivos, bastará con sustituir estas utilidades y contratos por llamadas `fetch` o hooks de consumo de API sin afectar la capa visual ni los componentes.

---

## 7. Estructura de Directorios

```text
Frontend-Next/
├── app/
│   ├── layout.tsx             # Root layout con metadatos, fuentes Oxanium y carga de estilos globales
│   └── page.tsx               # Orquestador principal de vistas y estado de navegación
├── components/
│   ├── layout/                # Componentes estructurales reutilizables
│   │   ├── Header.tsx         # Cabecera tecnológica con corte diagonal SVG
│   │   ├── Sidebar.tsx        # Menú lateral con isotipo y accesos directos
│   │   ├── Navbar.tsx         # Barra de navegación por pestañas y herramientas
│   │   ├── Toast.tsx          # Notificaciones flotantes del sistema
│   │   └── LayoutEditor.tsx   # Modal de edición y reordenamiento de módulos del Home
│   └── views/                 # Vistas funcionales del sistema
│       ├── HomeView.tsx       # Vista principal (Hero, radar canvas, conclusiones IA, KPIs)
│       ├── AnalysisView.tsx   # Pipeline de análisis de llama con IA y variables espaciales
│       ├── SimulatorView.tsx  # Simulador interactivo en canvas de física de combustión
│       ├── ExperimentsView.tsx# Biblioteca y catálogo de misiones y experimentos
│       ├── DataIntelligenceView.tsx # Visualizaciones 3D y análisis exploratorio de datos
│       ├── ExpertView.tsx     # Validación científica (curvas medidas vs modelo)
│       ├── SettingsView.tsx   # Selector de temas de color y accesibilidad
│       ├── DetailView.tsx     # Ficha detallada de un experimento científico
│       ├── ComparatorView.tsx # Comparador interactivo de escenarios de gravedad
│       ├── HistoryView.tsx    # Historial de simulaciones y análisis ejecutados
│       └── ReportsView.tsx    # Generador y previsualización de reportes científicos
├── docs/
│   └── api-contract.json      # Contrato de datos para integración con backend
├── public/
│   └── assets/                # Imágenes, logos de NASA y fuentes tipográficas
├── styles/
│   ├── styles.css             # Hojas de estilo CSS originales conservadas al 100%
│   └── themes.css             # Paletas de colores originales (acero, cian, ámbar, etc.)
├── types/                     # Interfaces y tipos TypeScript
│   ├── navigation.ts
│   ├── simulator.ts
│   ├── experiments.ts
│   └── layoutEditor.ts
├── utils/                     # Lógica matemática, simuladores y datos mock
│   ├── simulatorLogic.ts
│   ├── experimentsData.ts
│   ├── dataVisualizations.ts
│   └── layoutStorage.ts
├── next.config.mjs            # Configuración de Next.js
├── tsconfig.json              # Configuración estricta de TypeScript
├── package.json               # Dependencias y scripts del frontend
├── package-lock.json          # Árbol de versiones bloqueado
├── requirements.txt           # Especificación técnica formal de requerimientos y versiones
└── README.md                  # Esta documentación técnica
```

---

## 8. Normas de Colaboración y Restricciones de Git

- **Trabajo Exclusivo en la Rama `Frontend`:** Todo commit y push debe realizarse sobre la rama `Frontend`.
- **Ámbito Delimitado:** No modificar archivos fuera del directorio `Frontend-Next`.
- **Integridad Visual:** La paleta de colores, tipografías, animaciones y diseño original deben mantenerse intactos en cualquier ampliación o refactorización.
