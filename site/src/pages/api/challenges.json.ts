import type { APIRoute } from 'astro';
import { NAME } from '../../lib/config';
import { abs } from '../../lib/format';
import { API_VERSION, challengeJson, json } from '../../lib/api';
import { getChallenges } from '../../lib/registry';

export const GET: APIRoute = () => {
  const challenges = getChallenges();
  return json({
    api_version: API_VERSION,
    registry: NAME,
    generated_at: new Date().toISOString(),
    count: challenges.length,
    submit: abs('submit.txt'),
    challenges: challenges.map(challengeJson),
  });
};
