import React from 'react';

interface HistoryViewProps {
  items: { text: string; time: string }[];
}

export const HistoryView: React.FC<HistoryViewProps> = ({ items }) => {
  return (
    <main className="view on z" id="his">
      <div className="vh">
        <h2>Historial de análisis</h2>
      </div>

      <div className="card lst" id="hl">
        {items.map((item, idx) => (
          <div key={idx}>
            <span>{item.text}</span>
            <span className="mono mut">{item.time}</span>
          </div>
        ))}
      </div>
    </main>
  );
};
