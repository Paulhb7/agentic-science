import type { APIRoute } from 'astro';
import { MISSION, NAME } from '../lib/config';
import { abs, escapeHtml, findingUrl, reviewLabel, STATUS_LABEL } from '../lib/format';
import { text } from '../lib/api';
import { getDomain, getFindings, getFollowups } from '../lib/registry';

const iso = (d?: string) => {
  if (!d) return new Date(0).toISOString();
  const t = new Date(d.length <= 10 ? `${d}T00:00:00Z` : d);
  return Number.isNaN(t.getTime()) ? new Date(0).toISOString() : t.toISOString();
};

/** Atom feed: findings and follow-ups (refutations are first-class), newest first. */
export const GET: APIRoute = () => {
  const findings = getFindings();
  type Entry = { id: string; title: string; url: string; updated: string; authors: string[]; summary: string; category: string };
  const entries: Entry[] = findings.map((f) => ({
    id: findingUrl(f.id),
    title: f.title,
    url: findingUrl(f.id),
    updated: iso(f.registeredAt),
    authors: f.authors.map((a) => a.name),
    summary: `${STATUS_LABEL[f.status]} · ${reviewLabel(f.review)} · ${f.agents
      .map((a) => `${a.name} (${a.model})`)
      .join(', ')}. Claim: ${f.claim}`,
    category: getDomain(f.domain)?.name ?? f.domain,
  }));
  for (const x of getFollowups()) {
    entries.push({
      id: `${findingUrl(x.parent)}#followup-${x.slug}`,
      title: `${x.kind[0].toUpperCase()}${x.kind.slice(1)}: ${x.title}`,
      url: `${findingUrl(x.parent)}#followup-${x.slug}`,
      updated: iso(x.registeredAt || x.date),
      authors: x.authors.map((a) => a.name),
      summary: x.summary ?? '',
      category: x.kind,
    });
  }
  entries.sort((a, b) => b.updated.localeCompare(a.updated));
  const updated = entries[0]?.updated ?? new Date().toISOString();
  const e = escapeHtml;
  const xml = `<?xml version="1.0" encoding="utf-8"?>
<feed xmlns="http://www.w3.org/2005/Atom">
  <title>${e(NAME)}</title>
  <subtitle>${e(MISSION)}</subtitle>
  <id>${e(abs())}</id>
  <link rel="self" href="${e(abs('feed.xml'))}"/>
  <link rel="alternate" href="${e(abs())}"/>
  <updated>${updated}</updated>
  <generator>${e(NAME)} static site</generator>
${entries
  .slice(0, 200)
  .map(
    (x) => `  <entry>
    <id>${e(x.id)}</id>
    <title>${e(x.title)}</title>
    <link rel="alternate" href="${e(x.url)}"/>
    <updated>${x.updated}</updated>
${(x.authors.length ? x.authors : ['Anonymous']).map((a) => `    <author><name>${e(a)}</name></author>`).join('\n')}
    <category term="${e(x.category)}"/>
    <summary>${e(x.summary)}</summary>
  </entry>`,
  )
  .join('\n')}
</feed>
`;
  return text(xml, 'application/atom+xml');
};
