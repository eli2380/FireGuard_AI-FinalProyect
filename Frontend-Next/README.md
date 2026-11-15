
# FIREGUARD AI
Plataforma de inteligencia de evidencia para seguridad contra incendios en microgravedad · NASA Space Apps 2026 · *Flame in Freefall*.

- `Frontend-Next/` Next.js + React (UI: Inicio · Análisis · Simulador · Experimentos · Inteligencia de datos · Asistente · Configuración).
- `backend/` FastAPI (`/analyze /predict /coverage /chat /experiments`), `pipeline/clean_psi.py` (pandas) y `schema.sql` (PostgreSQL).

```bash
cd backend && pip install -r requirements.txt && uvicorn app.main:app --reload   # API en :8000
cd Frontend-Next && npm i && NEXT_PUBLIC_API_URL=http://localhost:8000 npm run dev  # sin la variable usa el cálculo local
pytest backend/tests
```
Regla del proyecto: cada afirmación se etiqueta OBSERVADO / INFERIDO / PREDICHO / DESCONOCIDO y, sin evidencia, la plataforma responde «datos insuficientes».
# FIREGUARD AI (Next.js & React)

Interfaz científica para entender el comportamiento del fuego en microgravedad.
*Beyond Earth. Within Evidence.* — NASA Space Apps Challenge 2026 · **Flame in Freefall**.

Proyecto frontend migrado a **React.js** y **Next.js**, conservando con fidelidad total el diseño visual, la paleta de colores, la tipografía Oxanium, la estructura semántica, los estilos CSS y todas las funcionalidades interactivas originales.

---

## 🚀 Inicio Rápido

Desde la raíz del repositorio o dentro de `fireguard-ai/`:

```bash
# 1. Instalar dependencias (si no se han instalado)
npm install

# 2. Iniciar servidor de desarrollo
npm run dev

# 3. Compilar para producción
npm run build

# 4. Iniciar servidor de producción
npm run start
```

Abre en tu navegador: [http://localhost:3000](http://localhost:3000)

---

## 🏛️ Arquitectura del Proyecto

El proyecto está organizado siguiendo las convenciones modernas de Next.js (App Router):

```
fireguard-ai/
├── app/                              # Rutas y páginas de Next.js
│   ├── layout.jsx                    # Layout raíz (HTML, Providers, AppShell)
│   ├── page.jsx                      # Inicio (/)
│   ├── ana/ & analisis/              # Análisis con IA (/ana y /analisis)
│   ├── sim/ & simulador/             # Simulador de combustión (/sim y /simulador)
│   ├── lib/ & experimentos/          # Catálogo de experimentos (/lib y /experimentos)
│   ├── data/                         # Inteligencia de datos (/data)
│   ├── chat/ & asistente/            # Asistente IA (/chat y /asistente)
│   ├── set/ & configuracion/         # Configuración y apariencia (/set y /configuracion)
│   ├── exp/ & experto/               # Modo experto (/exp y /experto)
│   ├── det/ & detalle/               # Detalle de experimento (/det y /detalle)
│   ├── cmpv/ & comparador/           # Comparador de escenarios (/cmpv y /comparador)
│   ├── his/ & historial/             # Historial de análisis (/his y /historial)
│   └── rep/ & reportes/              # Generador de reportes (/rep y /reportes)
│
├── components/                       # Componentes modulares en React (JSX)
│   ├── layout/
│   │   ├── AppShell.jsx              # Estructura general (.app, .bg, grid de 2 columnas)
│   │   ├── Sidebar.jsx               # Menú lateral HUD, logo NASA, insignias
│   │   ├── Header.jsx                # Encabezado HUD SVG interactivo
│   │   └── LanguageMenu.jsx          # Selector de idioma (Español / English)
│   ├── views/
│   │   ├── HomeView.jsx              # Vista principal, titular, tarjetas, insights
│   │   ├── AnalysisView.jsx          # Flujo de análisis en 4 pasos, variables, evidencia
│   │   ├── SimulatorView.jsx         # Cámara de combustión, controles ambientales, 5 estados
│   │   ├── ExperimentsView.jsx       # Catálogo, filtros, cuadrícula/lista, panel detallado
│   │   ├── DataView.jsx              # Gráficas, matriz de vacíos, tendencias, correlaciones
│   │   ├── ChatView.jsx              # Asistente científico con referencias verificadas
│   │   ├── SettingsView.jsx          # Tema, color de acento, animaciones, modo misión
│   │   ├── ExpertView.jsx            # Modelo de similitud y gráficas técnicas
│   │   ├── DetailView.jsx            # Ficha técnica estructurada e imágenes de referencia
│   │   ├── ComparatorView.jsx        # Comparador dinámico de 2 a 4 experimentos
│   │   ├── HistoryView.jsx           # Registro cronológico de consultas
│   │   └── ReportsView.jsx           # Generación de reportes científicos
│   └── common/
│       ├── FlameCanvas.jsx           # Motor de partículas de llama en HTML5 Canvas
│       └── RadarCanvas.jsx           # Animación radar en Canvas
│
├── context/                          # Estado global de la aplicación (React Context)
│   ├── NavigationContext.jsx         # Enrutamiento, navegación activa y selección
│   ├── I18nContext.jsx               # Internacionalización (ES/EN) con persistencia local
│   ├── SettingsContext.jsx           # Apariencia, acento, accesibilidad y Modo Misión
│   └── ToastContext.jsx              # Notificaciones flotantes en pantalla
│
├── lib/                              # Utilidades, motores y servicios
│   ├── evidence.js                   # Algoritmo de similitud y cálculo de vacíos O₂ × P
│   ├── simulatorEngine.js            # Física de partículas y colorimetría de la llama
│   ├── api.js                        # Endpoints y mocks de API
│   └── data/
│       ├── experimentsData.js        # Base de datos de experimentos (10 ensayos NASA)
│       └── i18nData.js               # Diccionario bilingüe completo
│
├── public/                           # Recursos estáticos
│   ├── assets/                       # Fotografías, texturas, logos e iconos
│   │   └── fonts/                    # Tipografía Oxanium (pesos 300 a 700)
│   └── data/
│       └── experiments.json          # Archivo de datos de experimentos
│
└── styles/
    └── globals.css                   # Hoja de estilos completa adaptada para Next.js
```

---

## 🎨 Conservación del Diseño y Fidelidad Visual

- **Colorimetría Índigo/Navy**: Se preservan estrictamente las paletas oscuras (`#1b1c3a`, `#080D19`) y áreas de lectura clara (`#e8e8f1`).
- **Tipografía Oxanium**: Se carga localmente desde `public/assets/fonts/` en formatos woff2 de alto rendimiento.
- **Micro-interacciones y Animaciones**:
  - Partículas de llama en vivo con cambio suave de modo (`Sostenida`, `Inestable`, `Debilitándose`, `Llama Fría`, `Apagada`).
  - Radar animado de detección de variables.
  - Indicador de estado en 4 pasos del análisis científico.
  - Gráficas SVG interactivas (curvas temporales, mapa de calor matricial, mapa de vacíos de conocimiento).
- **Selector de Idioma**: Conmutación instantánea entre Español e Inglés (`fg_lang` en `localStorage`).

---

## 🧪 Pruebas y Verificación

Todas las rutas han sido verificadas con código de estado HTTP 200 y renderizado estático optimizado:
- Rutas canónicas: `/`, `/ana`, `/sim`, `/lib`, `/data`, `/chat`, `/set`, `/exp`, `/det`, `/cmpv`, `/his`, `/rep`
- Alias en español: `/analisis`, `/simulador`, `/experimentos`, `/asistente`, `/configuracion`, `/experto`, `/detalle`, `/comparador`, `/historial`, `/reportes`


