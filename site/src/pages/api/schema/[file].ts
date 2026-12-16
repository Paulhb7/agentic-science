import fs from 'node:fs';
import path from 'node:path';
import type { APIRoute, GetStaticPaths } from 'astro';
import { PATHS } from '../../../lib/config';

/** Copies every schema/*.schema.json from the repository (source of truth) verbatim. */
export const getStaticPaths: GetStaticPaths = () => {
  if (!fs.existsSync(PATHS.schemaDir)) return [];
  return fs
    .readdirSync(PATHS.schemaDir)
    .filter((f) => f.endsWith('.schema.json'))
    .map((file) => ({ params: { file } }));
};

export const GET: APIRoute = ({ params }) =>
  new Response(fs.readFileSync(path.join(PATHS.schemaDir, params.file!)), {
    headers: { 'Content-Type': 'application/schema+json' },
  });
