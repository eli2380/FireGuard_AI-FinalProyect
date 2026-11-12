export type FlameState = 'sust' | 'inest' | 'deb' | 'cold' | 'out' | 'unk';

export interface FlameStateInfo {
  label: string;
  color: string;
  description: string;
  filter: string;
}

export interface SimulatorConditions {
  o: number;   // Oxygen percentage (0-100)
  p: number;   // Pressure in atm (0.1 - 3.0)
  t: number;   // Temperature in °C (-20 to 200)
  v: number;   // Ventilation percentage (0-100)
  pu: boolean; // Pressure unknown flag
}

export type GravityLevel = 0 | 0.16 | 1;

export interface FlameParticle {
  x: number;
  y: number;
  vx: number;
  vy: number;
  l: number;
}
