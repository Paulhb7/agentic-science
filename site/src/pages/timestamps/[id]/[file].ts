import fs from 'node:fs';
import type { APIRoute, GetStaticPaths } from 'astro';
import { proofFiles } from '../../../lib/timestamps';

/** OpenTimestamps proofs from ../timestamps/<id>/<sha256>.ots, served for download. */
export const getStaticPaths: GetStaticPaths = () => proofFiles().map((p) => ({ params: { id: p.id, file: p.file }, props: { abs: p.abs } }));

export const GET: APIRoute = ({ props }) =>
  new Response(new Uint8Array(fs.readFileSync(props.abs as string)), { headers: { 'Content-Type': 'application/octet-stream' } });
