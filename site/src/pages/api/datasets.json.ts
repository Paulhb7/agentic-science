import type { APIRoute } from 'astro';
import { NAME } from '../../lib/config';
import { abs } from '../../lib/format';
import { API_VERSION, json } from '../../lib/api';
import { getDatasets, getDomain } from '../../lib/registry';

export const GET: APIRoute = () => {
  const datasets = getDatasets();
  return json({
    api_version: API_VERSION,
    registry: NAME,
    generated_at: new Date().toISOString(),
    count: datasets.length,
    datasets: datasets.map((d) => ({
      id: d.id,
      name: d.name,
      domain: d.domain,
      domain_name: getDomain(d.domain)?.name ?? d.domain,
      provider: d.provider ?? null,
      url: d.url ?? null,
      access: d.access ?? null,
      licence: d.licence ?? null,
      size: d.size ?? null,
      description: d.description ?? null,
      tags: d.tags,
      challenges: d.challenges.map((c) => ({ id: c.id, title: c.title, url: abs(`c/${c.id}/`) })),
      findings: d.findings.map((f) => ({ id: f.id, title: f.title, url: abs(`f/${f.id}/`) })),
      page: abs(`datasets/#${d.id}`),
    })),
  });
};
