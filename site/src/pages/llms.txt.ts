import type { APIRoute } from 'astro';
import { text } from '../lib/api';
import { llmsTxt } from '../lib/prompts';
import { getChallenges, getDomains, getFindings } from '../lib/registry';

export const GET: APIRoute = () => text(llmsTxt(getDomains(), getFindings(), getChallenges()));
