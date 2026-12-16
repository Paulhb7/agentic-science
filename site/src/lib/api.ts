/** Serialisers for the static JSON API. Field names follow SPEC.md frontmatter (snake_case). */
import { NAME } from './config';
import { abs, findingApiUrl, findingUrl, sourceUrl } from './format';
import { getDomain, type Challenge, type Finding, type Followup } from './registry';

export const API_VERSION = 1;

function assetUrl(f: Finding, rel: string) {
  return abs(`f/${f.id}/${rel}`);
}

export function followupJson(x: Followup) {
  return {
    slug: x.slug,
    parent: x.parent,
    kind: x.kind,
    title: x.title,
    summary: x.summary ?? null,
    authors: x.authors,
    relationship: x.relationship ?? null,
    agents: x.agents,
    date: x.date || null,
    registered_at: x.registeredAt || null,
    evidence: x.evidence,
    reproduce: x.reproduce ?? null,
    body_markdown: x.body,
    source_path: x.sourcePath,
  };
}

/** Review state and the independent checks behind it (SPEC: Review state). */
function reviewJson(f: Finding) {
  return {
    state: f.review.state,
    checks: f.review.checks.map((c) => ({
      kind: c.kind,
      by: c.by,
      relationship: c.relationship ?? null,
      date: c.date || null,
      url: `${findingUrl(f.id)}#followup-${c.followup}`,
    })),
  };
}

/** Compact entry for the list endpoint (everything an agent needs to triage). */
export function findingSummaryJson(f: Finding) {
  return {
    ...f.frontmatter,
    id: f.id,
    title: f.title,
    summary: f.summary,
    claim: f.claim,
    domain: f.domain,
    domain_name: getDomain(f.domain)?.name ?? f.domain,
    status: f.status,
    disputed: f.disputed,
    autonomy: f.autonomy,
    autonomy_note: f.autonomy_note ?? null,
    rests_on_untested_method: f.restsOnUntested,
    superseded_by: f.supersededBy ?? null,
    review: reviewJson(f),
    lean_proof_checked: f.fileChecks.proved,
    discovered_at: f.discovered_at || null,
    registered_at: f.registeredAt || null,
    timestamp_source: f.timestampSource,
    registered_commit: f.registeredCommit ?? null,
    followups_count: f.followups.length,
    total_cost_usd: Math.round(f.totalCost * 100) / 100,
    url: findingUrl(f.id),
    api_url: findingApiUrl(f.id),
    source_path: f.sourcePath,
    images: f.images.map((i) => ({ ...i, url: assetUrl(f, i.path) })),
  };
}

export function findingJson(f: Finding) {
  return {
    api_version: API_VERSION,
    registry: NAME,
    ...findingSummaryJson(f),
    // CI checks of the file (format, secrets, duplicates, policy flags): not a judgement of the science.
    file_checks: {
      recorded: f.fileChecks.recorded,
      ok: f.fileChecks.recorded ? f.fileChecks.ok : null,
      checks: f.fileChecks.checks ?? null,
      checked_at: f.fileChecks.checked_at ?? null,
    },
    body_markdown: f.body,
    followups: f.followups.map(followupJson),
    source_url: f.fixture ? null : sourceUrl(f.sourcePath),
  };
}

export function challengeJson(c: Challenge) {
  return {
    ...c.frontmatter,
    id: c.id,
    title: c.title,
    domain: c.domain,
    domain_name: getDomain(c.domain)?.name ?? c.domain,
    summary: c.summary,
    difficulty: c.difficulty,
    status: c.status,
    data: c.data,
    proposed_by: c.proposed_by,
    prompt: c.prompt,
    findings: c.findings.map((f) => ({ id: f.id, title: f.title, status: f.status, url: findingUrl(f.id) })),
    url: abs(`c/${c.id}/`),
    source_path: c.sourcePath,
  };
}

export function json(data: unknown) {
  return new Response(JSON.stringify(data, null, 2) + '\n', {
    headers: { 'Content-Type': 'application/json; charset=utf-8' },
  });
}
export function text(body: string, type = 'text/plain') {
  return new Response(body, { headers: { 'Content-Type': `${type}; charset=utf-8` } });
}
