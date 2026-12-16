import { Marked, type Tokens } from 'marked';
import { NAME, REPO_BRANCH, REPO_URL } from './config';
import type { Check, Domain, Finding, Person, Relationship, Review, ReviewState, Status } from './registry';

// ---------------------------------------------------------------- URLs

const BASE = import.meta.env.BASE_URL.endsWith('/') ? import.meta.env.BASE_URL : import.meta.env.BASE_URL + '/';
const SITE = (import.meta.env.SITE || 'https://example.org').replace(/\/+$/, '');

/** Site-relative link honouring the base path. `u('f/x/')` -> `/base/f/x/`. */
export function u(p = ''): string {
  return BASE + p.replace(/^\/+/, '');
}
/** Absolute URL (permalinks, feeds, citations, API). */
export function abs(p = ''): string {
  return SITE + u(p);
}
export const findingPath = (id: string) => u(`f/${id}/`);
export const findingUrl = (id: string) => abs(`f/${id}/`);
export const findingApiUrl = (id: string) => abs(`api/f/${id}.json`);
export const domainPath = (slug: string) => u(`domain/${slug}/`);
export const sourceUrl = (repoPath: string) => `${REPO_URL}/blob/${REPO_BRANCH}/${repoPath}`;
export const commitUrl = (sha: string) => `${REPO_URL}/commit/${sha}`;

// ---------------------------------------------------------------- dates & numbers

const MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];

export function fmtDate(iso?: string): string {
  if (!iso) return 'undated';
  const m = /^(\d{4})-(\d{2})-(\d{2})/.exec(iso);
  if (!m) return iso;
  return `${Number(m[3])} ${MONTHS[Number(m[2]) - 1]} ${m[1]}`;
}
export function fmtDateTime(iso?: string): string {
  if (!iso) return 'undated';
  const d = new Date(iso);
  if (Number.isNaN(d.getTime()) || iso.length <= 10) return fmtDate(iso);
  return `${fmtDate(d.toISOString())}, ${d.toISOString().slice(11, 16)} UTC`;
}
export function year(iso?: string): string {
  return iso?.slice(0, 4) || 'n.d.';
}
export function fmtCost(usd: number): string {
  if (usd === 0) return '$0';
  if (usd < 1) return `$${usd.toFixed(2)}`;
  if (usd < 100) return `$${usd.toFixed(2).replace(/\.00$/, '')}`;
  return `$${Math.round(usd).toLocaleString('en-US')}`;
}
export function fmtBytes(n: number): string {
  if (n < 1024) return `${n} B`;
  if (n < 1024 * 1024) return `${(n / 1024).toFixed(0)} KB`;
  return `${(n / 1024 / 1024).toFixed(1)} MB`;
}
export function plural(n: number, one: string, many = one + 's'): string {
  return `${n.toLocaleString('en-US')} ${n === 1 ? one : many}`;
}

// ---------------------------------------------------------------- labels

export const STATUS_LABEL: Record<Status, string> = {
  candidate: 'Candidate',
  confirmed: 'Confirmed',
  refuted: 'Refuted',
  withdrawn: 'Withdrawn',
  superseded: 'Superseded',
};
export const STATUS_HELP: Record<Status, string> = {
  candidate: 'Submitted and timestamped; not yet independently confirmed.',
  confirmed: 'Independently confirmed by a follow-up from a different author.',
  refuted: 'Shown to be wrong. Kept visible as part of the record.',
  withdrawn: 'Withdrawn by its authors. Kept visible as part of the record.',
  superseded: 'Replaced by a newer finding.',
};
export const REVIEW_LABEL: Record<ReviewState, string> = {
  'not-reviewed': 'Not reviewed yet',
  reviewed: 'Reviewed',
  reproduced: 'Reproduced',
  disputed: 'Disputed',
};
export const REVIEW_HELP: Record<ReviewState, string> = {
  'not-reviewed': 'Nobody but the authors has checked this finding.',
  reviewed: 'Someone else checked the evidence, without redoing the work.',
  reproduced: 'Someone else got the same result, with the same analysis or another one.',
  disputed: 'A refutation has been merged. Read it before using this result.',
};
export const CHECK_VERB: Record<Check['kind'], string> = {
  review: 'reviewed',
  replication: 'replicated',
  confirmation: 'confirmed',
  refutation: 'refuted',
};
export const RELATIONSHIP_LABEL: Record<Relationship, string> = {
  none: 'No link to the authors',
  'same-institution': 'Same institution as the authors',
  collaborator: 'Collaborator of the authors',
  author: 'Own follow-up, not counted as a check',
};
const STATE_KINDS: Record<ReviewState, Check['kind'][]> = {
  'not-reviewed': [],
  reviewed: ['review'],
  reproduced: ['replication', 'confirmation'],
  disputed: ['refutation'],
};
/** "Reproduced by Ada Lovelace +1" */
export function reviewLabel(r: Review): string {
  const names = [...new Set(r.checks.filter((c) => STATE_KINDS[r.state].includes(c.kind)).flatMap((c) => c.by.map((p) => p.name)))];
  if (!names.length) return REVIEW_LABEL[r.state];
  return `${REVIEW_LABEL[r.state]} by ${names[0]}${names.length > 1 ? ` +${names.length - 1}` : ''}`;
}
export const personNames = (ps: Person[]) => ps.map((p) => p.name).join(', ');

export const AUTONOMY_LABEL = {
  'fully-agentic': 'Fully agentic',
  'human-agent': 'Human + agent',
  human: 'Human',
  undeclared: 'Autonomy undeclared',
} as const;
export const AUTONOMY_HELP = {
  'fully-agentic': 'The agent chose the approach, ran the analysis and produced the claim. A human gave the starting question and decided to submit.',
  'human-agent': 'Humans steered, corrected or made key calls during the work.',
  human: 'A person made the discovery; agents only helped check or write it up.',
  undeclared: 'The entry does not declare its autonomy level, so it is not counted as agentic.',
} as const;
export const MATURITY_LABEL = { established: 'Established', 'published-untested': 'Published, untested', 'agent-built': 'Agent-built' } as const;

/** "500 EUR", "2,000 USD in compute credits"... */
export function bountyLabel(b: { amount?: string; currency?: string; kind?: string }): string {
  const amt = [b.amount, b.currency].filter(Boolean).join(' ');
  const kind = b.kind === 'compute-credits' ? 'compute credits' : b.kind && b.kind !== 'cash' ? b.kind : '';
  return [amt, kind && amt ? `in ${kind}` : kind].filter(Boolean).join(' ') || 'Bounty';
}

// ---------------------------------------------------------------- external ids

export interface ExtLink {
  key: string;
  label: string;
  value: string;
  href?: string;
}
const EXT_LABEL: Record<string, string> = {
  doi: 'DOI', arxiv: 'arXiv', zenodo: 'Zenodo', hf: 'Hugging Face', mpc: 'Minor Planet Center',
  skydex: 'Skydex', oeis: 'OEIS', erdos: 'Erdős problems', github: 'GitHub',
};
export function externalLinks(ids: Record<string, string>): ExtLink[] {
  return Object.entries(ids).map(([key, value]) => {
    const label = EXT_LABEL[key] ?? key;
    let href: string | undefined;
    if (/^https?:\/\//i.test(value)) href = value;
    else if (key === 'doi') href = `https://doi.org/${value.replace(/^doi:/i, '')}`;
    else if (key === 'arxiv') href = `https://arxiv.org/abs/${value.replace(/^arxiv:/i, '')}`;
    else if (key === 'zenodo') href = /^10\./.test(value) ? `https://doi.org/${value}` : `https://zenodo.org/records/${value}`;
    else if (key === 'hf') href = `https://huggingface.co/${value}`;
    else if (key === 'mpc') href = `https://minorplanetcenter.net/db_search/show_object?object_id=${encodeURIComponent(value)}`;
    else if (key === 'oeis') href = `https://oeis.org/${value}`;
    else if (key === 'erdos') href = `https://www.erdosproblems.com/${value.replace(/^#/, '')}`;
    else if (key === 'github') href = `https://github.com/${value}`;
    return { key, label, value, href };
  });
}

/** A method or dataset reference: DOI, arXiv id or URL, to a link. */
export function referenceHref(ref?: string): string | undefined {
  if (!ref) return undefined;
  const r = ref.trim();
  if (/^https?:\/\//i.test(r)) return r;
  if (/^(doi:)?10\.\d{4,9}\//i.test(r)) return `https://doi.org/${r.replace(/^doi:/i, '')}`;
  if (/^(arxiv:)?(\d{4}\.\d{4,5}|[a-z-]+(\.[A-Z]{2})?\/\d{7})(v\d+)?$/i.test(r)) return `https://arxiv.org/abs/${r.replace(/^arxiv:/i, '')}`;
  return undefined;
}

export function safeHref(href?: string): string | undefined {
  if (!href) return undefined;
  return /^(https?:|mailto:|\/|#|\.)/i.test(href.trim()) ? href.trim() : undefined;
}

// ---------------------------------------------------------------- markdown

const esc = (s: string) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
export const escapeHtml = esc;

const md = new Marked({
  gfm: true,
  renderer: {
    // Submissions are untrusted: never pass raw HTML through.
    html(token: Tokens.HTML | Tokens.Tag) {
      return esc(token.text);
    },
    link(token: Tokens.Link) {
      const href = safeHref(token.href);
      const text = this.parser.parseInline(token.tokens);
      if (!href) return text;
      const ext = /^https?:/i.test(href) ? ' rel="noopener nofollow ugc" target="_blank"' : '';
      return `<a href="${esc(href)}"${ext}>${text}</a>`;
    },
    image(token: Tokens.Image) {
      // Inline images are not rendered from the body; use the images field instead.
      return esc(token.text || '');
    },
    heading(token: Tokens.Heading) {
      // Shift headings so the page keeps a single h1.
      const level = Math.min(6, Math.max(3, token.depth + 1));
      return `<h${level}>${this.parser.parseInline(token.tokens)}</h${level}>`;
    },
  },
});
export function renderMarkdown(src: string): string {
  return src ? (md.parse(src, { async: false }) as string) : '';
}

// ---------------------------------------------------------------- citation

function bibEscape(s: string) {
  return s.replace(/([{}%&$#_])/g, '\\$1');
}
function authorList(f: Finding) {
  return f.authors.map((a) => a.name);
}
export function bibtex(f: Finding): string {
  const date = f.registeredAt || f.discovered_at;
  const lines = [
    `@misc{${NAME.toLowerCase().replace(/[^a-z0-9]/g, '') || 'registry'}:${f.id},`,
    `  title        = {{${bibEscape(f.title)}}},`,
    `  author       = {${authorList(f).map(bibEscape).join(' and ') || 'Anonymous'}},`,
    `  year         = {${year(date)}},`,
    `  month        = {${date ? Number(date.slice(5, 7)) || '' : ''}},`,
    `  howpublished = {${NAME} registry entry \\texttt{${bibEscape(f.id)}}},`,
    `  note         = {Status: ${f.status}. Review: ${bibEscape(reviewLabel(f.review))}. Agents: ${bibEscape(
      f.agents.map((a) => `${a.name} (${a.model})`).join(', '),
    )}},`,
    `  url          = {${findingUrl(f.id)}},`,
  ];
  if (f.external_ids.doi) lines.push(`  doi          = {${f.external_ids.doi}},`);
  lines.push('}');
  return lines.join('\n');
}
export function plainCitation(f: Finding): string {
  const names = authorList(f);
  const who = names.length <= 3 ? names.join(', ') : `${names[0]} et al.`;
  const agents = f.agents.map((a) => a.name).join(', ');
  return `${who || 'Anonymous'} (${year(f.registeredAt || f.discovered_at)}). ${f.title}. ${NAME} registry, ${f.id}${
    agents ? `, with ${agents}` : ''
  }. ${findingUrl(f.id)}`;
}

// ---------------------------------------------------------------- domain helpers

export function domainName(domains: Domain[], slug: string): string {
  return domains.find((d) => d.slug === slug)?.name ?? slug;
}
export function domainStyle(d?: Domain): string {
  return `--dh:${d?.hue ?? 220}`;
}
export function humanKey(k: string): string {
  const s = k.replace(/_/g, ' ').replace(/\b(deg)\b/, '°');
  return s.charAt(0).toUpperCase() + s.slice(1);
}
