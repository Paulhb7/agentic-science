import fs from 'node:fs';
import path from 'node:path';
import { SITE_DIR } from './config';

/** Absolute path of the optional hero video (site/public/hero/hero.mp4), if present. */
export function heroVideo(): string | undefined {
  if (process.env.HERO_VIDEO === '0') return undefined; // force the dithered Earth fallback
  const f = path.join(SITE_DIR, 'public', 'hero', 'hero.mp4');
  return fs.existsSync(f) ? f : undefined;
}

/** True when a poster frame was supplied next to the video (then the build does not extract one). */
export function heroPosterSupplied(): boolean {
  return fs.existsSync(path.join(SITE_DIR, 'public', 'hero', 'hero-poster.jpg'));
}

/** True when a WebM version of the hero video exists (served before the MP4). */
export function heroWebm(): boolean {
  return fs.existsSync(path.join(SITE_DIR, 'public', 'hero', 'hero.webm'));
}
