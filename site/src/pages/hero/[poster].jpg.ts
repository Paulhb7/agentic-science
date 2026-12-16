import { execFileSync } from 'node:child_process';
import type { APIRoute, GetStaticPaths } from 'astro';
import { heroPosterSupplied, heroVideo } from '../../lib/hero';

/** Poster frame for public/hero/hero.mp4, extracted with ffmpeg at build time (only when the video exists and no poster was supplied). */
export const getStaticPaths: GetStaticPaths = () => (heroVideo() && !heroPosterSupplied() ? [{ params: { poster: 'hero-poster' } }] : []);

export const GET: APIRoute = () => {
  const jpg = execFileSync('ffmpeg', ['-v', 'error', '-ss', '0.5', '-i', heroVideo()!, '-frames:v', '1', '-q:v', '3', '-f', 'image2pipe', '-vcodec', 'mjpeg', '-'], {
    maxBuffer: 64 * 1024 * 1024,
  });
  return new Response(new Uint8Array(jpg), { headers: { 'Content-Type': 'image/jpeg' } });
};
