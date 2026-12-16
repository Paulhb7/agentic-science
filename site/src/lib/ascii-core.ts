/**
 * Pure ASCII rendering helpers shared by the build (Node) and the browser (hero animation).
 * Luminance in [0, 1] is mapped to a density ramp. Original code, MIT.
 */

/** Dark-to-bright ramp for light text on a dark background. */
export const RAMP = ' .`:-=+*cox%#@';

export function toChar(l: number, ramp = RAMP): string {
  const v = l <= 0 ? 0 : l >= 1 ? 1 : l;
  return ramp[Math.min(ramp.length - 1, Math.floor(v * ramp.length))];
}

/** Deterministic hash in [0, 1). */
export function hash2(x: number, y: number, s = 0): number {
  let h = (x * 374761393 + y * 668265263 + s * 2147483647) | 0;
  h = Math.imul(h ^ (h >>> 13), 1274126177);
  return ((h ^ (h >>> 16)) >>> 0) / 4294967296;
}

export function seedOf(text: string): number {
  let h = 2166136261;
  for (let i = 0; i < text.length; i++) h = Math.imul(h ^ text.charCodeAt(i), 16777619);
  return (h >>> 0) % 100000;
}

/**
 * A two-armed spiral galaxy seen at an angle, with a bright core and a sparse star field.
 * `t` rotates the arms (radians). Character cells are about twice as tall as wide.
 */
export function galaxyFrame(cols: number, rows: number, t = 0, seed = 7): string {
  const out: string[] = [];
  const tilt = 0.42;
  for (let j = 0; j < rows; j++) {
    let line = '';
    for (let i = 0; i < cols; i++) {
      const x = ((i / (cols - 1)) * 2 - 1) / 1.35;
      const y = (((j / (rows - 1)) * 2 - 1) * (rows / cols) * 2.05) / 1.35;
      // rotate the disc in the sky plane, then foreshorten it
      const c = Math.cos(-0.45);
      const s = Math.sin(-0.45);
      const xr = x * c - y * s;
      const yr = (x * s + y * c) / tilt;
      const r = Math.sqrt(xr * xr + yr * yr) + 1e-6;
      const th = Math.atan2(yr, xr);
      const arm = 0.5 + 0.5 * Math.cos(2 * (th + t) - Math.log(r) * 4.2);
      const disc = Math.exp(-r * 2.4);
      const core = Math.exp(-r * r * 26);
      const dust = hash2(i, j, seed) * 0.18;
      let l = disc * (0.3 + 1.25 * Math.pow(arm, 2)) * (0.9 + dust) * 1.2 + core * 1.2;
      // background stars
      const st = hash2(i, j, seed + 101);
      if (st > 0.975) l = Math.max(l, 0.12 + (st - 0.975) * 14);
      line += toChar(l);
    }
    out.push(line);
  }
  return out.join('\n');
}

export type PatternKind = 'rings' | 'waves' | 'spiral' | 'lattice' | 'dunes' | 'field' | 'helix' | 'orbits';
const KINDS: PatternKind[] = ['rings', 'waves', 'spiral', 'lattice', 'dunes', 'field', 'helix', 'orbits'];

/** Procedural texture used for domain tiles and findings without an image. */
export function patternFrame(seedText: string, cols: number, rows: number, kind?: PatternKind): string {
  const seed = seedOf(seedText);
  const k = kind ?? KINDS[seed % KINDS.length];
  const fx = 0.6 + (seed % 7) * 0.12;
  const cx = 0.3 + ((seed >> 3) % 5) * 0.1;
  const cy = 0.35 + ((seed >> 5) % 4) * 0.1;
  const out: string[] = [];
  for (let j = 0; j < rows; j++) {
    let line = '';
    for (let i = 0; i < cols; i++) {
      const x = i / cols;
      const y = (j / rows) * (rows / cols) * 2;
      const dx = x - cx;
      const dy = y - cy * (rows / cols) * 2;
      const r = Math.sqrt(dx * dx + dy * dy);
      let l = 0;
      switch (k) {
        case 'rings':
          l = 0.5 + 0.5 * Math.cos(r * 60 * fx);
          l *= Math.exp(-r * 2.2);
          break;
        case 'waves':
          l = 0.5 + 0.5 * Math.sin(x * 22 * fx + Math.sin(y * 9) * 2.4 + y * 6);
          l *= 0.45 + 0.55 * (1 - y / ((rows / cols) * 2 + 0.01));
          break;
        case 'spiral': {
          const th = Math.atan2(dy, dx);
          l = (0.5 + 0.5 * Math.cos(th * 2 - Math.log(r + 0.02) * 5 * fx)) * Math.exp(-r * 3);
          break;
        }
        case 'lattice':
          l = Math.pow(Math.abs(Math.sin(x * 40 * fx)) * Math.abs(Math.sin(y * 40 * fx)), 0.6) * (0.4 + 0.6 * hash2(i >> 2, j >> 1, seed));
          break;
        case 'dunes':
          l = 0.5 + 0.5 * Math.sin(x * 14 * fx + Math.sin(x * 5 + seed) * 2 + y * 18);
          l = Math.pow(l, 3);
          break;
        case 'field':
          l = hash2(i, j, seed) > 0.9 ? 0.4 + hash2(j, i, seed) * 0.6 : hash2(i, j, seed + 1) * 0.12;
          break;
        case 'helix': {
          const v = j / Math.max(1, rows - 1);
          const a = 0.5 + 0.38 * Math.sin(x * 16 * fx);
          const b = 0.5 - 0.38 * Math.sin(x * 16 * fx);
          l = Math.exp(-Math.pow((v - a) * 5, 2)) + Math.exp(-Math.pow((v - b) * 5, 2));
          if (Math.abs(Math.sin(x * 16 * fx * 2)) < 0.2 && v > Math.min(a, b) && v < Math.max(a, b)) l = Math.max(l, 0.35);
          l *= 0.85;
          break;
        }
        case 'orbits':
          l = Math.max(0, 1 - Math.abs(r * 9 * fx - Math.round(r * 9 * fx)) * 6) * Math.exp(-r * 1.5) * 0.9 + Math.exp(-r * r * 400);
          break;
      }
      l += hash2(i, j, seed + 7) * 0.06;
      line += toChar(l);
    }
    out.push(line);
  }
  return out.join('\n');
}

/** Map an icon keyword (domains/*.yml) to a texture so related domains look alike. */
export function kindForIcon(icon?: string): PatternKind | undefined {
  const map: Record<string, PatternKind> = {
    telescope: 'field', sigma: 'lattice', satellite: 'dunes', globe: 'dunes', dna: 'helix', flask: 'rings',
    atom: 'orbits', chip: 'lattice', cpu: 'lattice', network: 'field', brain: 'waves', leaf: 'waves', book: 'lattice', compass: 'spiral',
  };
  return icon ? map[icon] : undefined;
}
