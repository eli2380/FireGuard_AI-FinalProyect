# FIREGUARD AI

Interfaz científica para entender el comportamiento del fuego en microgravedad.
*Beyond Earth. Within Evidence.* — NASA Space Apps Challenge 2026 · **Flame in Freefall**.

Es un sitio estático: **HTML + CSS + JavaScript puro**, sin framework ni paso de compilación obligatorio.
Se ve igual que la versión publicada.

## Cómo abrirlo en Visual Studio Code

**Opción A — la más simple (sin instalar nada)**
1. Abre la carpeta `fireguard-ai` en VS Code (`Archivo > Abrir carpeta`).
2. Instala la extensión **Live Server** (VS Code te la sugiere sola).
3. Clic derecho en `index.html` > **Open with Live Server**.

**Opción B — con Node.js (recomendada para seguir desarrollando)**
```bash
npm install
npm run dev      # servidor local con recarga automática
npm run build    # genera la carpeta dist/ lista para subir a cualquier hosting
npm run preview  # prueba la carpeta dist/
```
Necesitas Node.js 18 o superior.

> También incluye `fireguard-standalone.html`: la misma app en **un solo archivo** (imágenes incrustadas). Se abre con doble clic.

## Estructura
```
fireguard-ai/
├── index.html              Estructura de todas las pantallas
├── css/styles.css          Todos los estilos (incluye la fuente local)
├── js/main.js              Lógica: navegación, simulador, análisis, gráficas, editor de diseño
├── assets/                 Imágenes (cada una nombrada por la pantalla donde se usa)
│   ├── fonts/              Oxanium (woff2) para que funcione sin internet
│   └── unused/             Versiones anteriores de fondos (se pueden borrar)
├── docs/api-contract.json  Contrato de ejemplo frontend <-> backend
├── scripts/build.mjs       Copia el sitio a dist/
└── fireguard-standalone.html
```

## Pantallas
| Pantalla | Id en `index.html` | Qué tiene |
|---|---|---|
| Home | `#home` | Fondo de la estación, titular y botones |
| Análisis con IA | `#ana` | Escenario, variables, resultado, evidencia, simulación, estado del análisis |
| Simulador | `#sim` | Cámara de combustión, controles ambientales, 5 estados de llama, modo Tierra vs Espacio |
| Experimentos | `#lib` | Buscador, filtros, tarjetas, panel de detalle |
| Data Intelligence | `#data` | KPIs, gráfica 3D, tendencias, mapa, correlaciones, insights |
| Configuraciones | `#set` | Tema, acento, animaciones, idioma |
| Modo experto | `#exp` | Gráfica de validación, correlaciones, variables del modelo |
| Detalle, Comparador, Historial, Reportes | `#det` `#cmpv` `#his` `#rep` | Pantallas de apoyo |

La navegación es `go('id')` (en `js/main.js`). El menú lateral está en `<aside class="sb">`.

## Editor de diseño del Home
El botón **✎ Editar diseño** (abajo) permite mover y cambiar el tamaño de elementos del Home.
Las posiciones se guardan en el navegador (`localStorage`, clave `fgL2`). **Restablecer** las borra.

## Datos de muestra (importante)
Las cifras de las pantallas (1,248 experimentos, 94 % de confianza, curvas, correlaciones, años de los
experimentos, etc.) son **de muestra**: vienen del diseño y **no están verificadas contra datos reales de NASA**.
Cada pantalla lo indica con la etiqueta *DATOS DE MUESTRA*. El simulador decide el estado de la llama solo con el
oxígeno (regla de demostración): **no predice físicamente un incendio**.

Reglas del proyecto que la interfaz respeta:
- Distinguir siempre **Observed / Inferred / Predicted / Unknown**.
- Si no hay evidencia suficiente: llama gris con trama rayada + `INSUFFICIENT EXPERIMENTAL DATA`.
- No inventar conclusiones.

## Conectar el backend
1. Reemplazar los valores de muestra por la respuesta de la API (ver `docs/api-contract.json`).
2. El estado de la llama debe venir de `flame.state` (`sustained | unstable | weakening | cold_flame | extinguished | unknown`).
3. Los botones marcados "disponible con el backend" (`toast(...)` en `js/main.js`) son los puntos de conexión.

## Fuente
**Oxanium** (SIL Open Font License), incluida en `assets/fonts/`. Es la más parecida que encontramos a la de la referencia
visual; si tienes la fuente exacta, cámbiala en `css/styles.css` (bloque `@font-face`).

## Imágenes
Los recortes de fotos provienen de las referencias de diseño del proyecto. Revisa su origen y licencia antes de
publicar el sitio. Los logos de NASA tienen reglas de uso propias (consulta las pautas de NASA).
