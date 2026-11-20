'use client';

import React, { useRef, useState, useEffect, useCallback, useMemo } from 'react';
import * as THREE from 'three';
import { useI18n } from '@/context/I18nContext';
import { useNavigation } from '@/context/NavigationContext';
import {
  FUEL_PROFILES,
  BENCHMARK_EXPERIMENTS,
  detectFuelProfile,
  calculateFlamePhysics
} from '@/lib/flame3dProfiles';
import { catalogExperiments } from '@/lib/api';

const ENVIRONMENTS = {
  earth: {
    id: 'earth',
    name: 'Tierra',
    nameEn: 'Earth',
    icon: '🌍',
    gravity: 1.0,
    gravityLabel: '1.0 g (Tierra)',
    o2: 21.0,
    pressureKpa: 101.325,
    pressureLabel: '101.3 kPa (1.0 atm)',
    flowCms: 0.0,
    shapeName: 'Cono Elongado Boyante',
    grashof: '1.4 × 10⁴ (Convección boyante fuerte)',
    richardson: 'Ri >> 1 (Boyamiento dominante)',
    description: 'En la Tierra, el aire caliente asciende por empuje boyante natural. Esto estira la llama verticalmente en una punta cónica alargada y genera corrientes continuas que aportan oxígeno, produciendo emisión luminosa y una estela ascendente suave.',
  },
  space: {
    id: 'space',
    name: 'Espacio (ISS)',
    nameEn: 'Space (ISS)',
    icon: '🛰️',
    gravity: 0.0,
    gravityLabel: '0.0 g (Microgravedad)',
    o2: 26.5,
    pressureKpa: 101.325,
    pressureLabel: '101.3 kPa (ISS Cabin)',
    flowCms: 0.0,
    shapeName: 'Esfera Difusiva Pura',
    grashof: 'Gr ≈ 0 (Cero boyamiento)',
    richardson: 'Ri ≈ 0 (Régimen difusivo puro)',
    description: 'En microgravedad no existe flotabilidad térmica: el aire caliente no sube ni el frío baja. La llama se expande en una esfera 3D perfecta y translúcida dominada exclusivamente por la difusión molecular de oxígeno.',
  },
  moon: {
    id: 'moon',
    name: 'Luna (Artemis)',
    nameEn: 'Moon (Artemis)',
    icon: '🌕',
    gravity: 0.166,
    gravityLabel: '0.166 g (1/6 g Lunar)',
    o2: 30.0,
    pressureKpa: 70.33,
    pressureLabel: '70.3 kPa (Hábitat Lunar)',
    flowCms: 2.0,
    shapeName: 'Cúpula Achatada Semiesférica',
    grashof: '2.3 × 10³ (Boyamiento débil)',
    richardson: 'Ri ≈ 0.5 (Mixto difusivo-convectivo)',
    description: 'En la Luna (1/6 g), la flotabilidad reducida permite que la difusión molecular compita con el ascenso convectivo suave. La llama adopta una forma abultada de cúpula redondeada con una base ensanchada.',
  },
  mars: {
    id: 'mars',
    name: 'Marte',
    nameEn: 'Mars',
    icon: '🔴',
    gravity: 0.38,
    gravityLabel: '0.38 g (~1/3 g Marciano)',
    o2: 28.0,
    pressureKpa: 56.54,
    pressureLabel: '56.5 kPa (Presurización Marte)',
    flowCms: 4.0,
    shapeName: 'Cono Ancho de Baja Presión',
    grashof: '5.2 × 10³ (Convección moderada)',
    richardson: 'Ri ≈ 1.2 (Convección en baja densidad)',
    description: 'En Marte (~38% g), la combinación de menor gravedad y atmósfera de menor presión produce una llama cónica pero ancha y baja, con un halo suave en la periferia de combustión.',
  },
};

// =========================================================================
// SHADERS GLSL DE VOLUMETRÍA FLUIDA ADITIVA 3D (HIPERREALISTA)
// Recrea con exactitud física y visual la incandescencia, brillo aditivo y
// lenguas de fuego vivas en 360° para Tierra, Espacio, Luna y Marte.
// =========================================================================

const FLAME_PARTICLE_VERTEX_SHADER = `
  attribute float aSize;
  attribute vec3 aColor;
  attribute float aAlpha;

  varying vec3 vColor;
  varying float vAlpha;

  void main() {
    vColor = aColor;
    vAlpha = aAlpha;

    vec4 mvPosition = modelViewMatrix * vec4(position, 1.0);
    // Atenuación física con la distancia para mantener volumen y perspectiva 3D
    gl_PointSize = aSize * (380.0 / -mvPosition.z);
    gl_Position = projectionMatrix * mvPosition;
  }
`;

const FLAME_PARTICLE_FRAGMENT_SHADER = `
  varying vec3 vColor;
  varying float vAlpha;

  void main() {
    vec2 coord = gl_PointCoord - vec2(0.5);
    float distSq = dot(coord, coord);
    if (distSq > 0.25) discard;

    // Campana de Gauss radial de alta pureza e^(-16 * r^2)
    // En el centro del puff la intensidad es 1.0 y decae suavemente hacia el borde
    float intensity = exp(-distSq * 16.0);
    gl_FragColor = vec4(vColor, vAlpha * intensity);
  }
`;

// =========================================================================
// SHADERS GLSL DE LENGUAS DE FUEGO FLUIDAS VIVAS (RIBONES VOLUMÉTRICOS 3D)
// Simula fuego real con vórtices Kelvin-Helmholtz, ruptura turbulenta,
// lenguas desgarradas y transición térmica incandescente.
// =========================================================================

const FLAME_RIBBON_VERTEX_SHADER = `
  uniform float uTime;
  uniform float uGravity;
  uniform float uFlowX;
  varying vec2 vUv;
  varying vec3 vWorldPos;

  void main() {
    vUv = uv;
    vec3 pos = position;

    // Ondulación armónica de la llama según viento y gravedad
    float h = clamp(uv.y, 0.0, 1.0);
    float sway = sin(uTime * 3.8 + h * 3.2) * 0.12 * h * (1.0 + uGravity * 0.8);
    pos.x += sway + uFlowX * pow(h, 1.4) * 0.35;
    pos.z += cos(uTime * 3.2 + h * 2.8) * 0.08 * h * (1.0 + uGravity * 0.6);

    vec4 wp = modelMatrix * vec4(pos, 1.0);
    vWorldPos = wp.xyz;
    gl_Position = projectionMatrix * viewMatrix * wp;
  }
`;

const FLAME_RIBBON_FRAGMENT_SHADER = `
  uniform float uTime;
  uniform float uGravity;
  uniform float uFlowX;
  uniform float uAlpha;
  uniform vec3 uColorCore;
  uniform vec3 uColorMid;
  uniform vec3 uColorEdge;
  uniform vec3 uColorRoot;
  uniform int uIsThermal;

  varying vec2 vUv;
  varying vec3 vWorldPos;

  // Stefan Gustavson Simplex 3D noise
  vec3 mod289(vec3 x) { return x - floor(x * (1.0 / 289.0)) * 289.0; }
  vec4 mod289(vec4 x) { return x - floor(x * (1.0 / 289.0)) * 289.0; }
  vec4 permute(vec4 x) { return mod289(((x*34.0)+1.0)*x); }
  vec4 taylorInvSqrt(vec4 r) { return 1.79284291400159 - 0.85373472095314 * r; }

  float snoise(vec3 v) {
    const vec2 C = vec2(1.0/6.0, 1.0/3.0);
    const vec4 D = vec4(0.0, 0.5, 1.0, 2.0);
    vec3 i  = floor(v + dot(v, C.yyy));
    vec3 x0 = v - i + dot(i, C.xxx);
    vec3 g = step(x0.yzx, x0.xyz);
    vec3 l = 1.0 - g;
    vec3 i1 = min(g.xyz, l.zxy);
    vec3 i2 = max(g.xyz, l.zxy);
    vec3 x1 = x0 - i1 + C.xxx;
    vec3 x2 = x0 - i2 + C.yyy;
    vec3 x3 = x0 - D.yyy;
    i = mod289(i);
    vec4 p = permute(permute(permute(
               i.z + vec4(0.0, i1.z, i2.z, 1.0))
             + i.y + vec4(0.0, i1.y, i2.y, 1.0))
             + i.x + vec4(0.0, i1.x, i2.x, 1.0));
    float n_ = 0.142857142857;
    vec3 ns = n_ * D.wyz - D.xzx;
    vec4 j = p - 49.0 * floor(p * ns.z * ns.z);
    vec4 x_ = floor(j * ns.z);
    vec4 y_ = floor(j - 7.0 * x_);
    vec4 x = x_ *ns.x + ns.yyyy;
    vec4 y = y_ *ns.x + ns.yyyy;
    vec4 h = 1.0 - abs(x) - abs(y);
    vec4 b0 = vec4(x.xy, y.xy);
    vec4 b1 = vec4(x.zw, y.zw);
    vec4 s0 = floor(b0)*2.0 + 1.0;
    vec4 s1 = floor(b1)*2.0 + 1.0;
    vec4 sh = -step(h, vec4(0.0));
    vec4 a0 = b0.xzyw + s0.xzyw*sh.xxyy;
    vec4 a1 = b1.xzyw + s1.xzyw*sh.zzww;
    vec3 p0 = vec3(a0.xy, h.x);
    vec3 p1 = vec3(a0.zw, h.y);
    vec3 p2 = vec3(a1.xy, h.z);
    vec3 p3 = vec3(a1.zw, h.w);
    vec4 norm = taylorInvSqrt(vec4(dot(p0,p0), dot(p1,p1), dot(p2, p2), dot(p3,p3)));
    p0 *= norm.x; p1 *= norm.y; p2 *= norm.z; p3 *= norm.w;
    vec4 m = max(0.6 - vec4(dot(x0,x0), dot(x1,x1), dot(x2,x2), dot(x3,x3)), 0.0);
    m = m * m;
    return 42.0 * dot(m*m, vec4(dot(p0,x0), dot(p1,x1), dot(p2,x2), dot(p3,x3)));
  }

  float flameFbm(vec3 p) {
    float f = 0.52 * snoise(p);
    f += 0.28 * snoise(p * 2.05 + vec3(1.7, 0.4, 2.3));
    f += 0.14 * snoise(p * 4.15 + vec3(3.2, 1.8, 0.7));
    return f;
  }

  vec3 getThermalShaderColor(float t) {
    vec3 c0 = vec3(0.01, 0.02, 0.15);
    vec3 c1 = vec3(0.08, 0.35, 0.95);
    vec3 c2 = vec3(0.0, 0.88, 0.45);
    vec3 c3 = vec3(0.98, 0.85, 0.05);
    vec3 c4 = vec3(1.0, 0.35, 0.02);
    vec3 c5 = vec3(1.0, 1.0, 0.98);
    if (t < 0.2) return mix(c0, c1, t / 0.2);
    if (t < 0.4) return mix(c1, c2, (t - 0.2) / 0.2);
    if (t < 0.6) return mix(c2, c3, (t - 0.4) / 0.2);
    if (t < 0.8) return mix(c3, c4, (t - 0.6) / 0.2);
    return mix(c4, c5, (t - 0.8) / 0.2);
  }

  void main() {
    float h = vUv.y;
    float w = abs(vUv.x - 0.5) * 2.0;

    // Envolvente de llama según gravedad
    float envelope;
    float upwardSpeed;
    if (uGravity >= 0.8) {
      // Tierra: Cono alargado boyante
      envelope = sin(3.14159 * pow(clamp(h, 0.0, 1.0), 0.52)) * (1.0 - 0.72 * pow(h, 1.35));
      upwardSpeed = 4.2;
    } else if (uGravity < 0.08) {
      // Espacio: Esfera difusiva pura
      envelope = sqrt(max(0.0, 1.0 - pow(h * 2.0 - 1.0, 2.0)));
      upwardSpeed = 0.4;
    } else if (uGravity < 0.25) {
      // Luna: Cúpula ancha
      envelope = sin(3.14159 * pow(clamp(h, 0.0, 1.0), 0.42)) * sqrt(max(0.0, 1.0 - pow(h, 2.0))) * 1.35;
      upwardSpeed = 1.3;
    } else {
      // Marte: Cono ancho
      envelope = sin(3.14159 * pow(clamp(h, 0.0, 1.0), 0.48)) * (1.0 - 0.58 * pow(h, 1.25)) * 1.18;
      upwardSpeed = 2.4;
    }

    // Ruido de combustión con ascenso convectivo
    vec3 noiseP = vec3(vUv.x * 3.6 + uFlowX * h * 0.4, h * 2.8 - uTime * upwardSpeed, uTime * 0.35);
    float turb = flameFbm(noiseP);

    // Perfil dinámico de lenguas vivas desgarradas
    float flameMask = envelope - w + turb * 0.48 * (0.15 + h * 0.85);
    if (flameMask < 0.0) discard;

    float T = clamp(flameMask / (envelope * 0.85 + 0.05), 0.0, 1.0);
    T *= (1.0 - smoothstep(0.82, 1.0, h));

    vec3 col;
    if (uIsThermal == 1) {
      col = getThermalShaderColor(T * (1.0 - h * 0.35));
    } else {
      if (h < 0.12 && uGravity > 0.05) {
        col = mix(uColorRoot, uColorCore, h / 0.12);
      } else if (T > 0.62) {
        float k = (T - 0.62) / 0.38;
        col = mix(uColorMid, uColorCore, k);
        col += vec3(0.95, 0.92, 0.85) * pow(k, 1.4) * 0.9;
      } else if (T > 0.26) {
        float k = (T - 0.26) / 0.36;
        col = mix(uColorEdge, uColorMid, k);
      } else {
        float k = T / 0.26;
        col = mix(vec3(0.12, 0.02, 0.01), uColorEdge, k);
      }
    }

    float alpha = smoothstep(0.0, 0.16, flameMask) * uAlpha * (1.0 - h * 0.22);
    gl_FragColor = vec4(col, clamp(alpha, 0.0, 0.96));
  }
`;

// =========================================================================
// SHADERS GLSL DE LLAMA DE MICROGRAVEDAD NASA (PSI-22 E-FIELD / CH4 0.0 g)
// Reproduce fielmente las capturas de la NASA: envoltura esférica azul cian
// luminosa con realce tangencial (limb-brightening) y aura de difusión pura.
// =========================================================================

const SPACE_FLAME_VERTEX_SHADER = `
  uniform float uTime;
  uniform float uFlowX;
  varying vec3 vNormal;
  varying vec3 vViewPosition;
  varying vec3 vWorldPosition;
  varying vec2 vUv;

  void main() {
    vUv = uv;
    vec3 pos = position;

    // Respiración molecular laminar suave en microgravedad (difusión pura 0g)
    float breath = 1.0 + sin(uTime * 1.6 + position.y * 1.1) * 0.012;
    pos *= breath;

    // Desplazamiento laminar muy suave si hay ventilación de cabina
    float h = clamp(pos.y / 2.2, 0.0, 1.0);
    pos.x += uFlowX * pow(h, 1.25) * 0.30;

    vec4 mvPosition = modelViewMatrix * vec4(pos, 1.0);
    vViewPosition = -mvPosition.xyz;
    vNormal = normalize(normalMatrix * normal);
    vWorldPosition = (modelMatrix * vec4(pos, 1.0)).xyz;

    gl_Position = projectionMatrix * mvPosition;
  }
`;

const SPACE_FLAME_FRAGMENT_SHADER = `
  uniform float uTime;
  uniform float uAlpha;
  uniform vec3 uColorRim;    // Cyan eléctrico brillante (#00f0ff)
  uniform vec3 uColorBody;   // Azul cobalto brillante (#0077ff)
  uniform vec3 uColorCore;   // Azul profundo translúcido (#001438)
  uniform vec3 uColorRoot;   // Cyan puro base (#00ffff)
  uniform float uRimPower;   // Factor de curvatura tangencial Fresnel
  uniform int uIsThermal;

  varying vec3 vNormal;
  varying vec3 vViewPosition;
  varying vec3 vWorldPosition;
  varying vec2 vUv;

  void main() {
    vec3 normal = normalize(vNormal);
    vec3 viewDir = normalize(vViewPosition);

    // Efecto de realce perimetral (Limb Brightening) idéntico a PSI-22:
    // Al observar tangencialmente la envoltura esférica de la llama,
    // la densidad óptica integrada a lo largo de la línea de visión es máxima
    float NdotV = abs(dot(normal, viewDir));
    float rim = pow(1.0 - NdotV, uRimPower);

    // Gradiente vertical desde la tobera hasta la cúspide
    float h = clamp(vUv.y, 0.0, 1.0);

    // Mezcla cromática exacta de la quimioluminiscencia CH* de la NASA
    vec3 col = mix(uColorCore, uColorBody, pow(rim, 0.70));
    col = mix(col, uColorRim, pow(rim, 1.35));

    // Refuerzo en la base cerca del quemador (anillo azul límpido de reacción)
    if (h < 0.16) {
      col = mix(uColorRoot, col, h / 0.16);
    }

    // Opacidad: semi-transparente y etérea en el centro para ver a través,
    // con realce tangente luminiscente sin perder la rica tonalidad azul de la NASA
    float alpha = (0.08 + pow(rim, 1.55) * 0.64) * uAlpha;

    // Atenuación suave en la parte inferior para fusionarse con el quemador
    float baseClip = smoothstep(0.0, 0.06, h);
    alpha *= baseClip;

    if (uIsThermal == 1) {
      vec3 therm = mix(vec3(0.04, 0.12, 0.45), vec3(0.15, 0.85, 1.0), rim);
      gl_FragColor = vec4(therm, alpha * 0.9);
    } else {
      gl_FragColor = vec4(col, clamp(alpha, 0.0, 0.94));
    }
  }
`;

const SPACE_AURA_VERTEX_SHADER = `
  uniform float uTime;
  varying vec3 vNormal;
  varying vec3 vViewPosition;

  void main() {
    float breath = 1.0 + sin(uTime * 1.6) * 0.012;
    vec3 pos = position * (1.18 * breath);
    vec4 mvPosition = modelViewMatrix * vec4(pos, 1.0);
    vViewPosition = -mvPosition.xyz;
    vNormal = normalize(normalMatrix * normal);
    gl_Position = projectionMatrix * mvPosition;
  }
`;

const SPACE_AURA_FRAGMENT_SHADER = `
  uniform float uAlpha;
  uniform vec3 uAuraColor; // Cyan suave (#00e5ff)
  varying vec3 vNormal;
  varying vec3 vViewPosition;

  void main() {
    vec3 normal = normalize(vNormal);
    vec3 viewDir = normalize(vViewPosition);

    float NdotV = abs(dot(normal, viewDir));
    // Halo suave exterior con decaimiento exponencial en el vacío del espacio
    float glow = pow(1.0 - NdotV, 3.4);

    gl_FragColor = vec4(uAuraColor, glow * 0.32 * uAlpha);
  }
`;

// Interpolación RGB segura
function mixRGB(a, b, t) {
  const k = Math.max(0, Math.min(1, t));
  return [
    a[0] + (b[0] - a[0]) * k,
    a[1] + (b[1] - a[1]) * k,
    a[2] + (b[2] - a[2]) * k,
  ];
}

// Termografía FLIR de falso color
function getThermalRGB(t) {
  const val = Math.max(0, Math.min(1, t));
  if (val < 0.25) return mixRGB([0.05, 0.05, 0.2], [0.1, 0.35, 0.95], val / 0.25);
  if (val < 0.50) return mixRGB([0.1, 0.35, 0.95], [0.0, 0.85, 0.45], (val - 0.25) / 0.25);
  if (val < 0.75) return mixRGB([0.0, 0.85, 0.45], [0.98, 0.85, 0.05], (val - 0.50) / 0.25);
  return mixRGB([0.98, 0.85, 0.05], [1.0, 1.0, 0.98], (val - 0.75) / 0.25);
}

export default function Flame3DSimulatorView() {
  const { t, lang } = useI18n();
  const { go } = useNavigation();

  // Experimento activo (por defecto Metano con llama azul pura)
  const [activeExp, setActiveExp] = useState(BENCHMARK_EXPERIMENTS[0]);
  const [activeEnv, setActiveEnv] = useState('space');
  const [o2Level, setO2Level] = useState(25.0);
  const [pressureKpa, setPressureKpa] = useState(101.3);
  const [flowVelocity, setFlowVelocity] = useState(0.0);
  const [isExtinguishedManual, setIsExtinguishedManual] = useState(false);
  const [cameraMode, setCameraMode] = useState('orbit'); // 'orbit' | 'front' | 'top' | 'thermal'

  // Línea de tiempo de evolución fluida (0s - 30s)
  const [simTime, setSimTime] = useState(6.0);
  const [isPlaying, setIsPlaying] = useState(true);

  // Aviso de transferencia desde Marie Curie
  const [transferredNotice, setTransferredNotice] = useState(null);

  // Webcam Hand Tracking State
  const [isCameraActive, setIsCameraActive] = useState(false);
  const [cameraStatus, setCameraStatus] = useState('off');
  const [handDetected, setHandDetected] = useState(false);
  const [handGesture, setHandGesture] = useState('Mano abierta (normal)');
  const [cameraError, setCameraError] = useState('');

  // Lista de experimentos de catálogo NASA deduplicados para evitar claves repetidas
  const uniqueCatalogExperiments = useMemo(() => {
    if (!catalogExperiments || !Array.isArray(catalogExperiments)) return [];
    const seen = new Set();
    return catalogExperiments.filter((exp) => {
      const key = exp.id || exp.name;
      if (!key || seen.has(key)) return false;
      seen.add(key);
      return true;
    });
  }, []);

  // Three.js Refs
  const containerRef = useRef(null);
  const sceneRef = useRef(null);
  const rendererRef = useRef(null);
  const cameraRef = useRef(null);
  const flameGroupRef = useRef(null);
  const coreMeshRef = useRef(null);
  const coreMatRef = useRef(null);
  const haloMeshRef = useRef(null);
  const glowLightRef = useRef(null);
  const gasBurnerRef = useRef(null);
  const dropletGroupRef = useRef(null);
  const solidGroupRef = useRef(null);
  const particlesRef = useRef(null);
  const spaceFlameRef = useRef(null);

  // Simulación 3D externa (public/llama3d) incrustada en el recuadro
  const simFrameRef = useRef(null);
  const sendToSim = useCallback((msg) => {
    try {
      simFrameRef.current?.contentWindow?.postMessage(msg, window.location.origin);
    } catch (e) { /* iframe aún no listo */ }
  }, []);

  // Mouse interaction state
  const isDraggingRef = useRef(false);
  const prevMouseRef = useRef({ x: 0, y: 0 });
  const cameraAngleRef = useRef({ theta: 0.5, phi: 0.35, distance: 7.2 });

  // Hand tracking refs
  const videoRef = useRef(null);
  const handLandmarkerRef = useRef(null);
  const animFrameIdRef = useRef(null);

  // =========================================================================
  // CARGA DE EXPERIMENTO DESDE SESSION STORAGE O EVENTO EN VIVO DESDE MARGARET
  // =========================================================================
  useEffect(() => {
    const handleLoadExp = (parsed, source = 'Margaret') => {
      if (parsed && (parsed.name || parsed.id || parsed.title || parsed.fuel)) {
        setActiveExp(parsed);
        if (parsed.o2 != null) setO2Level(parseFloat(parsed.o2));
        if (parsed.pressure_kpa != null) setPressureKpa(parseFloat(parsed.pressure_kpa));
        if (parsed.flow_cm_s != null) setFlowVelocity(parseFloat(parsed.flow_cm_s));
        setIsExtinguishedManual(false);
        setSimTime(6.0);
        setIsPlaying(true);

        setTransferredNotice({
          name: parsed.title || parsed.name || parsed.id,
          fuel: parsed.fuel || 'Combustible NASA',
          source: source,
        });
      }
    };

    try {
      const savedExpJson = sessionStorage.getItem('fg_sim_experiment');
      if (savedExpJson) {
        const parsed = JSON.parse(savedExpJson);
        handleLoadExp(parsed, 'Margaret');
      }
    } catch (e) {
      console.warn('Error leyendo experimento guardado:', e);
    }

    const handleCustomSimEvent = (e) => {
      const expData = e.detail?.experiment || e.detail;
      if (expData) {
        handleLoadExp(expData, e.detail?.source || 'Margaret');
      }
    };

    window.addEventListener('fg:simulate-experiment', handleCustomSimEvent);
    return () => {
      window.removeEventListener('fg:simulate-experiment', handleCustomSimEvent);
    };
  }, []);

  // Seleccionar experimento directamente de la lista
  const handleSelectBenchmark = (benchExp) => {
    setActiveExp(benchExp);
    if (benchExp.o2 != null) setO2Level(benchExp.o2);
    if (benchExp.pressure_kpa != null) setPressureKpa(benchExp.pressure_kpa);
    if (benchExp.flow_cm_s != null) setFlowVelocity(benchExp.flow_cm_s);
    setIsExtinguishedManual(false);
    setSimTime(6.0);
    setIsPlaying(true);
    setTransferredNotice(null);
  };

  // Cambiar ambiente gravitacional
  const handleSelectEnv = (envKey) => {
    setActiveEnv(envKey);
    // Las variables del experimento (o2, flujo, presión) NO se modifican:
    // se mantienen fijadas por el experimento para observar su comportamiento en cada ambiente.
    setIsExtinguishedManual(false);
  };

  // Cálculo físico actual de la simulación
  const currentEnv = ENVIRONMENTS[activeEnv] || ENVIRONMENTS.space;
  const physics = useMemo(() => {
    return calculateFlamePhysics({
      experiment: activeExp,
      environmentKey: activeEnv,
      envGravity: currentEnv.gravity,
      o2Level,
      flowVelocity,
      pressureKpa,
      simTime,
      isExtinguishedManual,
    });
  }, [activeExp, activeEnv, currentEnv.gravity, o2Level, flowVelocity, pressureKpa, simTime, isExtinguishedManual]);

  // Mantener referencias actualizadas para el loop de Three.js (SIN reinicializar canvas)
  const physicsRef = useRef(physics);
  useEffect(() => {
    physicsRef.current = physics;
  }, [physics]);

  const cameraModeRef = useRef(cameraMode);
  useEffect(() => {
    cameraModeRef.current = cameraMode;
  }, [cameraMode]);

  // =========================================================================
  // 1. THREE.JS 3D SCENE (SE MONTA UNA SOLA VEZ PARA ELIMINAR PARPADEOS)
  // =========================================================================
  useEffect(() => {
    const container = containerRef.current;
    if (!container) return;

    const width = container.clientWidth || 800;
    const height = container.clientHeight || 560;

    // SCENE
    const scene = new THREE.Scene();
    sceneRef.current = scene;
    scene.background = new THREE.Color(0x040814);
    scene.fog = new THREE.FogExp2(0x040814, 0.045);

    // CAMERA
    const camera = new THREE.PerspectiveCamera(45, width / height, 0.1, 100);
    cameraRef.current = camera;
    const updateCameraPos = () => {
      const { theta, phi, distance } = cameraAngleRef.current;
      camera.position.x = distance * Math.sin(theta) * Math.cos(phi);
      camera.position.y = distance * Math.sin(phi) + 1.2;
      camera.position.z = distance * Math.cos(theta) * Math.cos(phi);
      camera.lookAt(0, 1.2, 0);
    };
    updateCameraPos();

    // RENDERER
    const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, powerPreference: 'high-performance' });
    renderer.setSize(width, height);
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.shadowMap.enabled = true;
    rendererRef.current = renderer;
    container.innerHTML = '';
    container.appendChild(renderer.domElement);

    // LIGHTS
    const ambientLight = new THREE.AmbientLight(0x1e293b, 1.4);
    scene.add(ambientLight);

    const initPhysics = physicsRef.current;
    const flamePointLight = new THREE.PointLight(initPhysics.colors.glow, initPhysics.luminousIntensity, 14);
    flamePointLight.position.set(0, 1.35, 0);
    scene.add(flamePointLight);
    glowLightRef.current = flamePointLight;

    // BASE Y QUEMADORES
    const burnerGroup = new THREE.Group();

    // Base cilíndrica de cámara espacial
    const baseGeo = new THREE.CylinderGeometry(1.4, 1.6, 0.35, 32);
    const baseMat = new THREE.MeshStandardMaterial({ color: 0x1e293b, metalness: 0.85, roughness: 0.25 });
    const baseMesh = new THREE.Mesh(baseGeo, baseMat);
    baseMesh.position.y = -0.175;
    burnerGroup.add(baseMesh);

    // A) Quemador de gas con rejilla porosa (ACME BRE)
    const gasGroup = new THREE.Group();
    const ringGeo = new THREE.CylinderGeometry(0.7, 0.7, 0.2, 32);
    const ringMat = new THREE.MeshStandardMaterial({ color: 0xb45309, metalness: 0.9, roughness: 0.4 });
    const ringMesh = new THREE.Mesh(ringGeo, ringMat);
    ringMesh.position.y = 0.1;
    gasGroup.add(ringMesh);

    const gridGeo = new THREE.CircleGeometry(0.68, 32);
    const gridMat = new THREE.MeshBasicMaterial({ color: 0x00f0ff, wireframe: true, transparent: true, opacity: 0.4 });
    const gridMesh = new THREE.Mesh(gridGeo, gridMat);
    gridMesh.rotation.x = -Math.PI / 2;
    gridMesh.position.y = 0.21;
    gasGroup.add(gridMesh);
    burnerGroup.add(gasGroup);
    gasBurnerRef.current = gasGroup;

    // B) Quemador de gota suspendida en filamento SiC (FLEX)
    const dropGroup = new THREE.Group();
    const wireGeo = new THREE.CylinderGeometry(0.015, 0.015, 1.2, 16);
    const wireMat = new THREE.MeshStandardMaterial({ color: 0x94a3b8, metalness: 0.9 });
    const wireMesh = new THREE.Mesh(wireGeo, wireMat);
    wireMesh.position.y = 0.6;
    dropGroup.add(wireMesh);

    const dropGeo = new THREE.SphereGeometry(0.18, 24, 24);
    const dropMat = new THREE.MeshPhysicalMaterial({ color: 0x38bdf8, transmission: 0.85, opacity: 0.9, roughness: 0.1 });
    const dropMesh = new THREE.Mesh(dropGeo, dropMat);
    dropMesh.position.y = 1.15;
    dropGroup.add(dropMesh);
    burnerGroup.add(dropGroup);
    dropletGroupRef.current = dropGroup;

    // C) Porta-muestra de material sólido PMMA / Tela (BASS / SAFFIRE)
    const solidGroup = new THREE.Group();
    const rodGeo = new THREE.BoxGeometry(0.12, 1.0, 0.45);
    const rodMat = new THREE.MeshStandardMaterial({ color: 0x334155, roughness: 0.4 });
    const rodMesh = new THREE.Mesh(rodGeo, rodMat);
    rodMesh.position.y = 0.5;
    solidGroup.add(rodMesh);
    burnerGroup.add(solidGroup);
    solidGroupRef.current = solidGroup;

    // Rejilla polar espacial NASA
    const gridHelper = new THREE.PolarGridHelper(5, 10, 8, 32, 0x00e5ff, 0x1e293b);
    gridHelper.position.y = -0.36;
    scene.add(gridHelper);
    scene.add(burnerGroup);

    // =========================================================================
    // CUERPO FLUIDO DE LLAMA VIVA EN 3D (RIBONES CRUZADOS + VOLUMETRÍA ADITIVA)
    // Simula fuego real: lenguas vivas lamiendo el aire, ruptura turbulenta,
    // núcleo incandescente blanco cegador y nula geometría plástica de conos
    // =========================================================================
    const flameGroup = new THREE.Group();
    scene.add(flameGroup);
    flameGroupRef.current = flameGroup;

    // A) 4 RIBONES VERTICALES CRUZADOS EN ESTRELLA (0°, 45°, 90°, 135°)
    // Crean volumen 3D orgánico visible en 360° con vórtices Kelvin-Helmholtz
    const initPalette = initPhysics.rgbPalette || {
      core: [1.0, 0.98, 0.90],
      mid: [1.0, 0.58, 0.08],
      edge: [0.88, 0.18, 0.04],
      root: [0.15, 0.52, 1.0],
      glow: [1.0, 0.48, 0.08],
    };

    const ribbonGroup = new THREE.Group();
    flameGroup.add(ribbonGroup);

    const ribbonGeo = new THREE.PlaneGeometry(1.65, 2.9, 32, 64);
    ribbonGeo.translate(0, 1.45, 0);

    const ribbonMat = new THREE.ShaderMaterial({
      vertexShader: FLAME_RIBBON_VERTEX_SHADER,
      fragmentShader: FLAME_RIBBON_FRAGMENT_SHADER,
      uniforms: {
        uTime: { value: 0 },
        uGravity: { value: initPhysics.envGravity },
        uFlowX: { value: initPhysics.flowShiftX },
        uAlpha: { value: initPhysics.isFinalOut ? 0.0 : 0.88 },
        uColorCore: { value: new THREE.Color(...initPalette.core) },
        uColorMid: { value: new THREE.Color(...initPalette.mid) },
        uColorEdge: { value: new THREE.Color(...initPalette.edge) },
        uColorRoot: { value: new THREE.Color(...initPalette.root) },
        uIsThermal: { value: cameraModeRef.current === 'thermal' ? 1 : 0 },
      },
      transparent: true,
      blending: THREE.AdditiveBlending,
      side: THREE.DoubleSide,
      depthWrite: false,
    });
    coreMatRef.current = ribbonMat;

    // 4 planos cruzados para que se vean lenguas reales desde cualquier perspectiva 360°
    const ribbonPlanes = [];
    for (let i = 0; i < 4; i++) {
      const plane = new THREE.Mesh(ribbonGeo, ribbonMat);
      plane.rotation.y = (i * Math.PI) / 4;
      ribbonGroup.add(plane);
      ribbonPlanes.push(plane);
    }

    // =========================================================================
    // ENVOLTURA ESFÉRICA DE MICROGRAVEDAD NASA PSI-22 (ESPACIO 0.0 g)
    // Cúpula esférica 3D luminosa con realce perimetral (limb-brightening)
    // Idéntica a las capturas de PSI-22 E-Field Flames blue.jpg
    // =========================================================================
    const spaceFlameGroup = new THREE.Group();
    flameGroup.add(spaceFlameGroup);

    // 1. Cúpula principal esférica (idéntica a PSI-22)
    const spaceDomeGeo = new THREE.SphereGeometry(1.08, 64, 48, 0, Math.PI * 2, 0, Math.PI * 0.90);
    spaceDomeGeo.translate(0, 1.08, 0);

    const spaceDomeMat = new THREE.ShaderMaterial({
      vertexShader: SPACE_FLAME_VERTEX_SHADER,
      fragmentShader: SPACE_FLAME_FRAGMENT_SHADER,
      uniforms: {
        uTime: { value: 0 },
        uFlowX: { value: 0 },
        uAlpha: { value: 0.95 },
        uColorRim: { value: new THREE.Color(0.0, 0.96, 1.0) },
        uColorBody: { value: new THREE.Color(0.0, 0.48, 1.0) },
        uColorCore: { value: new THREE.Color(0.01, 0.08, 0.28) },
        uColorRoot: { value: new THREE.Color(0.0, 1.0, 1.0) },
        uRimPower: { value: 1.85 },
        uIsThermal: { value: 0 },
      },
      transparent: true,
      blending: THREE.AdditiveBlending,
      side: THREE.FrontSide,
      depthWrite: false,
    });

    const spaceDomeMesh = new THREE.Mesh(spaceDomeGeo, spaceDomeMat);
    spaceFlameGroup.add(spaceDomeMesh);

    // 2. Halo de resplandor exterior suave (Aura atmosférica en el vacío de espacio)
    const spaceAuraGeo = new THREE.SphereGeometry(1.22, 48, 36, 0, Math.PI * 2, 0, Math.PI * 0.90);
    spaceAuraGeo.translate(0, 1.08, 0);

    const spaceAuraMat = new THREE.ShaderMaterial({
      vertexShader: SPACE_AURA_VERTEX_SHADER,
      fragmentShader: SPACE_AURA_FRAGMENT_SHADER,
      uniforms: {
        uTime: { value: 0 },
        uAlpha: { value: 0.9 },
        uAuraColor: { value: new THREE.Color(0.0, 0.85, 1.0) },
      },
      transparent: true,
      blending: THREE.AdditiveBlending,
      side: THREE.BackSide,
      depthWrite: false,
    });

    const spaceAuraMesh = new THREE.Mesh(spaceAuraGeo, spaceAuraMat);
    spaceFlameGroup.add(spaceAuraMesh);

    // 3. Anillo de reacción en la tobera
    const spaceRingGeo = new THREE.RingGeometry(0.18, 0.72, 32);
    spaceRingGeo.rotateX(-Math.PI / 2);
    spaceRingGeo.translate(0, 0.22, 0);
    const spaceRingMat = new THREE.MeshBasicMaterial({
      color: 0x00f0ff,
      transparent: true,
      opacity: 0.55,
      blending: THREE.AdditiveBlending,
      side: THREE.FrontSide,
      depthWrite: false,
    });
    const spaceRingMesh = new THREE.Mesh(spaceRingGeo, spaceRingMat);
    spaceFlameGroup.add(spaceRingMesh);

    spaceFlameRef.current = {
      group: spaceFlameGroup,
      domeMesh: spaceDomeMesh,
      domeMat: spaceDomeMat,
      auraMesh: spaceAuraMesh,
      auraMat: spaceAuraMat,
      ringMesh: spaceRingMesh,
    };

    const isInitSpace = initPhysics.envGravity < 0.08 || initPhysics.environmentKey === 'space';
    spaceFlameGroup.visible = isInitSpace;
    ribbonGroup.visible = !isInitSpace;

    coreMeshRef.current = {
      group: ribbonGroup,
      planes: ribbonPlanes,
    };

    // B) SISTEMA DE FLUIDO VOLUMÉTRICO ADITIVO (850 partículas Gaussianas 3D)
    const PARTICLE_COUNT = 850;
    const particlePositions = new Float32Array(PARTICLE_COUNT * 3);
    const particleSizes = new Float32Array(PARTICLE_COUNT);
    const particleColors = new Float32Array(PARTICLE_COUNT * 3);
    const particleAlphas = new Float32Array(PARTICLE_COUNT);

    const particleStates = [];
    for (let i = 0; i < PARTICLE_COUNT; i++) {
      let type;
      if (i < 300) type = 'core';        // 300 partículas de núcleo incandescente blanco cegador
      else if (i < 740) type = 'mantle';  // 440 partículas de cuerpo y lenguas vivas de fuego
      else if (i < 795) type = 'root';    // 55 partículas de collar de reacción en la base
      else type = 'ember';                // 55 chispas y brasas que ascienden

      particleStates.push({
        type,
        x: 0,
        y: 0.1 + Math.random() * 0.4,
        z: 0,
        vx: 0,
        vy: 1.0 + Math.random() * 1.5,
        vz: 0,
        life: Math.random(), // Vida desfasada para flujo continuo y suave
        decay: type === 'ember' ? (0.35 + Math.random() * 0.45) : (0.65 + Math.random() * 0.85),
        baseSize: type === 'core' ? (0.62 + Math.random() * 0.38) :
                  type === 'mantle' ? (0.52 + Math.random() * 0.42) :
                  type === 'root' ? (0.38 + Math.random() * 0.22) : (0.08 + Math.random() * 0.05),
        phase: Math.random() * Math.PI * 2,
      });
    }

    const flamePointsGeo = new THREE.BufferGeometry();
    flamePointsGeo.setAttribute('position', new THREE.BufferAttribute(particlePositions, 3));
    flamePointsGeo.setAttribute('aSize', new THREE.BufferAttribute(particleSizes, 1));
    flamePointsGeo.setAttribute('aColor', new THREE.BufferAttribute(particleColors, 3));
    flamePointsGeo.setAttribute('aAlpha', new THREE.BufferAttribute(particleAlphas, 1));

    const flamePointsMat = new THREE.ShaderMaterial({
      vertexShader: FLAME_PARTICLE_VERTEX_SHADER,
      fragmentShader: FLAME_PARTICLE_FRAGMENT_SHADER,
      transparent: true,
      blending: THREE.AdditiveBlending,
      depthWrite: false,
    });

    const flameParticleSystem = new THREE.Points(flamePointsGeo, flamePointsMat);
    flameGroup.add(flameParticleSystem);

    particlesRef.current = {
      system: flameParticleSystem,
      geo: flamePointsGeo,
      states: particleStates,
      positions: particlePositions,
      sizes: particleSizes,
      colors: particleColors,
      alphas: particleAlphas,
      count: PARTICLE_COUNT,
    };

    // C) Halo Atmosférico y Corona Difusa
    const haloGeo = new THREE.SphereGeometry(1.65, 32, 32);
    const haloMat = new THREE.MeshBasicMaterial({
      color: initPhysics.colors.glow,
      transparent: true,
      opacity: 0.18,
      blending: THREE.AdditiveBlending,
      side: THREE.BackSide,
      depthWrite: false,
    });
    const haloMesh = new THREE.Mesh(haloGeo, haloMat);
    haloMesh.position.y = 1.15;
    flameGroup.add(haloMesh);
    haloMeshRef.current = haloMesh;

    // Helper para reinicializar partículas según ambiente
    const respawnPuff = (pt, p, g) => {
      if (p.isFinalOut) {
        pt.life = 0;
        return;
      }
      pt.life = 1.0;
      pt.decay = pt.type === 'ember' ? (0.35 + Math.random() * 0.45) : (0.65 + Math.random() * 0.75);

      const scaleXZ = p.scale.x;
      const scaleY = p.scale.y;

      if (g >= 0.85) {
        // -------------------------------------------------------------
        // 1. TIERRA (1.0 g): Convección boyante fuerte y estiramiento cónico
        // -------------------------------------------------------------
        const angle = Math.random() * Math.PI * 2;
        if (pt.type === 'core') {
          const r = Math.sqrt(Math.random()) * 0.16 * scaleXZ;
          pt.x = Math.cos(angle) * r;
          pt.z = Math.sin(angle) * r;
          pt.y = 0.14 + Math.random() * 0.22;
          pt.vy = (2.4 + Math.random() * 0.9) * (scaleY / 2.5);
          pt.vx = (Math.random() - 0.5) * 0.2;
          pt.vz = (Math.random() - 0.5) * 0.2;
        } else if (pt.type === 'mantle') {
          const r = Math.sqrt(Math.random()) * 0.34 * scaleXZ;
          pt.x = Math.cos(angle) * r;
          pt.z = Math.sin(angle) * r;
          pt.y = 0.18 + Math.random() * 0.35;
          pt.vy = (2.0 + Math.random() * 0.9) * (scaleY / 2.5);
          pt.vx = (Math.random() - 0.5) * 0.4;
          pt.vz = (Math.random() - 0.5) * 0.4;
        } else if (pt.type === 'root') {
          const r = (0.16 + Math.random() * 0.14) * scaleXZ;
          pt.x = Math.cos(angle) * r;
          pt.z = Math.sin(angle) * r;
          pt.y = 0.08 + Math.random() * 0.12;
          pt.vy = 0.65 + Math.random() * 0.4;
          pt.vx = (Math.random() - 0.5) * 0.15;
          pt.vz = (Math.random() - 0.5) * 0.15;
        } else {
          // Embers / chispas
          const r = Math.sqrt(Math.random()) * 0.25 * scaleXZ;
          pt.x = Math.cos(angle) * r;
          pt.z = Math.sin(angle) * r;
          pt.y = 0.8 + Math.random() * 1.1;
          pt.vy = (2.7 + Math.random() * 1.6) * (scaleY / 2.5);
          pt.vx = (Math.random() - 0.5) * 0.6;
          pt.vz = (Math.random() - 0.5) * 0.6;
        }
      } else if (g < 0.08) {
        // -------------------------------------------------------------
        // 2. ESPACIO (0.0 g): Microgravedad difusiva pura -> Esfera 3D
        // -------------------------------------------------------------
        const theta = Math.random() * Math.PI * 2;
        const phi = Math.acos(2 * Math.random() - 1);
        const radSpeed = 0.20 + Math.random() * 0.18;
        const startR = 0.14 + Math.random() * 0.25;

        pt.x = startR * Math.sin(phi) * Math.cos(theta) * scaleXZ;
        pt.y = 1.15 + startR * Math.cos(phi) * scaleY * 0.85;
        pt.z = startR * Math.sin(phi) * Math.sin(theta) * scaleXZ;

        pt.vx = radSpeed * Math.sin(phi) * Math.cos(theta);
        pt.vy = radSpeed * Math.cos(phi);
        pt.vz = radSpeed * Math.sin(phi) * Math.sin(theta);
      } else if (g < 0.25) {
        // -------------------------------------------------------------
        // 3. LUNA (0.166 g): Cúpula achatada y ancha
        // -------------------------------------------------------------
        const angle = Math.random() * Math.PI * 2;
        const r = Math.sqrt(Math.random()) * 0.46 * scaleXZ;
        pt.x = Math.cos(angle) * r;
        pt.z = Math.sin(angle) * r;
        pt.y = 0.12 + Math.random() * 0.2;
        pt.vy = (0.60 + Math.random() * 0.35) * (scaleY / 1.8);
        pt.vx = (Math.random() - 0.5) * 0.35;
        pt.vz = (Math.random() - 0.5) * 0.35;
      } else {
        // -------------------------------------------------------------
        // 4. MARTE (0.38 g): Cono ancho de baja presión
        // -------------------------------------------------------------
        const angle = Math.random() * Math.PI * 2;
        const r = Math.sqrt(Math.random()) * 0.40 * scaleXZ;
        pt.x = Math.cos(angle) * r;
        pt.z = Math.sin(angle) * r;
        pt.y = 0.15 + Math.random() * 0.25;
        pt.vy = (1.25 + Math.random() * 0.5) * (scaleY / 2.2);
        pt.vx = (Math.random() - 0.5) * 0.4;
        pt.vz = (Math.random() - 0.5) * 0.4;
      }
    };

    // =========================================================================
    // LOOP DE ANIMACIÓN THREE.JS ORGÁNICO Y FLUIDO (SIN PARPADEO BRUSCO)
    // =========================================================================
    let lastTime = performance.now();
    const startTime = performance.now();

    const animate = () => {
      animFrameIdRef.current = requestAnimationFrame(animate);

      const now = performance.now();
      const delta = Math.min(0.04, (now - lastTime) / 1000);
      lastTime = now;
      const time = (now - startTime) / 1000;
      const p = physicsRef.current;
      if (!p) return;

      const g = p.envGravity;
      const palette = p.rgbPalette || {
        core: [1.0, 0.98, 0.90],
        mid: [1.0, 0.58, 0.08],
        edge: [0.88, 0.18, 0.04],
        root: [0.15, 0.52, 1.0],
        glow: [1.0, 0.48, 0.08],
      };

      const isThermal = cameraModeRef.current === 'thermal';
      const extinction = p.isFinalOut ? 0.0 : 1.0;
      const isSpace = g < 0.08 || p.environmentKey === 'space';
      const isMoon = !isSpace && g >= 0.08 && g < 0.25;
      const isMars = !isSpace && g >= 0.25 && g < 0.65;
      const isEarth = !isSpace && g >= 0.65;

      // 1. ACTUALIZAR RIBONES DE FUEGO VIVO SEGÚN EL AMBIENTE GRAVITACIONAL
      if (coreMeshRef.current && coreMatRef.current) {
        const u = coreMatRef.current.uniforms;
        u.uTime.value = time;
        u.uGravity.value = THREE.MathUtils.lerp(u.uGravity.value, g, delta * 3.5);
        u.uFlowX.value = THREE.MathUtils.lerp(u.uFlowX.value, p.flowShiftX, delta * 3.0);
        u.uAlpha.value = THREE.MathUtils.lerp(u.uAlpha.value, p.isFinalOut ? 0.0 : 0.88, delta * 4.0);
        u.uIsThermal.value = isThermal ? 1 : 0;

        if (!isThermal) {
          u.uColorCore.value.lerp(new THREE.Color(...palette.core), delta * 4.0);
          u.uColorMid.value.lerp(new THREE.Color(...palette.mid), delta * 4.0);
          u.uColorEdge.value.lerp(new THREE.Color(...palette.edge), delta * 4.0);
          u.uColorRoot.value.lerp(new THREE.Color(...palette.root), delta * 4.0);
        }

        const ribbon = coreMeshRef.current;
        const sf = spaceFlameRef.current;

        if (isSpace) {
          // EN ESPACIO: Ocultar los 4 planos de lenguas de fuego convectivas
          if (ribbon && ribbon.group) ribbon.group.visible = false;

          // Mostrar la Esfera / Cúpula Azul de Microgravedad NASA PSI-22
          if (sf) {
            sf.group.visible = !p.isFinalOut;
            sf.domeMat.uniforms.uTime.value = time;
            sf.domeMat.uniforms.uFlowX.value = p.flowShiftX;

            // Escala dinámica y proporcional al tamaño real de la llama
            // Si la llama va disminuyendo (por menor O2, baja presión o extinción), la capa azul disminuye en tamaño
            const rawScale = p.scale.x * 0.95;
            const targetSpaceScale = p.isFinalOut ? 0.001 : Math.max(0.12, rawScale);
            sf.currentScale = THREE.MathUtils.lerp(
              sf.currentScale ?? targetSpaceScale,
              targetSpaceScale,
              delta * 3.8
            );
            sf.group.scale.set(sf.currentScale, sf.currentScale, sf.currentScale);

            // Factor de tamaño para que al disminuir la llama, la opacidad de la capa azul también disminuya suavemente
            const sizeFactor = THREE.MathUtils.clamp(sf.currentScale / 1.5, 0.18, 1.0);
            const targetAlpha = p.isFinalOut ? 0.0 : 0.88 * sizeFactor;
            sf.domeMat.uniforms.uAlpha.value = THREE.MathUtils.lerp(
              sf.domeMat.uniforms.uAlpha.value,
              targetAlpha,
              delta * 4.0
            );
            sf.domeMat.uniforms.uIsThermal.value = isThermal ? 1 : 0;

            sf.auraMat.uniforms.uTime.value = time;
            sf.auraMat.uniforms.uAlpha.value = sf.domeMat.uniforms.uAlpha.value * 0.65;

            // Ajuste cromático según combustible: si es FLEX Heptano fría -> violeta, si no -> cyan puro NASA PSI-22
            const isColdHeptane = p.fuelProfileKey === 'heptane';
            if (isColdHeptane) {
              sf.domeMat.uniforms.uColorRim.value.set(0.7, 0.5, 1.0);
              sf.domeMat.uniforms.uColorBody.value.set(0.38, 0.2, 0.9);
              sf.auraMat.uniforms.uAuraColor.value.set(0.55, 0.35, 1.0);
            } else {
              sf.domeMat.uniforms.uColorRim.value.set(0.0, 0.96, 1.0);
              sf.domeMat.uniforms.uColorBody.value.set(0.0, 0.48, 1.0);
              sf.auraMat.uniforms.uAuraColor.value.set(0.0, 0.85, 1.0);
            }
          }

          // Resplandor de luz ambiental cyan eléctrico NASA (idéntico a la foto)
          if (glowLightRef.current) {
            glowLightRef.current.color.set(0x00f0ff);
            glowLightRef.current.intensity = p.isFinalOut ? 0 : 3.2;
          }
        } else {
          // FUERA DEL ESPACIO (Tierra, Luna, Marte)
          if (sf) sf.group.visible = false;
          if (ribbon && ribbon.group) {
            ribbon.group.visible = !p.isFinalOut;
            if (isMoon) {
              ribbon.group.scale.set(p.scale.x * 1.35, p.scale.y * 0.70, p.scale.x * 1.35);
              ribbon.group.position.y = 0.1;
            } else if (isMars) {
              ribbon.group.scale.set(p.scale.x * 1.15, p.scale.y * 0.82, p.scale.x * 1.15);
              ribbon.group.position.y = 0.1;
            } else {
              // Tierra: Cono alto alargado boyante con lenguas de fuego
              ribbon.group.scale.set(p.scale.x * 0.92, p.scale.y * 1.05, p.scale.x * 0.92);
              ribbon.group.position.y = 0.1;
            }
          }
          if (glowLightRef.current) {
            glowLightRef.current.color.set(0xff7a14);
            glowLightRef.current.intensity = p.isFinalOut ? 0 : 3.4;
          }
        }
      }

      // 2. ACTUALIZAR LAS 520 PARTÍCULAS VOLUMÉTRICAS EN 3D
      if (particlesRef.current) {
        const ptObj = particlesRef.current;
        const states = ptObj.states;
        const pos = ptObj.positions;
        const sz = ptObj.sizes;
        const colArr = ptObj.colors;
        const alp = ptObj.alphas;

        for (let i = 0; i < ptObj.count; i++) {
          const pt = states[i];
          pt.life -= pt.decay * delta;

          if (pt.life <= 0) {
            respawnPuff(pt, p, g);
          }

          // A) Movimiento físico en 3D
          if (g >= 0.08) {
            // Convección vertical
            pt.y += pt.vy * delta;

            // Atracción hacia el eje central para formar la punta cónica boyante
            const hNorm = Math.min(1.0, Math.max(0.0, pt.y / (p.scale.y * 1.6 + 0.1)));
            const centripetal = (g >= 0.8 ? 1.6 : 0.9) * delta;
            pt.x += (0 - pt.x) * centripetal;
            pt.z += (0 - pt.z) * centripetal;

            // Ondulación fluida sinusoidal 3D (lenguas vivas que lamen el aire)
            const swayAmp = (g >= 0.8 ? 0.18 : 0.10) * hNorm;
            const swayX = Math.sin(time * 3.8 + pt.y * 2.8 + pt.phase) * swayAmp;
            const swayZ = Math.cos(time * 3.2 + pt.y * 2.4 + pt.phase) * swayAmp;
            pt.x += swayX * delta * 4.2;
            pt.z += swayZ * delta * 4.2;

            // Viento / Ventilación
            pt.x += p.flowShiftX * Math.pow(hNorm, 1.3) * 0.8 * delta;
          } else {
            // Espacio (0.0 g): Difusión esférica pura
            const dist = Math.hypot(pt.x, pt.y - 1.15, pt.z);
            const maxR = 0.88 * p.scale.x;
            if (dist < maxR) {
              pt.x += pt.vx * delta;
              pt.y += pt.vy * delta;
              pt.z += pt.vz * delta;
            } else {
              // Corteza de reacción: pulsación suave
              const breath = 1.0 + Math.sin(time * 2.2 + pt.phase) * 0.012;
              pt.x *= breath;
              pt.z *= breath;
            }
            pt.x += p.flowShiftX * 0.25 * delta;
          }

          // B) Colorimetría e Incandescencia
          let col = [1, 1, 1];
          let alpha = 0.0;
          let size = pt.baseSize;

          const l = Math.max(0.0, Math.min(1.0, pt.life));

          if (isThermal) {
            const tVal = l * (1.0 - Math.min(1.0, pt.y / 3.0) * 0.5);
            col = getThermalRGB(tVal);
            alpha = Math.sin(l * Math.PI) * 0.45 * extinction;
          } else if (isSpace) {
            // Microgravedad pura (NASA PSI-22): Quimioluminiscencia cian eléctrica y halo azul etéreo
            if (pt.type === 'root') {
              col = [0.0, 0.95, 1.0];
              alpha = Math.min(1.0, l * 2.0) * 0.45 * extinction;
              size = pt.baseSize * 0.9;
            } else if (pt.type === 'core') {
              col = [0.08, 0.42, 0.92];
              alpha = Math.sin(l * Math.PI) * 0.22 * extinction;
              size = pt.baseSize * 1.1;
            } else if (pt.type === 'mantle') {
              const k = Math.min(1.0, Math.max(0.0, l));
              col = mixRGB([0.0, 0.88, 1.0], [0.02, 0.2, 0.7], 1.0 - k);
              alpha = Math.sin(k * Math.PI) * 0.26 * extinction;
              size = pt.baseSize * 1.0;
            } else {
              // Sin chispas incandescentes de hollín en microgravedad (NASA PSI-22)
              col = [0.15, 0.72, 1.0];
              alpha = l * 0.22 * extinction;
              size = pt.baseSize * 0.75;
            }
          } else {
            if (pt.type === 'core') {
              // Núcleo incandescente cegador: satura additivamente a blanco/amarillo puro
              col = palette.core;
              alpha = Math.min(1.0, l * 2.2) * 0.52 * extinction;
              size = pt.baseSize * (0.85 + 0.35 * Math.sin(l * Math.PI));
            } else if (pt.type === 'root') {
              // Raíz de reacción radical (azul eléctrico en hidrocarburos)
              col = palette.root;
              alpha = Math.min(1.0, l * 2.2) * 0.44 * extinction;
              size = pt.baseSize * 0.9;
            } else if (pt.type === 'mantle') {
              // Manto y lenguas de fuego: Core -> Mid -> Edge
              if (l > 0.55) {
                const k = (1.0 - l) / 0.45;
                col = mixRGB(palette.core, palette.mid, k);
              } else {
                const k = (0.55 - l) / 0.55;
                col = mixRGB(palette.mid, palette.edge, k);
              }
              alpha = Math.sin(l * Math.PI) * 0.38 * extinction;
              size = pt.baseSize * (1.0 - 0.25 * (1.0 - l));
            } else {
              // Chispas y brasas
              col = mixRGB([1.0, 0.95, 0.6], [0.9, 0.15, 0.02], 1.0 - l);
              alpha = l * 0.85 * extinction;
              size = pt.baseSize;
            }
          }

          // Guardar en buffers de GPU
          pos[i * 3 + 0] = pt.x;
          pos[i * 3 + 1] = pt.y;
          pos[i * 3 + 2] = pt.z;

          sz[i] = size;

          colArr[i * 3 + 0] = col[0];
          colArr[i * 3 + 1] = col[1];
          colArr[i * 3 + 2] = col[2];

          alp[i] = alpha;
        }

        ptObj.geo.attributes.position.needsUpdate = true;
        ptObj.geo.attributes.aSize.needsUpdate = true;
        ptObj.geo.attributes.aColor.needsUpdate = true;
        ptObj.geo.attributes.aAlpha.needsUpdate = true;
      }

      // 3. Respiración sutil y fluida del grupo (NO tembloroso)
      if (flameGroupRef.current) {
        const breath = Math.sin(time * 2.0) * 0.015;
        flameGroupRef.current.scale.set(1 + breath * 0.4, 1 + breath, 1 + breath * 0.4);

        // Suave rotación en modo órbita si no se arrastra
        if (!isDraggingRef.current && cameraModeRef.current === 'orbit') {
          flameGroupRef.current.rotation.y = time * 0.08;
        }
      }

      // 4. Actualizar halo difuso
      if (haloMeshRef.current && haloMeshRef.current.material) {
        haloMeshRef.current.material.color.lerp(new THREE.Color(...palette.glow), delta * 3.5);
        haloMeshRef.current.material.opacity = p.isFinalOut ? 0.01 : 0.16 + Math.sin(time * 2.0) * 0.03;
        haloMeshRef.current.position.y = g < 0.08 ? 1.15 : 0.9 * p.scale.y * 0.5 + 0.3;
      }

      // 5. Luz puntual dinámica
      if (glowLightRef.current) {
        glowLightRef.current.color.lerp(new THREE.Color(...palette.glow), delta * 3.5);
        glowLightRef.current.intensity = THREE.MathUtils.lerp(
          glowLightRef.current.intensity,
          p.isFinalOut ? 0.0 : p.luminousIntensity + Math.sin(time * 2.8) * 0.15,
          delta * 3.5
        );
        glowLightRef.current.position.y = g < 0.08 ? 1.15 : 0.8 * p.scale.y * 0.5 + 0.3;
      }

      // 6. Visibilidad de quemadores según combustible
      const isSolid = p.profile.category.includes('Sólido') || p.profile.category.includes('Tejido');
      const isDroplet = p.profile.category.includes('Gota') || p.profile.category.includes('Líquid');
      if (gasBurnerRef.current) gasBurnerRef.current.visible = !isDroplet && !isSolid;
      if (dropletGroupRef.current) dropletGroupRef.current.visible = isDroplet;
      if (solidGroupRef.current) solidGroupRef.current.visible = isSolid;

      renderer.render(scene, camera);
    };

    animate();

    const handleResize = () => {
      if (!container || !renderer || !camera) return;
      const w = container.clientWidth;
      const h = container.clientHeight;
      camera.aspect = w / h;
      camera.updateProjectionMatrix();
      renderer.setSize(w, h);
    };
    window.addEventListener('resize', handleResize);

    return () => {
      window.removeEventListener('resize', handleResize);
      if (animFrameIdRef.current) cancelAnimationFrame(animFrameIdRef.current);
      if (renderer) renderer.dispose();
      if (container) container.innerHTML = '';
    };
  }, []);

  // Sincroniza el recuadro 3D (iframe) con los controles de FireGuard (solo cuando cambian parámetros clave)
  const syncSim = useCallback(() => {
    sendToSim({ fgSim: 'world', value: activeEnv });
    sendToSim({ fgSim: 'view', value: cameraMode });
    sendToSim({ fgSim: 'pause', value: !isPlaying });
    sendToSim({
      fgSim: 'flame',
      fuel: activeExp?.fuel,
      fuelProfileKey: physics.fuelProfileKey,
      colors: physics.colors,
      rgbPalette: physics.rgbPalette,
      scaleX: physics.scale.x / (physics.timeFactor || 1),
      scaleY: physics.scale.y / (physics.timeFactor || 1),
      scaleZ: physics.scale.z / (physics.timeFactor || 1),
      o2: o2Level,
      flow: flowVelocity,
      pressure: pressureKpa,
      luminousIntensity: physics.luminousIntensity,
      sootAlpha: physics.sootAlpha,
      isFinalOut: isExtinguishedManual || physics.isFinalOut,
      flameColorHex: physics.profile.flameColorHex,
    });
  }, [sendToSim, activeEnv, cameraMode, isPlaying, activeExp?.fuel, physics.fuelProfileKey, physics.profile.flameColorHex, o2Level, flowVelocity, pressureKpa, isExtinguishedManual]);

  // Sincronizaciones selectivas para evitar spam de mensajes y parones durante la reproducción
  useEffect(() => {
    sendToSim({ fgSim: 'world', value: activeEnv });
  }, [activeEnv, sendToSim]);

  useEffect(() => {
    sendToSim({ fgSim: 'view', value: cameraMode });
  }, [cameraMode, sendToSim]);

  useEffect(() => {
    sendToSim({ fgSim: 'pause', value: !isPlaying });
  }, [isPlaying, sendToSim]);

  useEffect(() => {
    sendToSim({
      fgSim: 'flame',
      fuel: activeExp?.fuel,
      fuelProfileKey: physics.fuelProfileKey,
      colors: physics.colors,
      rgbPalette: physics.rgbPalette,
      scaleX: physics.scale.x / (physics.timeFactor || 1),
      scaleY: physics.scale.y / (physics.timeFactor || 1),
      scaleZ: physics.scale.z / (physics.timeFactor || 1),
      o2: o2Level,
      flow: flowVelocity,
      pressure: pressureKpa,
      luminousIntensity: physics.luminousIntensity,
      sootAlpha: physics.sootAlpha,
      isFinalOut: isExtinguishedManual || physics.isFinalOut,
      flameColorHex: physics.profile.flameColorHex,
    });
  }, [sendToSim, activeExp?.fuel, physics.fuelProfileKey, physics.profile.flameColorHex, activeEnv, o2Level, flowVelocity, pressureKpa, isExtinguishedManual]);

  useEffect(() => {
    const onMsg = (e) => {
      if (e.origin === window.location.origin && e.data?.fgSim === 'ready') syncSim();
    };
    window.addEventListener('message', onMsg);
    return () => window.removeEventListener('message', onMsg);
  }, [syncSim]);

  // Actualizador de tiempo continuo de la simulación
  useEffect(() => {
    if (!isPlaying) return;
    const interval = setInterval(() => {
      setSimTime((prev) => {
        if (prev >= 30.0) return 0.0;
        return +(prev + 0.2).toFixed(1);
      });
    }, 200);
    return () => clearInterval(interval);
  }, [isPlaying]);

  // =========================================================================
  // 2. CONTROLES DE MOUSE / CÁMARA ORBITAL
  // =========================================================================
  const handleMouseDown = (e) => {
    isDraggingRef.current = true;
    prevMouseRef.current = { x: e.clientX, y: e.clientY };
  };

  const handleMouseMove = (e) => {
    if (!isDraggingRef.current || !cameraRef.current) return;
    const deltaX = e.clientX - prevMouseRef.current.x;
    const deltaY = e.clientY - prevMouseRef.current.y;
    prevMouseRef.current = { x: e.clientX, y: e.clientY };

    cameraAngleRef.current.theta -= deltaX * 0.008;
    cameraAngleRef.current.phi = Math.max(-0.35, Math.min(1.2, cameraAngleRef.current.phi + deltaY * 0.008));

    const { theta, phi, distance } = cameraAngleRef.current;
    cameraRef.current.position.x = distance * Math.sin(theta) * Math.cos(phi);
    cameraRef.current.position.y = distance * Math.sin(phi) + 1.2;
    cameraRef.current.position.z = distance * Math.cos(theta) * Math.cos(phi);
    cameraRef.current.lookAt(0, 1.2, 0);
  };

  const handleMouseUp = () => {
    isDraggingRef.current = false;
  };

  const handleWheel = (e) => {
    e.preventDefault();
    if (!cameraRef.current) return;
    cameraAngleRef.current.distance = Math.max(3.0, Math.min(15.0, cameraAngleRef.current.distance + e.deltaY * 0.008));
    const { theta, phi, distance } = cameraAngleRef.current;
    cameraRef.current.position.x = distance * Math.sin(theta) * Math.cos(phi);
    cameraRef.current.position.y = distance * Math.sin(phi) + 1.2;
    cameraRef.current.position.z = distance * Math.cos(theta) * Math.cos(phi);
    cameraRef.current.lookAt(0, 1.2, 0);
  };

  const setCameraPreset = (preset) => {
    setCameraMode(preset);
    if (!cameraRef.current) return;
    if (preset === 'front') {
      cameraAngleRef.current = { theta: 0, phi: 0.1, distance: 7.0 };
    } else if (preset === 'top') {
      cameraAngleRef.current = { theta: 0, phi: 1.45, distance: 6.5 };
    } else if (preset === 'orbit') {
      cameraAngleRef.current = { theta: 0.6, phi: 0.35, distance: 7.2 };
    }
    const { theta, phi, distance } = cameraAngleRef.current;
    cameraRef.current.position.x = distance * Math.sin(theta) * Math.cos(phi);
    cameraRef.current.position.y = distance * Math.sin(phi) + 1.2;
    cameraRef.current.position.z = distance * Math.cos(theta) * Math.cos(phi);
    cameraRef.current.lookAt(0, 1.2, 0);
  };

  // =========================================================================
  // 3. CONTROL POR WEBCAM / GESTOS DE FUEGO (PODERES DE FUEGO)
  // =========================================================================
  const handleToggleCamera = useCallback(() => {
    sendToSim({ fgSim: 'hand' });
  }, [sendToSim]);

  useEffect(() => {
    const handleSimMsg = (e) => {
      const d = e.data;
      if (!d || !d.fgSim) return;
      if (d.fgSim === 'handActive') {
        setIsCameraActive(!!d.active);
        setCameraStatus(d.active ? 'active' : 'off');
        if (!d.active) {
          setHandDetected(false);
          setHandGesture('Cámara inactiva');
        }
      } else if (d.fgSim === 'handInfo') {
        setHandDetected(!!d.detected);
        if (d.gesture) setHandGesture(d.gesture);
      }
    };
    window.addEventListener('message', handleSimMsg);
    return () => window.removeEventListener('message', handleSimMsg);
  }, []);

  return (
    <main
      className="view on z"
      id="simulator-3d"
      style={{
        paddingLeft: '32px',
        paddingRight: '32px',
        paddingTop: '20px',
        paddingBottom: '60px',
        width: '100%',
        boxSizing: 'border-box',
        color: '#f8fafc',
        fontFamily: "'Plus Jakarta Sans', system-ui, -apple-system, sans-serif",
      }}
    >
      {/* NOTIFICACIÓN DE EXPERIMENTO TRANSFERIDO DESDE MARIE CURIE */}
      {transferredNotice && (
        <div
          style={{
            marginBottom: '16px',
            padding: '12px 18px',
            background: 'linear-gradient(90deg, rgba(0, 240, 255, 0.15) 0%, rgba(2, 132, 199, 0.25) 100%)',
            border: '1px solid #00f0ff',
            borderRadius: '12px',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            gap: '12px',
            boxShadow: '0 4px 20px rgba(0, 240, 255, 0.2)',
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
            <span style={{ fontSize: '24px' }}>🚀</span>
            <div>
              <b style={{ color: '#00f0ff', fontSize: '14.5px' }}>
                Simulación cargada desde {transferredNotice.source}: {transferredNotice.name}
              </b>
              <div style={{ fontSize: '12.5px', color: '#cbd5e1' }}>
                Combustible: <b>{transferredNotice.fuel}</b> · Color de Llama Simulada: <b style={{ color: physics.profile.flameColorHex }}>{physics.profile.baseColorName}</b>
              </div>
            </div>
          </div>
          <button
            type="button"
            onClick={() => setTransferredNotice(null)}
            style={{
              background: 'transparent',
              border: 'none',
              color: '#94a3b8',
              cursor: 'pointer',
              fontSize: '16px',
            }}
          >
            ✕
          </button>
        </div>
      )}

      {/* HEADER DE LA SECCIÓN DE LLAMA 3D */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '14px', marginBottom: '20px' }}>
        <div>
          <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
            <span style={{ fontSize: '28px' }}>🔥</span>
            <h2 style={{ margin: 0, fontSize: '26px', letterSpacing: '-0.5px', color: '#ffffff' }}>
              {t('Simulación 3D de Combustión Gravitacional de la NASA')}
            </h2>
            <span className="tag t-u" style={{ background: 'rgba(0, 240, 255, 0.15)', borderColor: '#00f0ff', color: '#00f0ff', padding: '3px 8px', borderRadius: '6px', fontSize: '11px', fontWeight: 800 }}>
              WEBGL · THREE.JS SHADER · FÍSICA NASA
            </span>
          </div>
          <p style={{ margin: '6px 0 0 0', color: '#8fa0b8', fontSize: '14.5px', maxWidth: '880px', lineHeight: 1.5 }}>
            Simulación volumétrica 3D de alta fidelidad basada en datos reales de la NASA. Arrastra con el ratón para rotar en 360°, explora el movimiento orgánico del fuego y cambia de ambiente para comparar <b>Tierra (1g)</b>, <b>Espacio (0g)</b>, <b>Luna (1/6g)</b> y <b>Marte (~1/3g)</b>.
          </p>
        </div>

        {/* ACCIONES SUPERIORES: CÁMARA WEB Y EXTINCIÓN */}
        <div style={{ display: 'flex', gap: '10px', alignItems: 'center' }}>
          <button
            type="button"
            onClick={handleToggleCamera}
            style={{
              display: 'inline-flex',
              alignItems: 'center',
              gap: '8px',
              padding: '9px 16px',
              background: isCameraActive
                ? 'rgba(239, 68, 68, 0.2)'
                : 'linear-gradient(135deg, #0284c7 0%, #0369a1 100%)',
              color: isCameraActive ? '#f87171' : '#ffffff',
              border: `1px solid ${isCameraActive ? '#ef4444' : '#38bdf8'}`,
              borderRadius: '10px',
              fontWeight: 600,
              fontSize: '13px',
              cursor: 'pointer',
              boxShadow: isCameraActive ? 'none' : '0 4px 15px rgba(2, 132, 199, 0.35)',
            }}
          >
            {isCameraActive ? '⏹️ ' + t('Detener Cámara') : '📹 ' + t('Control por Cámara (Poderes de Fuego)')}
          </button>

          <button
            type="button"
            onClick={() => setIsExtinguishedManual(!isExtinguishedManual)}
            style={{
              padding: '9px 16px',
              background: isExtinguishedManual ? 'rgba(37, 240, 138, 0.15)' : 'rgba(239, 68, 68, 0.15)',
              color: isExtinguishedManual ? '#25f08a' : '#f87171',
              border: `1px solid ${isExtinguishedManual ? '#25f08a' : '#ef4444'}`,
              borderRadius: '10px',
              fontWeight: 600,
              fontSize: '13px',
              cursor: 'pointer',
            }}
          >
            {isExtinguishedManual ? '⚡ Reencender Llama' : '🧯 Sofocar Llama'}
          </button>
        </div>
      </div>

      {/* SELECTOR RÁPIDO DE EXPERIMENTOS DE LA NASA (Metano azul, Etileno, PMMA, Algodón, etc.) */}
      <div
        style={{
          background: 'rgba(9, 17, 34, 0.95)',
          border: '1px solid rgba(0, 240, 255, 0.25)',
          borderRadius: '14px',
          padding: '14px 18px',
          marginBottom: '20px',
          boxShadow: '0 8px 30px rgba(0, 0, 0, 0.5)',
        }}
      >
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: '10px', marginBottom: '10px' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
            <span style={{ fontSize: '18px' }}>🧪</span>
            <b style={{ fontSize: '14px', color: '#f8fafc', textTransform: 'uppercase', letterSpacing: '0.5px' }}>
              Experimentos de Referencia NASA PSI (Selecciona para ver su llama real)
            </b>
          </div>
          <div style={{ display: 'flex', alignItems: 'center', gap: '10px', flexWrap: 'wrap' }}>
            {uniqueCatalogExperiments && uniqueCatalogExperiments.length > 0 && (
              <select
                value={activeExp?.id || ''}
                onChange={(e) => {
                  const found = uniqueCatalogExperiments.find((x) => x.id === e.target.value) || catalogExperiments.find((x) => x.id === e.target.value);
                  if (found) handleSelectBenchmark(found);
                }}
                style={{
                  background: '#091122',
                  color: '#38bdf8',
                  border: '1px solid rgba(0, 240, 255, 0.4)',
                  borderRadius: '8px',
                  padding: '5px 10px',
                  fontSize: '12px',
                  cursor: 'pointer',
                  maxWidth: '300px',
                }}
              >
                <option value="">-- Catálogo NASA ({uniqueCatalogExperiments.length} ensayos) --</option>
                {uniqueCatalogExperiments.map((x, idx) => (
                  <option key={`${x.id || 'exp'}-${idx}`} value={x.id}>
                    {x.name || x.id} ({x.fuel || 'NASA'}, {x.o2}% O₂)
                  </option>
                ))}
              </select>
            )}
            <span style={{ fontSize: '12px', color: '#94a3b8' }}>
              Experimento Activo: <b style={{ color: physics.profile.flameColorHex }}>{activeExp?.name || activeExp?.id}</b> ({physics.profile.baseColorName})
            </span>
          </div>
        </div>

        {/* Chips de los experimentos con su color representativo */}
        <div style={{ display: 'flex', gap: '8px', overflowX: 'auto', paddingBottom: '4px' }}>
          {BENCHMARK_EXPERIMENTS.map((bench, idx) => {
            const isSelected = activeExp?.id === bench.id || activeExp?.name === bench.name;
            return (
              <button
                key={`${bench.id || 'bench'}-${idx}`}
                type="button"
                onClick={() => handleSelectBenchmark(bench)}
                style={{
                  display: 'inline-flex',
                  alignItems: 'center',
                  gap: '8px',
                  padding: '7px 14px',
                  background: isSelected ? 'rgba(0, 240, 255, 0.2)' : 'rgba(255, 255, 255, 0.04)',
                  border: `1.5px solid ${isSelected ? bench.flameColorHex : 'rgba(255, 255, 255, 0.1)'}`,
                  borderRadius: '9999px',
                  color: isSelected ? '#ffffff' : '#cbd5e1',
                  cursor: 'pointer',
                  fontSize: '12.5px',
                  fontWeight: isSelected ? 700 : 500,
                  whiteSpace: 'nowrap',
                  transition: 'all 0.2s',
                  boxShadow: isSelected ? `0 0 14px ${bench.flameColorHex}40` : 'none',
                }}
              >
                <span
                  style={{
                    width: '10px',
                    height: '10px',
                    borderRadius: '50%',
                    background: bench.flameColorHex,
                    boxShadow: `0 0 8px ${bench.flameColorHex}`,
                  }}
                />
                <span>{bench.title.split('(')[0].trim()}</span>
              </button>
            );
          })}
        </div>
      </div>

      {/* SELECTOR DE LOS 4 AMBIENTES GRAVITACIONALES (Tierra, Espacio, Luna, Marte) */}
      <div
        style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(210px, 1fr))',
          gap: '12px',
          marginBottom: '20px',
        }}
      >
        {Object.keys(ENVIRONMENTS).map((key) => {
          const env = ENVIRONMENTS[key];
          const isSelected = activeEnv === key;
          return (
            <div
              key={key}
              onClick={() => handleSelectEnv(key)}
              style={{
                padding: '14px 18px',
                background: isSelected ? 'rgba(14, 165, 233, 0.18)' : 'rgba(9, 17, 34, 0.8)',
                border: `2px solid ${isSelected ? '#00f0ff' : 'rgba(255, 255, 255, 0.08)'}`,
                borderRadius: '12px',
                cursor: 'pointer',
                transition: 'all 0.2s ease',
                boxShadow: isSelected ? '0 0 20px rgba(0, 240, 255, 0.25)' : 'none',
              }}
            >
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '6px' }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                  <span style={{ fontSize: '22px' }}>{env.icon}</span>
                  <b style={{ fontSize: '16px', color: isSelected ? '#ffffff' : '#cbd5e1' }}>{lang === 'en' ? env.nameEn : env.name}</b>
                </div>
                {isSelected && (
                  <span style={{ fontSize: '11px', color: '#00f0ff', fontWeight: 800, textTransform: 'uppercase' }}>
                    ● ACTIVO
                  </span>
                )}
              </div>
              <div style={{ fontSize: '12px', color: '#8fa0b8', display: 'flex', gap: '10px' }}>
                <span>⚖️ {env.gravityLabel}</span>
                <span>🔥 {env.shapeName}</span>
              </div>
            </div>
          );
        })}
      </div>

      {/* VIEWPORT 3D THREE.JS + PANEL LATERAL */}
      <div
        style={{
          display: 'grid',
          gridTemplateColumns: 'minmax(0, 1fr) 350px',
          gap: '20px',
          alignItems: 'stretch',
          marginBottom: '24px',
        }}
      >
        {/* VIEWPORT 3D */}
        <div
          style={{
            position: 'relative',
            background: 'radial-gradient(circle at center, #091228 0%, #030712 100%)',
            border: '1px solid rgba(0, 240, 255, 0.3)',
            borderRadius: '16px',
            overflow: 'hidden',
            minHeight: '580px',
            boxShadow: 'inset 0 0 45px rgba(0, 0, 0, 0.85)',
          }}
          onMouseDown={handleMouseDown}
          onMouseMove={handleMouseMove}
          onMouseUp={handleMouseUp}
          onWheel={handleWheel}
        >
          {/* Simulación Llama 3D (Tierra / Espacio / Luna / Marte) */}
          <iframe
            ref={simFrameRef}
            src="/llama3d/index.html?embed=1"
            title="Simulación Llama 3D"
            allow="camera; fullscreen"
            onLoad={syncSim}
            style={{ position: 'absolute', inset: 0, width: '100%', height: '100%', border: 0, display: 'block', background: 'transparent' }}
          />

          {/* OVERLAY: BOTONES DE PERSPECTIVA Y MODO TÉRMICO */}
          <div
            style={{
              position: 'absolute',
              top: '16px',
              left: '16px',
              display: 'flex',
              gap: '6px',
              background: 'rgba(6, 12, 24, 0.85)',
              padding: '6px 8px',
              borderRadius: '10px',
              border: '1px solid rgba(255, 255, 255, 0.1)',
              backdropFilter: 'blur(8px)',
              zIndex: 10,
            }}
          >
            <button
              type="button"
              onClick={() => setCameraPreset('orbit')}
              style={{
                padding: '5px 10px',
                background: cameraMode === 'orbit' ? '#0284c7' : 'transparent',
                color: '#ffffff',
                border: 'none',
                borderRadius: '6px',
                fontSize: '12px',
                fontWeight: 600,
                cursor: 'pointer',
              }}
            >
              🔄 Órbita 360°
            </button>
            <button
              type="button"
              onClick={() => setCameraPreset('front')}
              style={{
                padding: '5px 10px',
                background: cameraMode === 'front' ? '#0284c7' : 'transparent',
                color: '#ffffff',
                border: 'none',
                borderRadius: '6px',
                fontSize: '12px',
                fontWeight: 600,
                cursor: 'pointer',
              }}
            >
              👁️ Frontal
            </button>
            <button
              type="button"
              onClick={() => setCameraPreset('top')}
              style={{
                padding: '5px 10px',
                background: cameraMode === 'top' ? '#0284c7' : 'transparent',
                color: '#ffffff',
                border: 'none',
                borderRadius: '6px',
                fontSize: '12px',
                fontWeight: 600,
                cursor: 'pointer',
              }}
            >
              ⬆️ Cenital
            </button>
            <button
              type="button"
              onClick={() => setCameraPreset(cameraMode === 'thermal' ? 'orbit' : 'thermal')}
              style={{
                padding: '5px 10px',
                background: cameraMode === 'thermal' ? '#ef4444' : 'transparent',
                color: '#ffffff',
                border: 'none',
                borderRadius: '6px',
                fontSize: '12px',
                fontWeight: 600,
                cursor: 'pointer',
              }}
            >
              🌡️ Modo Térmico (IR)
            </button>
          </div>

          {/* OVERLAY: ESCALA TÉRMICA VISUAL (HEAT MAP LEGEND) */}
          <div
            style={{
              position: 'absolute',
              top: '16px',
              right: isCameraActive ? '210px' : '16px',
              background: 'rgba(6, 12, 24, 0.85)',
              padding: '8px 14px',
              borderRadius: '10px',
              border: '1px solid rgba(255, 255, 255, 0.1)',
              backdropFilter: 'blur(8px)',
              fontSize: '11px',
              zIndex: 10,
            }}
          >
            <div style={{ color: '#94a3b8', marginBottom: '4px', fontWeight: 600 }}>ESCALA TÉRMICA VISUAL</div>
            <div
              style={{
                width: '180px',
                height: '8px',
                borderRadius: '4px',
                background: 'linear-gradient(90deg, #0d1b40 0%, #00d4ff 25%, #22c55e 50%, #f59e0b 75%, #ffffff 100%)',
                marginBottom: '4px',
              }}
            />
            <div style={{ display: 'flex', justifyContent: 'space-between', color: '#cbd5e1', fontSize: '10px' }}>
              <span>450°C</span>
              <span>850°C</span>
              <span>1250°C</span>
              <span>1600°C+</span>
            </div>
          </div>

          {/* OVERLAY: BARRA DE TIEMPO / EVOLUCIÓN ORGÁNICA */}
          <div
            style={{
              position: 'absolute',
              bottom: '80px',
              left: '16px',
              right: '16px',
              background: 'rgba(6, 12, 24, 0.88)',
              padding: '10px 16px',
              borderRadius: '12px',
              border: '1px solid rgba(0, 240, 255, 0.25)',
              backdropFilter: 'blur(8px)',
              display: 'flex',
              alignItems: 'center',
              gap: '14px',
              zIndex: 10,
            }}
          >
            <button
              type="button"
              onClick={() => setIsPlaying(!isPlaying)}
              style={{
                background: isPlaying ? 'rgba(239, 68, 68, 0.2)' : 'rgba(37, 240, 138, 0.2)',
                color: isPlaying ? '#f87171' : '#25f08a',
                border: `1px solid ${isPlaying ? '#ef4444' : '#25f08a'}`,
                borderRadius: '8px',
                padding: '5px 12px',
                fontSize: '12.5px',
                fontWeight: 700,
                cursor: 'pointer',
              }}
            >
              {isPlaying ? '⏸ Pausar' : '▶ Reproducir'}
            </button>
            <button
              type="button"
              onClick={() => setSimTime(0.0)}
              style={{
                background: 'rgba(255, 255, 255, 0.08)',
                color: '#ffffff',
                border: '1px solid rgba(255, 255, 255, 0.15)',
                borderRadius: '8px',
                padding: '5px 10px',
                fontSize: '12px',
                cursor: 'pointer',
              }}
              title="Reiniciar a t = 0s"
            >
              ⏮ Reiniciar
            </button>

            <div style={{ flex: 1, display: 'flex', alignItems: 'center', gap: '10px' }}>
              <span style={{ fontSize: '11.5px', color: '#94a3b8', whiteSpace: 'nowrap' }}>
                Tiempo: <b style={{ color: '#00f0ff' }}>{simTime.toFixed(1)} s</b>
              </span>
              <input
                type="range"
                min="0"
                max="30"
                step="0.1"
                value={simTime}
                onChange={(e) => setSimTime(parseFloat(e.target.value))}
                style={{ flex: 1, accentColor: '#00f0ff' }}
              />
              <span style={{ fontSize: '11px', color: '#cbd5e1', whiteSpace: 'nowrap', fontStyle: 'italic' }}>
                Fase: <b style={{ color: physics.isFinalOut ? '#ef4444' : '#25f08a' }}>{physics.phaseName}</b>
              </span>
            </div>
          </div>

          {/* OVERLAY: HUD CIENTÍFICO EN PANTALLA */}
          <div
            style={{
              position: 'absolute',
              bottom: '16px',
              left: '16px',
              background: 'rgba(6, 12, 24, 0.9)',
              padding: '10px 16px',
              borderRadius: '12px',
              border: '1px solid rgba(0, 240, 255, 0.3)',
              backdropFilter: 'blur(8px)',
              display: 'flex',
              gap: '20px',
              fontSize: '12px',
              zIndex: 10,
            }}
          >
            <div>
              <span style={{ color: '#8fa0b8', display: 'block', fontSize: '10px' }}>TEMPERATURA NÚCLEO</span>
              <b style={{ color: physics.isFinalOut ? '#64748b' : '#38bdf8', fontSize: '14.5px' }}>
                {physics.isFinalOut ? '22 °C (Apagada)' : `${physics.calculatedTempC} °C`}
              </b>
            </div>
            <div>
              <span style={{ color: '#8fa0b8', display: 'block', fontSize: '10px' }}>COLOR ESPECTRAL</span>
              <b style={{ color: physics.profile.flameColorHex, fontSize: '13.5px' }}>
                {physics.profile.baseColorName}
              </b>
            </div>
            <div>
              <span style={{ color: '#8fa0b8', display: 'block', fontSize: '10px' }}>GEOMETRÍA 3D</span>
              <b style={{ color: '#ff9a4a', fontSize: '13px' }}>
                {physics.geomName}
              </b>
            </div>
          </div>



          {/* Ayuda mouse */}
          <div
            style={{
              position: 'absolute',
              bottom: '16px',
              right: '16px',
              color: '#64748b',
              fontSize: '11px',
              background: 'rgba(0, 0, 0, 0.6)',
              padding: '5px 8px',
              borderRadius: '6px',
              zIndex: 10,
            }}
          >
            🖱️ Arrastra 360° para ver volumen 3D · Rueda zoom
          </div>
        </div>

        {/* PANEL LATERAL DE CONTROLES FÍSICOS Y AMBIENTE */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
          {/* FICHA TÉCNICA DEL EXPERIMENTO ACTIVO */}
          <div
            style={{
              padding: '16px 18px',
              background: 'rgba(9, 17, 34, 0.9)',
              border: `1.5px solid ${physics.profile.flameColorHex}40`,
              borderRadius: '14px',
              boxShadow: '0 8px 25px rgba(0, 0, 0, 0.5)',
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '8px' }}>
              <span style={{ fontSize: '11px', fontWeight: 800, color: physics.profile.flameColorHex, letterSpacing: '0.5px' }}>
                DATOS REALES DEL ENSAYO NASA
              </span>
              <span style={{ fontSize: '11px', background: 'rgba(37, 240, 138, 0.15)', color: '#25f08a', padding: '2px 6px', borderRadius: '4px' }}>
                {activeExp?.outcome === 'extinguished' ? 'AUTOEXTINGUIDO' : 'SOSTENIDO'}
              </span>
            </div>
            <h3 style={{ margin: '0 0 6px 0', fontSize: '16px', color: '#ffffff' }}>
              {activeExp?.title || activeExp?.name}
            </h3>
            <p style={{ margin: 0, color: '#8fa0b8', fontSize: '12.5px', lineHeight: 1.45 }}>
              {activeExp?.result || physics.profile.description}
            </p>

            <div style={{ marginTop: '12px', borderTop: '1px solid rgba(255, 255, 255, 0.08)', paddingTop: '10px', fontSize: '12px', display: 'flex', flexDirection: 'column', gap: '5px' }}>
              <div>
                <span style={{ color: '#8fa0b8' }}>Combustible: </span>
                <b style={{ color: '#f8fafc' }}>{activeExp?.fuel || physics.profile.name}</b>
              </div>
              <div>
                <span style={{ color: '#8fa0b8' }}>Color de Llama: </span>
                <b style={{ color: physics.profile.flameColorHex }}>{physics.profile.baseColorName}</b>
              </div>
              <div>
                <span style={{ color: '#8fa0b8' }}>Modelo Físico: </span>
                <b style={{ color: '#00f0ff' }}>{physics.profile.flameModelName}</b>
              </div>
            </div>
          </div>

          {/* SLIDERS DE VARIABLES EXPERIMENTALES (SOLO LECTURA) */}
          <div
            style={{
              padding: '16px 18px',
              background: 'rgba(9, 17, 34, 0.9)',
              border: '1px solid rgba(255, 255, 255, 0.1)',
              borderRadius: '14px',
            }}
          >
            <h4 style={{ margin: '0 0 14px 0', fontSize: '13px', color: '#ffffff', textTransform: 'uppercase', letterSpacing: '0.8px' }}>
              {t('Variables de Cámara y Flujo')}
            </h4>

            {/* Concentración de Oxígeno */}
            <div style={{ marginBottom: '14px' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '12px', marginBottom: '4px' }}>
                <span style={{ color: '#94a3b8' }}>💨 Concentración de Oxígeno (% O₂)</span>
                <b style={{ color: '#cbd5e1' }}>{o2Level}%</b>
              </div>
              <input
                type="range"
                min="10"
                max="40"
                step="0.5"
                value={o2Level}
                disabled
                readOnly
                style={{ width: '100%', filter: 'grayscale(1)', opacity: 0.55, cursor: 'not-allowed' }}
              />
              <span style={{ fontSize: '10.5px', color: '#64748b' }}>Límite de extinción en microgravedad: ≤ 21% O₂</span>
            </div>

            {/* Flujo de aire / ventilación forzada */}
            <div style={{ marginBottom: '14px' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '12px', marginBottom: '4px' }}>
                <span style={{ color: '#94a3b8' }}>🌀 Flujo de Aire (Deformación)</span>
                <b style={{ color: '#cbd5e1' }}>{flowVelocity} cm/s</b>
              </div>
              <input
                type="range"
                min="0"
                max="30"
                step="0.5"
                value={flowVelocity}
                disabled
                readOnly
                style={{ width: '100%', filter: 'grayscale(1)', opacity: 0.55, cursor: 'not-allowed' }}
              />
              <span style={{ fontSize: '10.5px', color: '#64748b' }}>0 = Esfera pura · &gt;0 = Estela inclinada por viento</span>
            </div>

            {/* Presión de Cabina */}
            <div>
              <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '12px', marginBottom: '4px' }}>
                <span style={{ color: '#94a3b8' }}>🗜️ Presión Atmosférica (kPa)</span>
                <b style={{ color: '#cbd5e1' }}>{pressureKpa} kPa</b>
              </div>
              <input
                type="range"
                min="40"
                max="150"
                step="1"
                value={pressureKpa}
                disabled
                readOnly
                style={{ width: '100%', filter: 'grayscale(1)', opacity: 0.55, cursor: 'not-allowed' }}
              />
            </div>
          </div>

          {/* ACCIÓN: CONSULTAR A MARGARET HAMILTON */}
          <button
            type="button"
            onClick={() => {
              const query = `Explícame por qué la llama de ${activeExp?.fuel || physics.profile.name} en ${currentEnv.name} (${currentEnv.gravityLabel}) adopta ese color (${physics.profile.baseColorName}) y comportamiento a ${o2Level}% O2.`;
              if (typeof window !== 'undefined') {
                sessionStorage.setItem('fg_curie_prompt', query);
                sessionStorage.setItem('fg_curie_preserve_catalog', 'true');
                go('chat');
              }
            }}
            style={{
              padding: '13px',
              background: 'linear-gradient(135deg, rgba(0, 240, 255, 0.15) 0%, rgba(2, 132, 199, 0.25) 100%)',
              border: '1px solid #00f0ff',
              borderRadius: '12px',
              color: '#00f0ff',
              fontWeight: 700,
              fontSize: '13px',
              cursor: 'pointer',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              gap: '10px',
              transition: 'all 0.2s',
            }}
          >
            <img src="/assets/Margaret_Saludando.gif" alt="Margaret" style={{ width: '26px', height: '26px', borderRadius: '50%', objectFit: 'cover', objectPosition: 'top center' }} />
            Preguntar a Margaret sobre esta Llama 3D
          </button>
        </div>
      </div>

      {/* TABLA CIENTÍFICA ESTRUCTURADA: LAS 7 VARIABLES Y SU CONTROL EN LA SIMULACIÓN 3D */}
      <div
        style={{
          background: 'rgba(9, 17, 34, 0.95)',
          border: '1px solid rgba(0, 240, 255, 0.25)',
          borderRadius: '16px',
          padding: '20px 24px',
          boxShadow: '0 10px 40px rgba(0, 0, 0, 0.6)',
        }}
      >
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '14px' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
            <span style={{ fontSize: '20px' }}>📊</span>
            <h3 style={{ margin: 0, fontSize: '17px', color: '#ffffff' }}>
              Mapeo de Variables Experimentales vs. Simulación 3D
            </h3>
          </div>
          <span style={{ fontSize: '12px', color: '#94a3b8' }}>
            Física certificada basada en Ensayos de Combustión NASA PSI
          </span>
        </div>

        <div style={{ overflowX: 'auto' }}>
          <table
            style={{
              width: '100%',
              borderCollapse: 'collapse',
              fontSize: '13px',
              textAlign: 'left',
            }}
          >
            <thead>
              <tr style={{ borderBottom: '2px solid rgba(0, 240, 255, 0.3)', color: '#00f0ff' }}>
                <th style={{ padding: '10px 14px' }}>Dato Experimental</th>
                <th style={{ padding: '10px 14px' }}>Qué Controla en la Simulación 3D</th>
                <th style={{ padding: '10px 14px' }}>Valor Real del Experimento</th>
                <th style={{ padding: '10px 14px' }}>Efecto Físico Visible</th>
              </tr>
            </thead>
            <tbody>
              {/* 1. Tipo de combustible */}
              <tr style={{ borderBottom: '1px solid rgba(255, 255, 255, 0.08)' }}>
                <td style={{ padding: '12px 14px', fontWeight: 700, color: '#f8fafc' }}>
                  🔥 Tipo de combustible
                </td>
                <td style={{ padding: '12px 14px', color: '#38bdf8' }}>
                  Modelo de llama y espectro de color
                </td>
                <td style={{ padding: '12px 14px', color: physics.profile.flameColorHex, fontWeight: 700 }}>
                  {activeExp?.fuel || physics.profile.name} ({physics.profile.category})
                </td>
                <td style={{ padding: '12px 14px', color: '#cbd5e1' }}>
                  Color: <b>{physics.profile.baseColorName}</b>. {physics.profile.sootTendency}
                </td>
              </tr>

              {/* 2. Concentración de oxígeno */}
              <tr style={{ borderBottom: '1px solid rgba(255, 255, 255, 0.08)' }}>
                <td style={{ padding: '12px 14px', fontWeight: 700, color: '#f8fafc' }}>
                  💨 Concentración de oxígeno
                </td>
                <td style={{ padding: '12px 14px', color: '#38bdf8' }}>
                  Parámetros del modelo y volumen
                </td>
                <td style={{ padding: '12px 14px', color: '#00f0ff', fontWeight: 700 }}>
                  {o2Level}% O₂
                </td>
                <td style={{ padding: '12px 14px', color: '#cbd5e1' }}>
                  Factor volumétrico: {Math.round(Math.pow(o2Level / 21, 0.75) * 100)}%. Autoextinción si &lt; 21% sin flujo.
                </td>
              </tr>

              {/* 3. Flujo de aire */}
              <tr style={{ borderBottom: '1px solid rgba(255, 255, 255, 0.08)' }}>
                <td style={{ padding: '12px 14px', fontWeight: 700, color: '#f8fafc' }}>
                  🌀 Flujo de aire
                </td>
                <td style={{ padding: '12px 14px', color: '#38bdf8' }}>
                  Deformación y dirección aerodinámica
                </td>
                <td style={{ padding: '12px 14px', color: '#ff9a4a', fontWeight: 700 }}>
                  {flowVelocity} cm/s
                </td>
                <td style={{ padding: '12px 14px', color: '#cbd5e1' }}>
                  Inclinación de llama Z: {(physics.flowTiltZ * (180 / Math.PI)).toFixed(1)}°. Estela alargada en el sentido del viento.
                </td>
              </tr>

              {/* 4. Temperatura */}
              <tr style={{ borderBottom: '1px solid rgba(255, 255, 255, 0.08)' }}>
                <td style={{ padding: '12px 14px', fontWeight: 700, color: '#f8fafc' }}>
                  🌡️ Temperatura
                </td>
                <td style={{ padding: '12px 14px', color: '#38bdf8' }}>
                  Escala térmica visual y emisión IR
                </td>
                <td style={{ padding: '12px 14px', color: '#ef4444', fontWeight: 700 }}>
                  {physics.calculatedTempC} °C
                </td>
                <td style={{ padding: '12px 14px', color: '#cbd5e1' }}>
                  Gradiente térmico radial. Emisión de onda corta en el núcleo e infrarroja en la envoltura.
                </td>
              </tr>

              {/* 5. Tiempo */}
              <tr style={{ borderBottom: '1px solid rgba(255, 255, 255, 0.08)' }}>
                <td style={{ padding: '12px 14px', fontWeight: 700, color: '#f8fafc' }}>
                  ⏱️ Tiempo
                </td>
                <td style={{ padding: '12px 14px', color: '#38bdf8' }}>
                  Evolución temporal de la llama
                </td>
                <td style={{ padding: '12px 14px', color: '#25f08a', fontWeight: 700 }}>
                  {simTime.toFixed(1)} s / 30.0 s
                </td>
                <td style={{ padding: '12px 14px', color: '#cbd5e1' }}>
                  Fase activa: <b>{physics.phaseName}</b> (Ignición → Estable → Extinción radiativa).
                </td>
              </tr>

              {/* 6. Intensidad luminosa */}
              <tr style={{ borderBottom: '1px solid rgba(255, 255, 255, 0.08)' }}>
                <td style={{ padding: '12px 14px', fontWeight: 700, color: '#f8fafc' }}>
                  💡 Intensidad luminosa
                </td>
                <td style={{ padding: '12px 14px', color: '#38bdf8' }}>
                  Apariencia y emisión visual
                </td>
                <td style={{ padding: '12px 14px', color: '#facc15', fontWeight: 700 }}>
                  {physics.luminousIntensity.toFixed(1)} lúmenes rel.
                </td>
                <td style={{ padding: '12px 14px', color: '#cbd5e1' }}>
                  Halo radiativo de Three.js y emisión de partículas de hollín incandescente.
                </td>
              </tr>

              {/* 7. Geometría de la llama */}
              <tr>
                <td style={{ padding: '12px 14px', fontWeight: 700, color: '#f8fafc' }}>
                  📐 Geometría de la llama
                </td>
                <td style={{ padding: '12px 14px', color: '#38bdf8' }}>
                  Forma y dimensiones según gravedad
                </td>
                <td style={{ padding: '12px 14px', color: '#a855f7', fontWeight: 700 }}>
                  {currentEnv.gravityLabel}
                </td>
                <td style={{ padding: '12px 14px', color: '#cbd5e1' }}>
                  <b>{physics.geomName}</b>. Escala [X: {physics.scale.x.toFixed(2)}, Y: {physics.scale.y.toFixed(2)}, Z: {physics.scale.z.toFixed(2)}].
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </main>
  );
}