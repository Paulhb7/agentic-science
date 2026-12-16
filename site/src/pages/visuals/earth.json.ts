import type { APIRoute } from 'astro';
import { ditherImage, earthPhoto } from '../../lib/dither';

/** Hero fallback: the Artemis II crescent Earth (NASA, public domain) as dithered cells, drawn on a canvas. */
export const GET: APIRoute = async () => {
  const cells = await ditherImage(earthPhoto(), 104, { colours: 7, floor: 0.05, fade: 0.34, brightness: 1.25, saturation: 1.5 });
  return new Response(JSON.stringify(cells), { headers: { 'Content-Type': 'application/json' } });
};
