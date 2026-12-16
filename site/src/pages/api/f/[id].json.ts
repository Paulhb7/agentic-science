import type { APIRoute, GetStaticPaths } from 'astro';
import { findingJson, json } from '../../../lib/api';
import { getFinding, getFindings } from '../../../lib/registry';

export const getStaticPaths: GetStaticPaths = () => getFindings().map((f) => ({ params: { id: f.id } }));

export const GET: APIRoute = ({ params }) => json(findingJson(getFinding(params.id!)!));
