import type { APIRoute } from 'astro';
import { NAME } from '../../lib/config';
import { abs } from '../../lib/format';
import { API_VERSION, findingSummaryJson, json } from '../../lib/api';
import { getDomains, getFindings } from '../../lib/registry';

export const GET: APIRoute = () => {
  const findings = getFindings();
  return json({
    api_version: API_VERSION,
    registry: NAME,
    generated_at: new Date().toISOString(),
    count: findings.length,
    schema: abs('api/schema/finding.schema.json'),
    submit: abs('submit.txt'),
    domains: getDomains().map((d) => ({
      slug: d.slug,
      name: d.name,
      description: d.description,
      verifier: d.verifier,
      sensitive: d.sensitive,
      policy: d.policy ?? null,
      url: abs(`domain/${d.slug}/`),
      count: findings.filter((f) => f.domain === d.slug).length,
    })),
    findings: findings.map(findingSummaryJson),
  });
};
