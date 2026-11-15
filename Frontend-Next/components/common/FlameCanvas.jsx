'use client';

import React, { useRef, useEffect } from 'react';
import { FlameRenderer } from '@/lib/simulatorEngine';

export default function FlameCanvas({
  flameState = 'sust',
  gravity = 0,
  isPaused = false,
  canvasId = 'c1',
  handRef = null,
}) {
  const canvasRef = useRef(null);
  const rendererRef = useRef(null);
  const animFrameRef = useRef(null);
  const stateRef = useRef({ flameState, gravity, isPaused });

  useEffect(() => {
    stateRef.current = { flameState, gravity, isPaused };
  }, [flameState, gravity, isPaused]);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;

    rendererRef.current = new FlameRenderer(canvas);

    const updateSize = () => {
      if (canvas.clientWidth && canvas.clientHeight) {
        canvas.width = canvas.clientWidth;
        canvas.height = canvas.clientHeight;
      }
    };
    updateSize();
    window.addEventListener('resize', updateSize);

    let t = 0;
    const loop = (timestamp) => {
      t = timestamp;
      const { flameState: k, gravity: gv, isPaused: paused } = stateRef.current;
      const hd = handRef ? handRef.current : null;
      if (rendererRef.current) rendererRef.current.hand = hd;
      if (!paused && rendererRef.current) {
        // Puño cerrado = supresión: la llama se apaga mientras se mantenga
        rendererRef.current.draw(t, hd && hd.active && hd.fist ? 'out' : k, gv);
      }
      animFrameRef.current = requestAnimationFrame(loop);
    };

    animFrameRef.current = requestAnimationFrame(loop);

    return () => {
      window.removeEventListener('resize', updateSize);
      if (animFrameRef.current) {
        cancelAnimationFrame(animFrameRef.current);
      }
    };
  }, []);

  return (
    <canvas
      ref={canvasRef}
      id={canvasId}
      style={{
        position: 'absolute',
        inset: 0,
        width: '100%',
        height: '100%',
        zIndex: 2,
        pointerEvents: 'none',
      }}
    />
  );
}