import { LayoutStore, LayoutKey } from '@/types/layoutEditor';

const STORAGE_KEY = 'fgL2';

export const DEFAULT_LAYOUT_TARGETS: Record<LayoutKey, { selector: string; name: string }> = {
  bg: { selector: '.bg', name: 'Fondo' },
  ht: { selector: '#home .ht', name: 'Titular' },
  ex: { selector: '#home .ex2', name: 'EXPLORE' },
  ask: { selector: '#home .ask', name: 'Barra IA' },
  sc: { selector: '#home .sc', name: 'Escenario' },
  rad: { selector: '#home .mc .radar', name: 'Radar' },
  ins: { selector: '#home .ins2', name: 'AI Insights' },
  b1: { selector: '#home .bt>.card:nth-child(1)', name: 'Tarjeta 1' },
  b2: { selector: '#home .bt>.card:nth-child(2)', name: 'Tarjeta 2' },
  b3: { selector: '#home .bt>.card:nth-child(3)', name: 'Tarjeta 3' },
};

export function loadSavedLayout(): LayoutStore {
  if (typeof window === 'undefined') return {};
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    return raw ? JSON.parse(raw) : {};
  } catch {
    return {};
  }
}

export function saveLayoutToStorage(store: LayoutStore): void {
  if (typeof window === 'undefined') return;
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(store));
  } catch {
    // ignore
  }
}

export function resetLayoutStorage(): void {
  if (typeof window === 'undefined') return;
  try {
    localStorage.removeItem(STORAGE_KEY);
  } catch {
    // ignore
  }
}
