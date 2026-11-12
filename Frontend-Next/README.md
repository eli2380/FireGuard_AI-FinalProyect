# FIREGUARD AI (Next.js + React + TypeScript)

Interfaz científica para entender el comportamiento del fuego en microgravedad.
*Beyond Earth. Within Evidence.* — NASA Space Apps Challenge 2026 · **Flame in Freefall**.

Este proyecto ha sido migrado completamente a una arquitectura moderna con:
- **Next.js 14 (App Router)**
- **React 18**
- **TypeScript 5 (Strict Mode)**
- **CSS puro idéntico al original**

Conserva el 100% de la identidad visual, colores, animaciones, físicas del simulador, gráficos SVG y responsividad de la versión original.

## Estructura del Proyecto

```
fireguard-ai-next/
├── app/
│   ├── layout.tsx             # Root layout con metadatos y carga de estilos globales
│   └── page.tsx               # Orquestador de vistas, navegación y estado global
├── components/
│   ├── layout/
│   │   ├── Header.tsx         # Cabecera tecnológica superior con corte diagonal SVG
│   │   ├── Sidebar.tsx        # Menú lateral con logo NASA y enlaces directos
│   │   ├── Navbar.tsx         # Barra de navegación principal y herramientas
│   │   ├── Toast.tsx          # Notificaciones flotantes
│   │   └── LayoutEditor.tsx   # Editor de diseño interactivo del Home (localStorage fgL2)
│   └── views/
│       ├── HomeView.tsx       # Pantalla de Inicio (Hero, radar canvas, conclusiones IA, KPIs)
│       ├── AnalysisView.tsx   # Análisis con IA (pipeline, variables, resultado, simulación)
│       ├── SimulatorView.tsx  # Simulador de combustión en vivo con físicas en canvas
│       ├── ExperimentsView.tsx# Biblioteca de experimentos con filtros, búsqueda y fichas
│       ├── DataIntelligenceView.tsx # Inteligencia de datos (gráfica 3D, tendencias, correlaciones)
│       ├── ExpertView.tsx     # Modo experto (curva de validación medida vs modelo)
│       ├── SettingsView.tsx   # Configuración de temas, acentos y accesibilidad
│       ├── DetailView.tsx     # Detalle completo de la ficha del experimento
│       ├── ComparatorView.tsx # Comparador de escenarios (Tierra 1g vs Microgravedad 0g)
│       ├── HistoryView.tsx    # Historial de escenarios analizados
│       └── ReportsView.tsx    # Generación y previsualización de reportes científicos
├── public/
│   └── assets/                # Imágenes, logos de NASA y fuentes Oxanium
├── styles/
│   ├── styles.css             # Estilos originales completos adaptados
│   └── themes.css             # Paletas temáticas originales (acero, teal, claro, etc.)
├── types/
│   ├── navigation.ts          # Tipos e interfaces de navegación y rutas
│   ├── simulator.ts           # Tipos del motor de simulación, estados y partículas
│   ├── experiments.ts         # Interfaces de experimentos, filtros y vistas
│   └── layoutEditor.ts        # Tipos del editor de diseño del Home
├── utils/
│   ├── simulatorLogic.ts      # Motor matemático de la llama, curvas bezier y estados
│   ├── experimentsData.ts     # Catálogo de experimentos y utilidades de filtrado
│   ├── dataVisualizations.ts  # Proyección 3D ortográfica, sparklines y mapa de calor
│   └── layoutStorage.ts       # Persistencia de diseño en localStorage
├── next.config.mjs
├── tsconfig.json
└── package.json
```

## Instrucciones de Ejecución

```bash
# Instalar dependencias
npm install

# Modo desarrollo (servidor local en http://localhost:3000)
npm run dev

# Verificación de tipos estáticos de TypeScript
npm run typecheck

# Compilar para producción
npm run build

# Iniciar servidor de producción
npm run start
```
