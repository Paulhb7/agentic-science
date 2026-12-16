import type { APIRoute, GetStaticPaths } from 'astro';
import { cellsToPng, ditherImage, domainPhoto, earthPhoto, proceduralSubject } from '../../lib/dither';
import { getDomains } from '../../lib/registry';

/** One dithered image per domain: a public-domain photo when prepared, else a procedural subject. */
export const getStaticPaths: GetStaticPaths = () => [
  ...getDomains().map((d) => ({ params: { name: `domain-${d.slug}` }, props: { slug: d.slug, icon: d.icon } })),
  { params: { name: 'earth' }, props: { slug: 'earth', photo: earthPhoto() } },
];

export const GET: APIRoute = async ({ props }) => {
  const { slug, icon, photo } = props as { slug: string; icon?: string; photo?: string };
  const src = photo ?? domainPhoto(slug) ?? (await proceduralSubject(slug, icon));
  const cells = await ditherImage(src, 46, { colours: 9, floor: 0.07, fade: 0.32 });
  return new Response(new Uint8Array(await cellsToPng(cells, 5, 1)), { headers: { 'Content-Type': 'image/png' } });
};
