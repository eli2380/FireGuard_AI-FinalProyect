'use client';

import React, { useRef, useEffect } from 'react';

export default function RadarCanvas() {
  const canvasRef = useRef(null);
  const animRef = useRef(null);

  useEffect(() => {
    const c = canvasRef.current;
    if (!c) return;
    const x = c.getContext('2d');
    if (!x) return;

    let a = 0;
    const d = () => {
      c.width = c.clientWidth;
      c.height = c.clientHeight;
      const w = c.width;
      const h = c.height;
      const cx = w / 2;
      const cy = h * 0.55;

      x.clearRect(0, 0, w, h);

      for (const r of [30, 55, 80]) {
        x.strokeStyle = '#6fe3f055';
        x.beginPath();
        x.arc(cx, cy, r, 0, 7);
        x.stroke();
      }

      x.fillStyle = '#6fe3f033';
      x.beginPath();
      x.moveTo(cx, cy);
      x.arc(cx, cy, 80, a, a + 0.7);
      x.fill();

      [
        [0.3, 0.3],
        [0.7, 0.4],
        [0.55, 0.8],
        [0.2, 0.7],
      ].forEach((p) => {
        x.fillStyle = '#8ff';
        x.fillRect(p[0] * w, p[1] * h, 4, 4);
      });

      a += 0.03;
      animRef.current = requestAnimationFrame(d);
    };

    animRef.current = requestAnimationFrame(d);

    return () => {
      if (animRef.current) cancelAnimationFrame(animRef.current);
    };
  }, []);

  return <canvas ref={canvasRef} id="rad" />;
}
