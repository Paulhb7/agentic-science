import type { APIRoute } from 'astro';
import { text } from '../lib/api';
import { submitPrompt } from '../lib/prompts';
import { getDomains } from '../lib/registry';

export const GET: APIRoute = () => text(submitPrompt(getDomains()));
