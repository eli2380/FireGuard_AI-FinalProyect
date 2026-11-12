'use client';

import React from 'react';
import { NASA_EXPERIMENTS, EXPERIMENT_IMAGES } from '@/utils/experimentsData';

interface DetailViewProps {
  selectedIndex: number;
}

export const DetailView: React.FC<DetailViewProps> = ({ selectedIndex }) => {
  const e = NASA_EXPERIMENTS[selectedIndex] || NASA_EXPERIMENTS[0];
  const imgSrc = EXPERIMENT_IMAGES[e.i || 'a'] || EXPERIMENT_IMAGES['a'];

  return (
    <main className="view on z" id="det">
      <div className="vh">
        <h2 id="dett">{e.n}</h2>
        <span className="tag t-u">FICHA DE MUESTRA</span>
      </div>

      <div className="g2">
        <div className="card" id="dd">
          <h3>{e.n}</h3>
          <div className="rw">
            <small>Misión</small>
            <span>{e.m}</span>
          </div>
          <div className="rw">
            <small>Combustible</small>
            <span>{e.f}</span>
          </div>
          <div className="rw">
            <small>Gravedad</small>
            <span>{e.g}</span>
          </div>
          <div className="rw">
            <small>Presión</small>
            <span>ver ficha NASA</span>
          </div>
          <div className="rw">
            <small>Oxígeno</small>
            <span>ver ficha NASA</span>
          </div>
          <div className="rw">
            <small>Resultados</small>
            <span>{e.r}</span>
          </div>
          <div className="rw">
            <small>Metodología</small>
            <span>según publicación original</span>
          </div>
        </div>

        <div className="card">
          <h3>Cámara de referencia</h3>
          <img
            id="di"
            src={imgSrc}
            alt={e.n}
            style={{ width: '100%', borderRadius: '18px', marginTop: '12px' }}
          />
          <p className="mut" style={{ marginTop: '12px' }}>
            Datos originales:{' '}
            <a
              href="https://psi.nasa.gov"
              style={{ color: 'var(--cool)' }}
              target="_blank"
              rel="noreferrer"
            >
              NASA Physical Sciences Informatics
            </a>
          </p>
        </div>
      </div>
    </main>
  );
};
