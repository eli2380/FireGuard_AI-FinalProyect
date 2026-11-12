export interface ExperimentItem {
  n: string; // Name
  d: string; // Short description
  y: number; // Year
  g: string; // Gravity condition
  f: string; // Fuel type
  t: string; // Experiment type
  l: string; // Long description
  r: string; // Results
  a: string; // Author/Agency (e.g., 'NASA')
  m?: string; // Mission
  i?: string; // Image key
}

export interface ExperimentFilters {
  f: string; // fuel
  g: string; // gravity
  t: string; // type
  a: string; // author
  y: string; // year
}

export type SortOrder = 'd' | 'a'; // d: Descending (más recientes), a: Ascending (más antiguos)
export type ViewMode = 'grid' | 'list';
export type DetailTab = 0 | 1 | 2; // 0: Detalles, 1: Resultados, 2: Publicaciones
