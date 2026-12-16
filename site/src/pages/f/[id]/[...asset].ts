import fs from 'node:fs';
import type { APIRoute, GetStaticPaths } from 'astro';
import { findingAssets, getFindings } from '../../../lib/registry';

/** Serves finding assets (images/, reproduce/, lean/) next to the finding page: /f/<id>/<path>. */
export const getStaticPaths: GetStaticPaths = () =>
  getFindings().flatMap((f) =>
    findingAssets(f).map((a) => ({ params: { id: f.id, asset: a.rel }, props: { abs: a.abs } })),
  );

export const GET: APIRoute = ({ props }) => new Response(fs.readFileSync(props.abs as string));
