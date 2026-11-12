'use client';

import React, { useEffect, useRef } from 'react';
import { ViewId } from '@/types/navigation';

interface HomeViewProps {
  onNavigate: (view: ViewId) => void;
  onAnalyze: () => void;
}

export const HomeView: React.FC<HomeViewProps> = ({ onNavigate, onAnalyze }) => {
  const radarCanvasRef = useRef<HTMLCanvasElement | null>(null);

  // Radar animation loop
  useEffect(() => {
    const canvas = radarCanvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    let animId: number;
    let a = 0;

    const drawRadar = () => {
      canvas.width = canvas.clientWidth;
      canvas.height = canvas.clientHeight;
      const w = canvas.width;
      const h = canvas.height;
      const cx = w / 2;
      const cy = h * 0.55;

      ctx.clearRect(0, 0, w, h);

      for (const r of [30, 55, 80]) {
        ctx.strokeStyle = '#6fe3f055';
        ctx.beginPath();
        ctx.arc(cx, cy, r, 0, Math.PI * 2);
        ctx.stroke();
      }

      ctx.fillStyle = '#6fe3f033';
      ctx.beginPath();
      ctx.moveTo(cx, cy);
      ctx.arc(cx, cy, 80, a, a + 0.7);
      ctx.fill();

      const points: [number, number][] = [
        [0.3, 0.3],
        [0.7, 0.4],
        [0.55, 0.8],
        [0.2, 0.7],
      ];
      points.forEach((p) => {
        ctx.fillStyle = '#8ff';
        ctx.fillRect(p[0] * w, p[1] * h, 4, 4);
      });

      a += 0.03;
      animId = requestAnimationFrame(drawRadar);
    };

    animId = requestAnimationFrame(drawRadar);
    return () => cancelAnimationFrame(animId);
  }, []);

  return (
    <main className="view on z" id="home">
      <div className="hm">
        <div className="hb"></div>
        <div className="ht2">
          <h1>
            Cada llama
            <br />
            deja <em>evidencia.</em>
          </h1>
          <p>Explora la ciencia detrás del fuego en microgravedad con el poder de la IA.</p>
          <div className="bs">
            <button type="button" className="b1" onClick={() => onNavigate('ana')}>
              <svg viewBox="0 0 24 24">
                <circle cx="11" cy="11" r="7" />
                <path d="M20 20l-4-4" />
              </svg>
              Iniciar Análisis →
            </button>
            <button type="button" className="b2" onClick={() => onNavigate('lib')}>
              <svg viewBox="0 0 24 24">
                <path d="M3 5c3-1 6-1 9 1v14c-3-2-6-2-9-1zM21 5c-3-1-6-1-9 1v14c3-2 6-2 9-1z" />
              </svg>
              Explorar la Ciencia
            </button>
          </div>
        </div>
      </div>

      <div className="hx">
        <div className="gl">
          <div className="ht">
            <h1>
              Cada llama cuenta una historia.
              <br />
              Decodificamos la evidencia.
            </h1>
          </div>
          <button type="button" className="pill ex2" onClick={() => onNavigate('sim')}>
            EXPLORAR
          </button>
          <div className="ask">
            <b>✦</b>
            <input id="q" placeholder="Dime qué deseas saber…" />
            <i className="rb">?</i>
            <i className="rb" onClick={onAnalyze} style={{ cursor: 'pointer' }}>
              ∷
            </i>
          </div>
        </div>

        <div className="mc">
          <div className="card sc">
            <button type="button" className="x">
              ×
            </button>
            <h3 style={{ fontSize: '28px', lineHeight: 1.1, fontWeight: 500 }}>
              Escenario
              <br />
              Muestra FLEX
            </h3>
            <div className="kv">
              <div>
                <small>Combustible</small>
                <b>Metano</b>
              </div>
              <div>
                <small>Gravedad</small>
                <b>0.16 g</b>
              </div>
              <div>
                <small>Oxígeno</small>
                <b>Alto</b>
              </div>
              <div className="gap">
                <small>Presión</small>
                <b>Desconocida</b>
              </div>
            </div>
            <small>Entorno</small>
            <b style={{ fontSize: '22px', fontWeight: 500 }}>Hábitat lunar</b>
            <button type="button" className="plus" onClick={() => onNavigate('ana')}>
              +
            </button>
          </div>
          <div className="card radar" style={{ margin: 0, height: '150px' }}>
            <canvas id="rad" ref={radarCanvasRef}></canvas>
          </div>
        </div>

        <aside className="ins2">
          <div className="ih">✦ Conclusiones de IA</div>
          <h4>Predicciones</h4>
          <div className="ic">
            <img src="/assets/thumb-chamber.jpg" alt="Predicciones" />
            <button type="button" className="ar" onClick={() => onNavigate('sim')}>
              ↗
            </button>
            <small>Estado de llama</small>
            <b>Sostenida (muestra)</b>
            <p>
              <i>⚠</i>Presión desconocida
            </p>
          </div>

          <h4>Vacíos de conocimiento</h4>
          <div className="ic">
            <img src="/assets/thumb-iss.jpg" alt="Vacíos de conocimiento" />
            <button type="button" className="ar" onClick={() => onNavigate('data')}>
              ↗
            </button>
            <small>Gravedad lunar</small>
            <b>Caso de baja presión</b>
            <p>
              <i>⚠</i>Sin experimentos registrados
            </p>
          </div>

          <h4>Recomendaciones</h4>
          <div className="ic" style={{ marginBottom: '16px' }}>
            <img src="/assets/thumb-flame.jpg" alt="Recomendaciones" />
            <button type="button" className="ar" onClick={() => onNavigate('ana')}>
              ↗
            </button>
            <small>Escenario</small>
            <b>Agregar valor de presión</b>
            <p>
              <i style={{ background: '#a9b8ff' }}>i</i>Mejorar confianza
            </p>
          </div>
        </aside>

        <div className="bt">
          <div className="card">
            <div className="ct">
              <h3 style={{ fontWeight: 500 }}>Experimentos por combustible</h3>
              <button type="button" className="ar">
                ↗
              </button>
            </div>
            <div className="big">
              — <small>experiments</small>
            </div>
            <div className="cols">
              <span className="f">
                <i style={{ top: '8%' }}></i>
              </span>
              <span>
                <i style={{ top: '68%' }}></i>
              </span>
              <span>
                <i style={{ top: '78%' }}></i>
              </span>
              <span>
                <i style={{ top: '84%' }}></i>
              </span>
              <span>
                <i style={{ top: '80%' }}></i>
              </span>
            </div>
            <div className="cl">
              <span>Líquido</span>
              <span>Sólido</span>
              <span>Gas</span>
              <span>Mixto</span>
              <span>Otro</span>
            </div>
          </div>

          <div className="card">
            <div className="ct">
              <h3 style={{ fontWeight: 500 }}>Últimos experimentos</h3>
              <button type="button" className="ar">
                ↗
              </button>
            </div>
            <div className="tl">
              <div>
                <span className="t0">FLEX</span>
                <br />
                ISS<b>Gotas líquidas</b>
                <em>• ISS</em>
              </div>
              <div>
                <span className="t0">SoFIE</span>
                <br />
                ISS<b>Combustibles sólidos</b>
                <em>• ISS</em>
              </div>
              <div>
                <span className="t0">Saffire</span>
                <br />
                Cygnus<b>Fuego en nave</b>
                <em>• LEO</em>
              </div>
            </div>
          </div>

          <div className="card">
            <div className="ct">
              <h3 style={{ fontWeight: 500 }}>Cobertura por gravedad</h3>
              <button type="button" className="ar">
                ↗
              </button>
            </div>
            <div className="gb">
              <span>Microgravity</span>
              <i style={{ '--w': '80%' } as React.CSSProperties}></i>
              <b>n/d</b>
            </div>
            <div className="gb">
              <span>Tierra 1g</span>
              <i style={{ '--w': '55%' } as React.CSSProperties}></i>
              <b>n/d</b>
            </div>
            <div className="gb">
              <span>Lunar</span>
              <i style={{ '--w': '12%' } as React.CSSProperties}></i>
              <b>n/d</b>
            </div>
            <div className="gb">
              <span>Mars</span>
              <i style={{ '--w': '6%' } as React.CSSProperties}></i>
              <b>n/d</b>
            </div>
            <div className="gb">
              <span>Otros</span>
              <i style={{ '--w': '10%' } as React.CSSProperties}></i>
              <b>n/d</b>
            </div>
          </div>
        </div>
      </div>
    </main>
  );
};
