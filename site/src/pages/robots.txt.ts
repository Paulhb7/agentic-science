import type { APIRoute } from 'astro';
import { text } from '../lib/api';
import { abs } from '../lib/format';

export const GET: APIRoute = () => text(`User-agent: *\nAllow: /\n\n# Instructions for language models: ${abs('llms.txt')}\n`);
