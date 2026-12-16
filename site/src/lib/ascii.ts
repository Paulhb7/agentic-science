/** Build-time ASCII renderings of finding images (sharp), with a procedural fallback. */
import path from 'node:path';
import fs from 'node:fs';
import sharp from 'sharp';
import { RAMP, kindForIcon, patternFrame } from './ascii-core';
import { getDomain, type Finding } from './registry';

const cache = new Map<string, Promise<string>>();

/**
 * Render an image file as ASCII. Light backgrounds (plots, cutouts on white) are inverted so the
 * content stays bright on the dark page; contrast is stretched between the 2nd and 99th percentiles.
 */
export function imageToAscii(file: string, cols: number, rows: number): Promise<string> {
  const key = `${file}:${cols}x${rows}`;
  let p = cache.get(key);
  if (!p) {
    p = (async () => {
      const { data } = await sharp(file).flatten({ background: '#000' }).resize(cols, rows, { fit: 'cover', position: 'centre' }).grayscale().raw().toBuffer({ resolveWithObject: true });
      const n = cols * rows;
      const vals = new Float32Array(n);
      let sum = 0;
      for (let k = 0; k < n; k++) {
        vals[k] = data[k] / 255;
        sum += vals[k];
      }
      const invert = sum / n > 0.5;
      if (invert) for (let k = 0; k < n; k++) vals[k] = 1 - vals[k];
      const sorted = Array.from(vals).sort((a, b) => a - b);
      const lo = sorted[Math.floor(n * 0.02)];
      const hi = Math.max(lo + 0.05, sorted[Math.floor(n * 0.99)]);
      const lines: string[] = [];
      for (let j = 0; j < rows; j++) {
        let line = '';
        for (let i = 0; i < cols; i++) {
          const v = Math.min(1, Math.max(0, (vals[j * cols + i] - lo) / (hi - lo)));
          line += RAMP[Math.min(RAMP.length - 1, Math.floor(Math.pow(v, 0.9) * RAMP.length))];
        }
        lines.push(line);
      }
      return lines.join('\n');
    })().catch((e) => {
      console.warn(`[ascii] cannot render ${file}: ${(e as Error).message}`);
      return '';
    });
    cache.set(key, p);
  }
  return p;
}

/** First image of a finding as ASCII, or a procedural texture seeded by its id and domain. */
export async function findingAscii(f: Finding, cols: number, rows: number): Promise<{ text: string; fromImage: boolean }> {
  const img = f.images[0];
  if (img) {
    const file = path.join(f.assetDir, img.path.replace(/^\.?\/+/, ''));
    if (file.startsWith(f.assetDir) && fs.existsSync(file)) {
      const text = await imageToAscii(file, cols, rows);
      if (text) return { text, fromImage: true };
    }
  }
  const d = getDomain(f.domain);
  return { text: patternFrame(f.id, cols, rows, kindForIcon(d?.icon)), fromImage: false };
}
