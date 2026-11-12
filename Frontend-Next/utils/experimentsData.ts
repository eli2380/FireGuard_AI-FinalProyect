import { ExperimentItem, ExperimentFilters, SortOrder } from '@/types/experiments';

export const EXPERIMENT_IMAGES: Record<string, string> = {
  a: '/assets/thumb-chamber.jpg',
  b: '/assets/thumb-iss.jpg',
  c: '/assets/thumb-flame.jpg',
  d: '/assets/settings-mission-mode.jpg',
};

export const CARD_IMAGES: string[] = [
  '/assets/experiments-card-1.jpg',
  '/assets/experiments-card-2.jpg',
  '/assets/experiments-card-3.jpg',
  '/assets/experiments-card-4.jpg',
  '/assets/experiments-card-5.jpg',
  '/assets/experiments-card-6.jpg',
];

export const NASA_EXPERIMENTS: ExperimentItem[] = [
  {
    n: 'FLEX · Flame Extinguishment Experiment',
    d: 'Estudio de la extinción de llamas en microgravedad.',
    y: 2019,
    g: 'Microgravedad',
    f: 'Líquido (gotas)',
    t: 'Extinción de llama',
    l: 'Experimento diseñado para estudiar el comportamiento de las llamas y su extinción en condiciones de microgravedad.',
    r: 'Se observaron llamas frías: la combustión continúa sin llama visible convencional.',
    a: 'NASA',
    m: 'ISS · Combustion Integrated Rack',
    i: 'a',
  },
  {
    n: 'SoFIE · Solid Fuel Ignition & Extinction',
    d: 'Comportamiento de combustibles sólidos en condiciones espaciales.',
    y: 2017,
    g: 'Microgravedad',
    f: 'Sólido',
    t: 'Ignición y extinción',
    l: 'Estudia cómo se encienden y se apagan materiales sólidos con flujo de aire controlado en la Estación Espacial.',
    r: 'Ignición y extinción de materiales sólidos con flujo controlado.',
    a: 'NASA',
    m: 'ISS · Combustion Integrated Rack',
    i: 'c',
  },
  {
    n: 'Saffire · Spacecraft Fire Experiment',
    d: 'Análisis de la combustión en una nave espacial.',
    y: 2013,
    g: '1g / Microgravedad',
    f: 'Materiales de nave',
    t: 'Propagación de llama',
    l: 'Fuegos a gran escala en una nave no tripulada para entender cómo se propaga la llama.',
    r: 'Propagación de llama a escala de nave.',
    a: 'NASA',
    m: 'Cygnus · nave no tripulada',
    i: 'b',
  },
  {
    n: 'BASS · Burning and Suppression of Solids',
    d: 'Estudio de la combustión de sólidos en entornos espaciales.',
    y: 2016,
    g: 'Microgravedad',
    f: 'Sólido',
    t: 'Quema y supresión',
    l: 'Evalúa cómo arden y se suprimen materiales sólidos en el Microgravity Science Glovebox.',
    r: 'Quema y supresión de sólidos.',
    a: 'NASA',
    m: 'ISS · Microgravity Science Glovebox',
    i: 'd',
  },
  {
    n: 'Drop Tower Combustion',
    d: 'Experimentos de combustión en caída libre.',
    y: 2014,
    g: '0g',
    f: 'Varios',
    t: 'Combustión',
    l: 'Combustión durante unos segundos de caída libre en la torre de NASA Glenn.',
    r: 'Combustión en caída libre de pocos segundos.',
    a: 'NASA',
    m: 'NASA Glenn · torre de caída',
    i: 'c',
  },
  {
    n: 'ISS Combustion Study',
    d: 'Análisis de la combustión en la Estación Espacial Internacional.',
    y: 2008,
    g: 'Microgravedad',
    f: 'Varios',
    t: 'Combustión',
    l: 'Compara la combustión en la Estación Espacial con la de la Tierra.',
    r: 'Comparación Tierra y microgravedad.',
    a: 'NASA',
    m: 'ISS',
    i: 'b',
  },
];

export function filterExperiments(
  list: ExperimentItem[],
  query: string,
  filters: ExperimentFilters,
  sort: SortOrder
): { item: ExperimentItem; index: number }[] {
  const q = query.trim().toLowerCase();

  return list
    .map((item, index) => ({ item, index }))
    .filter(({ item }) => {
      if (q && !(item.n + item.d).toLowerCase().includes(q)) return false;
      if (filters.f && item.f !== filters.f) return false;
      if (filters.g && item.g !== filters.g) return false;
      if (filters.t && item.t !== filters.t) return false;
      if (filters.a && item.a !== filters.a) return false;
      if (filters.y && item.y.toString() !== filters.y) return false;
      return true;
    })
    .sort((a, b) => (sort === 'a' ? a.item.y - b.item.y : b.item.y - a.item.y));
}
