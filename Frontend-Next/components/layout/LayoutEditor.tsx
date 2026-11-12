'use client';

import React, { useState, useEffect, useRef, useCallback } from 'react';
import { ViewId } from '@/types/navigation';
import { LayoutKey, LayoutStore, LayoutTransform } from '@/types/layoutEditor';
import {
  DEFAULT_LAYOUT_TARGETS,
  loadSavedLayout,
  saveLayoutToStorage,
  resetLayoutStorage,
} from '@/utils/layoutStorage';

interface LayoutEditorProps {
  onNavigate: (view: ViewId) => void;
}

export const LayoutEditor: React.FC<LayoutEditorProps> = ({ onNavigate }) => {
  const [isEditing, setIsEditing] = useState<boolean>(false);
  const [moveBg, setMoveBg] = useState<boolean>(false);
  const [currentKey, setCurrentKey] = useState<LayoutKey>('bg');
  const [copiedText, setCopiedText] = useState<string>('Copiar medidas');
  const [showJson, setShowJson] = useState<boolean>(false);
  const [jsonValue, setJsonValue] = useState<string>('');
  const [scaleValue, setScaleValue] = useState<number>(100);

  const layoutRef = useRef<LayoutStore>({});
  const dragRef = useRef<{
    k: LayoutKey;
    sx: number;
    sy: number;
    ox: number;
    oy: number;
  } | null>(null);

  const resizeRef = useRef<{
    h: string;
    sx: number;
    sy: number;
    w0: number;
    h0: number;
    s: number;
  } | null>(null);

  const hdRef = useRef<HTMLDivElement | null>(null);

  const applyTransform = useCallback((k: LayoutKey) => {
    const target = DEFAULT_LAYOUT_TARGETS[k];
    if (!target) return;
    const el = document.querySelector<HTMLElement>(target.selector);
    if (!el) return;

    const v: LayoutTransform = layoutRef.current[k] || { x: 0, y: 0, s: 1 };
    el.style.translate = `${v.x}px ${v.y}px`;
    el.style.scale = `${v.s}`;
    el.style.width = v.w ? `${v.w}px` : '';
    el.style.height = v.h ? `${v.h}px` : '';
    if (k === 'bg') el.style.transformOrigin = '0 0';
    el.classList.add('mvx');
  }, []);

  const applyAll = useCallback(() => {
    (Object.keys(DEFAULT_LAYOUT_TARGETS) as LayoutKey[]).forEach(applyTransform);
  }, [applyTransform]);

  useEffect(() => {
    layoutRef.current = loadSavedLayout();
    applyAll();
  }, [applyAll]);

  const updateSelectionUI = useCallback(() => {
    (Object.keys(DEFAULT_LAYOUT_TARGETS) as LayoutKey[]).forEach((k) => {
      const el = document.querySelector<HTMLElement>(DEFAULT_LAYOUT_TARGETS[k].selector);
      if (el) {
        el.classList.toggle('mvsel', isEditing && k === currentKey);
      }
    });

    const s = layoutRef.current[currentKey]?.s ?? 1;
    setScaleValue(Math.round(s * 100));
  }, [isEditing, currentKey]);

  useEffect(() => {
    updateSelectionUI();
  }, [updateSelectionUI]);

  // Position resize handles
  useEffect(() => {
    let animId: number;

    const updateHandles = () => {
      if (!isEditing || !hdRef.current) {
        if (hdRef.current) {
          const children = Array.from(hdRef.current.children) as HTMLElement[];
          children.forEach((c) => (c.style.display = 'none'));
        }
        return;
      }

      const targetEl = document.querySelector<HTMLElement>(DEFAULT_LAYOUT_TARGETS[currentKey].selector);
      const ok = targetEl && targetEl.getClientRects().length > 0;
      const children = Array.from(hdRef.current.children) as HTMLElement[];

      children.forEach((c) => (c.style.display = ok ? 'block' : 'none'));

      if (ok && targetEl && children.length >= 3) {
        const r = targetEl.getBoundingClientRect();
        children[0].style.left = `${r.right}px`;
        children[0].style.top = `${r.top + r.height / 2}px`;
        children[1].style.left = `${r.left + r.width / 2}px`;
        children[1].style.top = `${r.bottom}px`;
        children[2].style.left = `${r.right}px`;
        children[2].style.top = `${r.bottom}px`;
      }

      animId = requestAnimationFrame(updateHandles);
    };

    animId = requestAnimationFrame(updateHandles);
    return () => cancelAnimationFrame(animId);
  }, [isEditing, currentKey]);

  // Global pointer listeners for dragging elements
  useEffect(() => {
    const handlePointerDown = (ev: PointerEvent) => {
      if (!isEditing) return;
      const target = ev.target as HTMLElement;
      if (target.closest('#eb, #hd')) return;

      let chosenKey: LayoutKey | null = null;
      if (moveBg) {
        chosenKey = 'bg';
      } else {
        for (const q in DEFAULT_LAYOUT_TARGETS) {
          if (q === 'bg') continue;
          const key = q as LayoutKey;
          const el = document.querySelector(DEFAULT_LAYOUT_TARGETS[key].selector);
          if (el && el.contains(target)) {
            chosenKey = key;
            break;
          }
        }
      }

      if (!chosenKey) return;
      ev.preventDefault();
      setCurrentKey(chosenKey);

      const v = (layoutRef.current[chosenKey] = Object.assign(
        { x: 0, y: 0, s: 1 },
        layoutRef.current[chosenKey]
      ));

      dragRef.current = {
        k: chosenKey,
        sx: ev.clientX,
        sy: ev.clientY,
        ox: v.x,
        oy: v.y,
      };
    };

    const handlePointerMove = (ev: PointerEvent) => {
      if (dragRef.current) {
        const v = layoutRef.current[dragRef.current.k]!;
        v.x = Math.round(dragRef.current.ox + ev.clientX - dragRef.current.sx);
        v.y = Math.round(dragRef.current.oy + ev.clientY - dragRef.current.sy);
        applyTransform(dragRef.current.k);
      } else if (resizeRef.current) {
        const rz = resizeRef.current;
        const v = layoutRef.current[currentKey]!;
        const dx = (ev.clientX - rz.sx) / rz.s;
        const dy = (ev.clientY - rz.sy) / rz.s;

        if (rz.h !== 's') v.w = Math.max(40, Math.round(rz.w0 + dx));
        if (rz.h !== 'e') v.h = Math.max(30, Math.round(rz.h0 + dy));
        if (rz.h === 'se' && currentKey === 'bg') {
          v.h = Math.round((v.w! * rz.h0) / rz.w0);
        }
        applyTransform(currentKey);
      }
    };

    const handlePointerUp = () => {
      if (dragRef.current) {
        saveLayoutToStorage(layoutRef.current);
        dragRef.current = null;
      }
      if (resizeRef.current) {
        saveLayoutToStorage(layoutRef.current);
        resizeRef.current = null;
      }
    };

    const handleClickCapture = (ev: MouseEvent) => {
      if (isEditing && !(ev.target as HTMLElement).closest('#eb')) {
        ev.preventDefault();
        ev.stopPropagation();
      }
    };

    document.addEventListener('pointerdown', handlePointerDown, true);
    document.addEventListener('pointermove', handlePointerMove);
    document.addEventListener('pointerup', handlePointerUp);
    document.addEventListener('click', handleClickCapture, true);

    return () => {
      document.removeEventListener('pointerdown', handlePointerDown, true);
      document.removeEventListener('pointermove', handlePointerMove);
      document.removeEventListener('pointerup', handlePointerUp);
      document.removeEventListener('click', handleClickCapture, true);
    };
  }, [isEditing, moveBg, currentKey, applyTransform]);

  const handleToggleEditing = () => {
    const nextEditing = !isEditing;
    setIsEditing(nextEditing);

    const app = document.querySelector('.app');
    if (app) {
      app.classList.toggle('ed', nextEditing);
      if (!nextEditing) {
        app.classList.remove('bgm');
      }
    }

    if (!nextEditing) {
      setMoveBg(false);
      setShowJson(false);
    } else {
      onNavigate('home');
    }
  };

  const handleToggleMoveBg = () => {
    const nextMoveBg = !moveBg;
    setMoveBg(nextMoveBg);

    const app = document.querySelector('.app');
    if (app) app.classList.toggle('bgm', nextMoveBg);
    if (nextMoveBg) setCurrentKey('bg');
  };

  const handleScaleInput = (e: React.ChangeEvent<HTMLInputElement>) => {
    const val = Number(e.target.value);
    setScaleValue(val);
    layoutRef.current[currentKey] = Object.assign({ x: 0, y: 0, s: 1 }, layoutRef.current[currentKey], {
      s: val / 100,
    });
    applyTransform(currentKey);
    saveLayoutToStorage(layoutRef.current);
  };

  const handleReset = () => {
    resetLayoutStorage();
    layoutRef.current = {};
    (Object.keys(DEFAULT_LAYOUT_TARGETS) as LayoutKey[]).forEach(applyTransform);
    updateSelectionUI();
  };

  const handleCopy = () => {
    const j = JSON.stringify(layoutRef.current);
    setJsonValue(j);
    setShowJson(true);
    try {
      navigator.clipboard.writeText(j);
    } catch {
      // ignore
    }
    setCopiedText('Copiado ✓');
  };

  const handleHandlePointerDown = (h: string, ev: React.PointerEvent) => {
    ev.preventDefault();
    const target = DEFAULT_LAYOUT_TARGETS[currentKey];
    const el = document.querySelector<HTMLElement>(target.selector);
    if (!el) return;

    const v = (layoutRef.current[currentKey] = Object.assign(
      { x: 0, y: 0, s: 1 },
      layoutRef.current[currentKey]
    ));

    resizeRef.current = {
      h,
      sx: ev.clientX,
      sy: ev.clientY,
      w0: v.w || el.offsetWidth,
      h0: v.h || el.offsetHeight,
      s: v.s || 1,
    };
  };

  return (
    <>
      {/* Editor floating toolbar */}
      <div id="eb">
        <button id="e1" type="button" onClick={handleToggleEditing}>
          {isEditing ? '✔ Terminar edición' : '✎ Editar diseño'}
        </button>

        <span id="e2" hidden={!isEditing}>
          <button id="e3" type="button" onClick={handleToggleMoveBg}>
            {moveBg ? 'Mover tarjetas' : 'Mover fondo'}
          </button>
          <label>
            Tamaño{' '}
            <input
              id="e4"
              type="range"
              min="30"
              max="220"
              value={scaleValue}
              onChange={handleScaleInput}
            />
          </label>
          <b id="e5">{DEFAULT_LAYOUT_TARGETS[currentKey].name}</b>
          <button id="e6" type="button" onClick={handleReset}>
            Restablecer
          </button>
          <button id="e7" type="button" onClick={handleCopy}>
            {copiedText}
          </button>
          <small style={{ width: '100%', textAlign: 'center', color: '#8FA0B8', display: 'block' }}>
            Arrastra los puntos naranjas para agrandar o achicar (ancho, alto o ambos)
          </small>
        </span>

        <textarea id="e8" hidden={!showJson} readOnly value={jsonValue} />
      </div>

      {/* Resize handles */}
      <div id="hd" ref={hdRef}>
        <i
          data-h="e"
          style={{ cursor: 'ew-resize' }}
          onPointerDown={(e) => handleHandlePointerDown('e', e)}
        />
        <i
          data-h="s"
          style={{ cursor: 'ns-resize' }}
          onPointerDown={(e) => handleHandlePointerDown('s', e)}
        />
        <i
          data-h="se"
          style={{ cursor: 'nwse-resize' }}
          onPointerDown={(e) => handleHandlePointerDown('se', e)}
        />
      </div>
    </>
  );
};
