import React from 'react';

export const ComparatorView: React.FC = () => {
  return (
    <main className="view on z" id="cmpv">
      <div className="vh">
        <h2>Comparador de escenarios</h2>
        <span className="tag t-u">MUESTRA</span>
      </div>

      <div className="g2">
        <div className="hud">
          <h3>Escenario A · Tierra 1g</h3>
          <div className="rw">
            <small>Combustible</small>
            <span>Metano</span>
          </div>
          <div className="rw">
            <small>Gravedad</small>
            <span>1 g</span>
          </div>
          <div className="rw">
            <small>Estado</small>
            <span style={{ color: 'var(--flame)' }}>Sostenida</span>
          </div>
          <div className="rw">
            <small>Evidencia</small>
            <span>— experimentos</span>
          </div>
        </div>

        <div className="hud">
          <h3>Escenario B · Microgravedad</h3>
          <div className="rw">
            <small>Combustible</small>
            <span>Metano</span>
          </div>
          <div className="rw">
            <small>Gravedad</small>
            <span>0 g</span>
          </div>
          <div className="rw">
            <small>Estado</small>
            <span style={{ color: 'var(--cold)' }}>Llama fría posible</span>
          </div>
          <div className="rw">
            <small>Evidencia</small>
            <span>— experimentos</span>
          </div>
        </div>
      </div>
    </main>
  );
};
