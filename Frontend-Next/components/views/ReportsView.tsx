'use client';

import React, { useState } from 'react';

export const ReportsView: React.FC = () => {
  const [reports, setReports] = useState<string[]>([
    'Reporte · Metano en hábitat lunar',
  ]);

  const handleAddReport = () => {
    const timeStr = new Date().toLocaleTimeString();
    setReports((prev) => [`Reporte · ${timeStr}`, ...prev]);
  };

  return (
    <main className="view on z" id="rep">
      <div className="vh">
        <h2>Reportes científicos</h2>
        <button type="button" className="btn" onClick={handleAddReport}>
          GENERAR REPORTE
        </button>
      </div>

      <div className="g2">
        <div className="card lst" id="rl">
          {reports.map((rep, idx) => (
            <div key={idx}>
              <span>{rep}</span>
              <span className="mono mut">PDF</span>
            </div>
          ))}
        </div>

        <div className="card">
          <h3>Vista previa</h3>
          <p className="mut" style={{ lineHeight: 1.6, marginTop: '10px' }}>
            Escenario, variables, estado estimado, nivel de confianza, experimentos usados, vacíos
            de conocimiento y enlaces a datos originales.
          </p>
        </div>
      </div>
    </main>
  );
};
