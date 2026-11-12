export interface LayoutTransform {
  x: number;
  y: number;
  s: number;
  w?: number;
  h?: number;
}

export type LayoutKey = 'bg' | 'ht' | 'ex' | 'ask' | 'sc' | 'rad' | 'ins' | 'b1' | 'b2' | 'b3';

export type LayoutStore = Partial<Record<LayoutKey, LayoutTransform>>;

export interface LayoutTargetDef {
  selector: string;
  name: string;
}
