export type ViewId =
  | 'home'
  | 'ana'
  | 'sim'
  | 'lib'
  | 'data'
  | 'set'
  | 'exp'
  | 'det'
  | 'cmpv'
  | 'his'
  | 'rep';

export interface NavTabItem {
  id: ViewId;
  label: string;
}

export interface NavMoreItem {
  id: ViewId;
  label: string;
}
