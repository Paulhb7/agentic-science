/**
 * Build-time "dither" look: a photo reduced to a grid of small square colour cells with a
 * reduced, error-diffused palette, fading to nothing in the shadows (ordered Bayer threshold).
 * Original code, MIT.
 */
import fs from 'node:fs';
import path from 'node:path';
import sharp from 'sharp';
import { SITE_DIR } from './config';
import { seedOf } from './ascii-core';

export interface Cells {
  cols: number;
  rows: number;
  /** Palette as hex colours. */
  palette: string[];
  /** One character per cell, row-major: '.' = empty, '0'..'9' = palette index. */
  cells: string;
}

const BAYER4 = [
  [0, 8, 2, 10],
  [12, 4, 14, 6],
  [3, 11, 1, 9],
  [15, 7, 13, 5],
];

export interface DitherOptions {
  colours?: number;
  /** Luminance below which cells start to disappear. */
  floor?: number;
  /** Range over which the Bayer threshold fades cells in. */
  fade?: number;
  brightness?: number;
  saturation?: number;
}

const cache = new Map<string, Promise<Cells>>();

export function ditherImage(input: string | Buffer, cols: number, opts: DitherOptions = {}): Promise<Cells> {
  const key = typeof input === 'string' ? `${input}:${cols}:${JSON.stringify(opts)}` : '';
  const hit = key && cache.get(key);
  if (hit) return hit;
  const p = (async () => {
    const { colours = 7, floor = 0.06, fade = 0.3, brightness = 1.1, saturation = 1.25 } = opts;
    const meta = await sharp(input).metadata();
    const rows = Math.max(1, Math.round((cols * (meta.height ?? 1)) / (meta.width ?? 1)));
    const base = sharp(input).flatten({ background: '#000' }).normalise({ lower: 1, upper: 99.5 }).modulate({ brightness, saturation }).resize(cols, rows, { fit: 'fill' });
    const lum = await base.clone().grayscale().raw().toBuffer();
    const quant = await base.clone().png({ palette: true, colours, dither: 1 }).toBuffer();
    const rgb = await sharp(quant).removeAlpha().raw().toBuffer();
    const palette: string[] = [];
    let cells = '';
    for (let j = 0; j < rows; j++) {
      for (let i = 0; i < cols; i++) {
        const k = j * cols + i;
        const l = lum[k] / 255;
        const th = floor + (BAYER4[j & 3][i & 3] / 16) * fade;
        if (l < th) {
          cells += '.';
          continue;
        }
        const hex = '#' + [rgb[k * 3], rgb[k * 3 + 1], rgb[k * 3 + 2]].map((v) => v.toString(16).padStart(2, '0')).join('');
        let idx = palette.indexOf(hex);
        if (idx < 0) {
          if (palette.length >= 10) {
            // keep at most 10 entries: snap to the closest existing colour
            idx = closest(palette, hex);
          } else {
            palette.push(hex);
            idx = palette.length - 1;
          }
        }
        cells += String(idx);
      }
    }
    return { cols, rows, palette, cells };
  })();
  if (key) cache.set(key, p);
  return p;
}

function closest(palette: string[], hex: string): number {
  const c = (h: string) => [1, 3, 5].map((o) => parseInt(h.slice(o, o + 2), 16));
  const [r, g, b] = c(hex);
  let best = 0;
  let bd = Infinity;
  palette.forEach((p, i) => {
    const [pr, pg, pb] = c(p);
    const d = (pr - r) ** 2 + (pg - g) ** 2 + (pb - b) ** 2;
    if (d < bd) {
      bd = d;
      best = i;
    }
  });
  return best;
}

/** Draw cells as squares with a gap, on transparent background. */
export async function cellsToPng(d: Cells, cell = 5, gap = 1): Promise<Buffer> {
  const W = d.cols * cell;
  const H = d.rows * cell;
  const buf = Buffer.alloc(W * H * 4);
  const pal = d.palette.map((h) => [1, 3, 5].map((o) => parseInt(h.slice(o, o + 2), 16)));
  for (let j = 0; j < d.rows; j++) {
    for (let i = 0; i < d.cols; i++) {
      const ch = d.cells[j * d.cols + i];
      if (ch === '.') continue;
      const [r, g, b] = pal[Number(ch)];
      for (let y = 0; y < cell - gap; y++) {
        let o = ((j * cell + y) * W + i * cell) * 4;
        for (let x = 0; x < cell - gap; x++) {
          buf[o] = r;
          buf[o + 1] = g;
          buf[o + 2] = b;
          buf[o + 3] = 255;
          o += 4;
        }
      }
    }
  }
  return sharp(buf, { raw: { width: W, height: H, channels: 4 } }).png({ compressionLevel: 9, palette: true }).toBuffer();
}

// ------------------------------------------------------------------ sources

const VISUALS = () => path.join(SITE_DIR, 'src', 'visuals');

/** Public-domain photo for a domain if one was prepared (scripts/prepare-visuals.mjs), else undefined. */
export function domainPhoto(slug: string): string | undefined {
  const f = path.join(VISUALS(), `${slug}.webp`);
  return fs.existsSync(f) ? f : undefined;
}

export const earthPhoto = () => path.join(VISUALS(), 'earth.webp');

/**
 * Procedural subject (original SVG drawings, rendered by sharp) for domains without a
 * public-domain photo. Chosen by the domain's icon keyword so new domains still get one.
 */
export async function proceduralSubject(slug: string, icon?: string): Promise<Buffer> {
  const seed = seedOf(slug);
  const rnd = mulberry(seed);
  const S = 480;
  let body = '';
  const defs = `<defs>
    <radialGradient id="sph" cx="35%" cy="30%" r="70%"><stop offset="0" stop-color="#fff"/><stop offset=".35" stop-color="#9cc6ff"/><stop offset="1" stop-color="#0a1f55"/></radialGradient>
    <radialGradient id="sph2" cx="35%" cy="30%" r="70%"><stop offset="0" stop-color="#fff"/><stop offset=".4" stop-color="#ffd2a1"/><stop offset="1" stop-color="#3b1a0a"/></radialGradient>
    <radialGradient id="glow" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#cfe3ff"/><stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient>
  </defs>`;
  switch (icon) {
    case 'sigma': {
      // Mandelbrot set, computed directly (mathematics)
      return mandelbrot(S);
    }
    case 'dna': {
      for (let k = 0; k < 64; k++) {
        const y = 20 + k * 7;
        const a = k * 0.32;
        const x1 = 240 + Math.sin(a) * 120;
        const x2 = 240 - Math.sin(a) * 120;
        const front = Math.cos(a) > 0;
        if (k % 2 === 0) body += `<line x1="${x1}" y1="${y}" x2="${x2}" y2="${y}" stroke="#4a78c8" stroke-width="3" opacity=".7"/>`;
        body += `<circle cx="${x1}" cy="${y}" r="${front ? 13 : 8}" fill="url(#sph)" opacity="${front ? 1 : 0.55}"/>`;
        body += `<circle cx="${x2}" cy="${y}" r="${front ? 8 : 13}" fill="url(#sph2)" opacity="${front ? 0.55 : 1}"/>`;
      }
      break;
    }
    case 'flask': {
      const atoms: [number, number, number][] = [];
      for (let k = 0; k < 14; k++) atoms.push([90 + rnd() * 300, 90 + rnd() * 300, 18 + rnd() * 26]);
      atoms.forEach(([x, y], i) => {
        const [x2, y2] = atoms[(i + 1) % atoms.length];
        body += `<line x1="${x}" y1="${y}" x2="${x2}" y2="${y2}" stroke="#6f8fc7" stroke-width="7" opacity=".6"/>`;
      });
      atoms.forEach(([x, y, r], i) => (body += `<circle cx="${x}" cy="${y}" r="${r}" fill="url(#${i % 3 ? 'sph' : 'sph2'})"/>`));
      break;
    }
    case 'chip':
    case 'cpu': {
      body += `<rect x="140" y="140" width="200" height="200" fill="url(#sph)" opacity=".9"/>`;
      for (let k = 0; k < 10; k++) {
        const o = 150 + k * 20;
        const len = 60 + rnd() * 80;
        body += `<path d="M${o} 140 V${140 - len} h${(rnd() - 0.5) * 60}" stroke="#9cc6ff" stroke-width="4" fill="none"/>`;
        body += `<path d="M${o} 340 V${340 + len} h${(rnd() - 0.5) * 60}" stroke="#9cc6ff" stroke-width="4" fill="none"/>`;
        body += `<path d="M140 ${o} H${140 - len}" stroke="#4a78c8" stroke-width="4"/><path d="M340 ${o} H${340 + len}" stroke="#4a78c8" stroke-width="4"/>`;
      }
      break;
    }
    case 'network': {
      const layers = [4, 7, 7, 3];
      const pts = layers.map((n, li) => Array.from({ length: n }, (_, k) => [70 + li * 113, 240 + (k - (n - 1) / 2) * 56]));
      for (let li = 0; li < pts.length - 1; li++)
        for (const [x1, y1] of pts[li]) for (const [x2, y2] of pts[li + 1]) body += `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="#5f86d6" stroke-width="${1 + rnd() * 3}" opacity="${0.3 + rnd() * 0.6}"/>`;
      pts.flat().forEach(([x, y]) => (body += `<circle cx="${x}" cy="${y}" r="16" fill="url(#sph)"/>`));
      break;
    }
    case 'brain': {
      const branch = (x: number, y: number, a: number, len: number, w: number, d: number): void => {
        if (d === 0 || len < 6) return;
        const x2 = x + Math.cos(a) * len;
        const y2 = y + Math.sin(a) * len;
        body += `<line x1="${x}" y1="${y}" x2="${x2}" y2="${y2}" stroke="#a9c9ff" stroke-width="${w}" stroke-linecap="round"/>`;
        branch(x2, y2, a - 0.3 - rnd() * 0.4, len * 0.78, w * 0.7, d - 1);
        branch(x2, y2, a + 0.3 + rnd() * 0.4, len * 0.74, w * 0.7, d - 1);
      };
      for (let k = 0; k < 6; k++) branch(240, 240, (k / 6) * Math.PI * 2 + rnd() * 0.5, 62, 7, 6);
      body += `<circle cx="240" cy="240" r="38" fill="url(#sph)"/>`;
      break;
    }
    default: {
      // contour rings, for anything else (open, future domains)
      for (let k = 18; k > 0; k--) {
        const r = k * 13 + rnd() * 6;
        body += `<ellipse cx="${240 + rnd() * 20}" cy="${240 + rnd() * 20}" rx="${r}" ry="${r * (0.7 + rnd() * 0.3)}" fill="none" stroke="#9cc6ff" stroke-width="${2 + (k % 3)}" opacity="${0.25 + (1 - k / 18) * 0.75}"/>`;
      }
      body += `<circle cx="240" cy="240" r="60" fill="url(#glow)"/>`;
    }
  }
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${S}" height="${S}" viewBox="0 0 ${S} ${S}"><rect width="${S}" height="${S}" fill="#000"/>${defs}${body}</svg>`;
  return sharp(Buffer.from(svg)).png().toBuffer();
}

function mandelbrot(S: number): Promise<Buffer> {
  const buf = Buffer.alloc(S * S * 3);
  for (let j = 0; j < S; j++)
    for (let i = 0; i < S; i++) {
      const cx = -0.62 + (i / S - 0.5) * 2.7;
      const cy = (j / S - 0.5) * 2.7;
      let x = 0;
      let y = 0;
      let n = 0;
      while (x * x + y * y < 4 && n < 160) {
        const t = x * x - y * y + cx;
        y = 2 * x * y + cy;
        x = t;
        n++;
      }
      // interior bright, exterior fading with escape time: reads as the classic silhouette
      const v = n >= 160 ? 0.85 : Math.pow(n / 160, 0.45) * 0.9;
      const o = (j * S + i) * 3;
      buf[o] = Math.round(255 * Math.pow(v, 1.6));
      buf[o + 1] = Math.round(255 * Math.pow(v, 1.1));
      buf[o + 2] = Math.round(255 * Math.min(1, v * 1.3));
    }
  return sharp(buf, { raw: { width: S, height: S, channels: 3 } }).png().toBuffer();
}

function mulberry(a: number) {
  return () => {
    a |= 0;
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
