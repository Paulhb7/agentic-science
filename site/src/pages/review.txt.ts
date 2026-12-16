import type { APIRoute } from 'astro';
import { text } from '../lib/api';
import { reviewPrompt } from '../lib/prompts';

export const GET: APIRoute = () => text(reviewPrompt());
