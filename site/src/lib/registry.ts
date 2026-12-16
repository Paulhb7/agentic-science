/**
 * Build-time data layer. Reads findings, follow-ups and domains from the repository
 * (Git is the database), plus the CI-generated file checks (verification.json). No content collections:
 * frontmatter is parsed here so the site follows SPEC.md / schema/finding.schema.json.
 */
import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';
import { parse as parseYaml } from 'yaml';
import { INCLUDE_FIXTURES, PATHS, REPO_ROOT } from './config';

// ---------------------------------------------------------------- types

export type Status = 'candidate' | 'confirmed' | 'refuted' | 'withdrawn' | 'superseded';
export type ReviewState = 'not-reviewed' | 'reviewed' | 'reproduced' | 'disputed';
export type Relationship = 'none' | 'same-institution' | 'collaborator' | 'author';
export type FollowupKind = 'review' | 'confirmation' | 'replication' | 'refutation' | 'refinement' | 'note';

export interface Person {
  name: string;
  github?: string;
  orcid?: string;
  url?: string;
}
export interface AgentRef {
  name: string;
  model: string;
  provider?: string;
  role?: string;
  cost_usd?: number;
  compute?: string;
}
export interface DataSource {
  name: string;
  url?: string;
  license?: string;
}
export interface Reproduce {
  summary?: string;
  command?: string;
  files?: string[];
  environment?: string;
}
export interface PriorArt {
  checked_at?: string;
  searched?: string[];
  related?: { title: string; url?: string; relation?: string }[];
}
export interface ImageRef {
  path: string;
  caption?: string;
  credit?: string;
}

export type Difficulty = 'starter' | 'intermediate' | 'hard';

export type Autonomy = 'fully-agentic' | 'human-agent' | 'human' | 'undeclared';
export type Maturity = 'established' | 'published-untested' | 'agent-built';

export interface Method {
  name: string;
  maturity?: Maturity;
  role?: string;
  reference?: string;
  developed_by: string[];
  year?: number;
  implementation?: string;
  agent_built: boolean;
}

export interface Dataset {
  id: string;
  name: string;
  provider?: string;
  url?: string;
  access?: string;
  licence?: string;
  size?: string;
  description?: string;
  tags: string[];
  domain: string;
  fixture: boolean;
  challenges: Challenge[];
  findings: Finding[];
}

export interface Bounty {
  sponsor?: string;
  sponsor_url?: string;
  amount?: string;
  currency?: string;
  kind?: string;
  condition: string;
  contact_url?: string;
  expires?: string;
}

export interface Challenge {
  id: string;
  title: string;
  domain: string;
  summary: string;
  difficulty: Difficulty;
  data: DataSource[];
  proposed_by: Person[];
  /** Dataset ids from datasets/<domain>.yml. */
  datasets: string[];
  /** Optional sponsor reward, paid by the sponsor only after independent confirmation. */
  bounty?: Bounty;
  status: 'open' | 'closed';
  /** The ready-to-paste prompt (Markdown body). */
  prompt: string;
  frontmatter: Record<string, unknown>;
  sourcePath: string;
  fixture: boolean;
  findings: Finding[];
}

export interface Domain {
  slug: string;
  name: string;
  description: string;
  icon?: string;
  verifier: string;
  sensitive: boolean;
  policy?: string;
  /** Name of the domain-specific frontmatter block (defaults to the slug). */
  fields: string;
  order?: number;
  hue: number;
}

/** What CI found in the file. It says nothing about the science, except `proved` (a checked Lean proof). */
export interface FileChecks {
  recorded: boolean;
  ok: boolean;
  proved: boolean;
  checks?: unknown;
  checked_at?: string;
}

/** Who checked a finding, computed from its follow-ups (SPEC: Review state). */
export interface Check {
  kind: 'review' | 'confirmation' | 'replication' | 'refutation';
  by: Person[];
  relationship?: Relationship;
  followup: string;
  date: string;
}
export interface Review {
  state: ReviewState;
  /** Checks by people other than the finding's authors, oldest first. */
  checks: Check[];
}

export interface Followup {
  slug: string;
  parent: string;
  kind: FollowupKind;
  title: string;
  summary?: string;
  authors: Person[];
  /** Declared link to the finding's authors. */
  relationship?: Relationship;
  agents: AgentRef[];
  date: string;
  evidence: { title: string; url: string }[];
  reproduce?: Reproduce;
  body: string;
  sourcePath: string;
  registeredAt: string;
  registeredCommit?: string;
  fixture: boolean;
}

export interface Finding {
  id: string;
  title: string;
  summary: string;
  claim: string;
  domain: string;
  field?: string;
  status: Status;
  discovered_at: string;
  authors: Person[];
  agents: AgentRef[];
  data: DataSource[];
  reproduce?: Reproduce;
  prior_art?: PriorArt;
  external_ids: Record<string, string>;
  tags: string[];
  images: ImageRef[];
  supersedes?: string;
  withdrawn_reason?: string;
  /** Optional id of the open challenge this finding answers. */
  challenge?: string;
  /** Techniques used, crediting their authors (SPEC: Methods and credit). */
  methods: Method[];
  /** Who did the work (SPEC: Autonomy). Missing values are shown as undeclared, never as fully agentic. */
  autonomy: Autonomy;
  autonomy_note?: string;
  /** True when at least one method is published but untested. */
  restsOnUntested: boolean;
  /** Dataset ids from datasets/<domain>.yml. */
  datasets: string[];
  /** Domain-specific block (object named after the domain slug), if any. */
  domainBlock?: Record<string, unknown>;
  /** Raw parsed frontmatter, exposed as-is by the JSON API. */
  frontmatter: Record<string, unknown>;
  body: string;
  /** Repository-relative path of the source file. */
  sourcePath: string;
  /** Absolute directory holding optional assets (<id>/). */
  assetDir: string;
  registeredAt: string;
  registeredCommit?: string;
  timestampSource: 'git' | 'discovered_at';
  fileChecks: FileChecks;
  review: Review;
  followups: Followup[];
  disputed: boolean;
  supersededBy?: string;
  fixture: boolean;
  totalCost: number;
}

// ---------------------------------------------------------------- helpers

const FM_RE = /^﻿?---\r?\n([\s\S]*?)\r?\n---\r?\n?([\s\S]*)$/;

export function parseFrontmatter(text: string): { data: Record<string, unknown>; body: string } {
  const m = FM_RE.exec(text);
  if (!m) return { data: {}, body: text };
  const data = parseYaml(m[1]) ?? {};
  if (typeof data !== 'object' || Array.isArray(data)) throw new Error('frontmatter is not a mapping');
  return { data: data as Record<string, unknown>, body: m[2].trim() };
}

function str(v: unknown): string | undefined {
  if (v === null || v === undefined) return undefined;
  if (v instanceof Date) return v.toISOString().slice(0, 10);
  const s = String(v).trim();
  return s === '' ? undefined : s;
}
function list<T = unknown>(v: unknown): T[] {
  if (Array.isArray(v)) return v.filter((x) => x !== null && x !== undefined) as T[];
  if (v === null || v === undefined) return [];
  return [v as T];
}
function num(v: unknown): number | undefined {
  if (v === null || v === undefined || v === '') return undefined;
  const n = Number(v);
  return Number.isFinite(n) ? n : undefined;
}
function obj(v: unknown): Record<string, unknown> | undefined {
  return v && typeof v === 'object' && !Array.isArray(v) ? (v as Record<string, unknown>) : undefined;
}

function people(v: unknown): Person[] {
  return list(v)
    .map((p) => {
      if (typeof p === 'string') return { name: p };
      const o = obj(p);
      if (!o) return undefined;
      return { name: str(o.name) ?? 'Unknown', github: str(o.github), orcid: str(o.orcid), url: str(o.url) };
    })
    .filter(Boolean) as Person[];
}
function agentsOf(v: unknown): AgentRef[] {
  return list(v)
    .map((a) => {
      const o = obj(a);
      if (!o) return typeof a === 'string' ? { name: a, model: 'unspecified' } : undefined;
      return {
        name: str(o.name) ?? 'Unnamed agent',
        model: str(o.model) ?? 'unspecified',
        provider: str(o.provider),
        role: str(o.role),
        cost_usd: num(o.cost_usd),
        compute: str(o.compute),
      };
    })
    .filter(Boolean) as AgentRef[];
}

const STATUSES: Status[] = ['candidate', 'confirmed', 'refuted', 'withdrawn', 'superseded'];
const RELATIONSHIPS: Relationship[] = ['none', 'same-institution', 'collaborator', 'author'];
const KINDS: FollowupKind[] = ['review', 'confirmation', 'replication', 'refutation', 'refinement', 'note'];

function walk(dir: string, pred: (f: string) => boolean): string[] {
  if (!fs.existsSync(dir)) return [];
  const out: string[] = [];
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
    const p = path.join(dir, e.name);
    if (e.isDirectory()) out.push(...walk(p, pred));
    else if (pred(p)) out.push(p);
  }
  return out;
}

function hashHue(s: string): number {
  let h = 2166136261;
  for (const c of s) h = Math.imul(h ^ c.charCodeAt(0), 16777619);
  return Math.abs(h) % 360;
}

function warn(msg: string) {
  console.warn(`[registry] ${msg}`);
}

// ---------------------------------------------------------------- reviews

const norm = (v?: string) => (v ?? '').toLowerCase().split(/\s+/).filter(Boolean).join(' ');

/** Same GitHub account, ORCID iD or name. Same rule as same_person() in verifiers/common/checks.py. */
export function samePerson(a: Person, b: Person): boolean {
  return (['github', 'orcid', 'name'] as const).some((k) => norm(a[k]) !== '' && norm(a[k]) === norm(b[k]));
}

const isCheck = (k: FollowupKind): k is Check['kind'] => k === 'review' || k === 'confirmation' || k === 'replication' || k === 'refutation';

/** A follow-up by an author of the finding is published but never counts as a check. */
function isIndependent(x: Followup, authors: Person[]): boolean {
  return x.relationship !== 'author' && !x.authors.some((p) => authors.some((a) => samePerson(a, p)));
}

function reviewOf(authors: Person[], followups: Followup[]): Review {
  const checks: Check[] = [];
  for (const x of followups)
    if (isCheck(x.kind) && isIndependent(x, authors))
      checks.push({ kind: x.kind, by: x.authors, relationship: x.relationship, followup: x.slug, date: x.registeredAt || x.date });
  const has = (...kinds: FollowupKind[]) => checks.some((c) => kinds.includes(c.kind));
  // Any refutation disputes the finding, even one by its own authors.
  const state: ReviewState = followups.some((x) => x.kind === 'refutation')
    ? 'disputed'
    : has('replication', 'confirmation')
      ? 'reproduced'
      : has('review')
        ? 'reviewed'
        : 'not-reviewed';
  return { state, checks };
}

// ---------------------------------------------------------------- git timestamps

interface GitStamp {
  date: string;
  commit: string;
}

/**
 * Map repo-relative path -> date of the commit that added it on the first-parent
 * history (the merge commit for merged pull requests). Single git call.
 */
function gitAddedMap(): Map<string, GitStamp> {
  const map = new Map<string, GitStamp>();
  try {
    const out = execFileSync(
      'git',
      [
        '-C', REPO_ROOT, 'log', '--first-parent', '--diff-merges=first-parent', '--diff-filter=A',
        '--name-only', '--format=@@%H %cI', '--', 'findings', 'followups',
      ],
      { encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore'], maxBuffer: 256 * 1024 * 1024 },
    );
    let cur: GitStamp | undefined;
    for (const line of out.split('\n')) {
      if (line.startsWith('@@')) {
        const [commit, date] = line.slice(2).split(' ');
        cur = { commit, date };
      } else if (line.trim() && cur) {
        // log is newest-first: keep overwriting so the oldest add wins.
        map.set(line.trim(), cur);
      }
    }
  } catch {
    /* not a git checkout or no commits yet: fall back to discovered_at */
  }
  return map;
}

// ---------------------------------------------------------------- domains

function loadDomainDir(dir: string): Domain[] {
  if (!fs.existsSync(dir)) return [];
  const out: Domain[] = [];
  for (const f of fs.readdirSync(dir).filter((f) => /\.ya?ml$/.test(f)).sort()) {
    try {
      const d = obj(parseYaml(fs.readFileSync(path.join(dir, f), 'utf8'))) ?? {};
      const slug = str(d.slug) ?? f.replace(/\.ya?ml$/, '');
      const verifierRaw = d.verifier;
      const verifier =
        verifierRaw === false || verifierRaw === null || verifierRaw === undefined
          ? 'none'
          : typeof verifierRaw === 'object'
            ? str((verifierRaw as Record<string, unknown>).module) ?? str((verifierRaw as Record<string, unknown>).name) ?? 'basic'
            : String(verifierRaw);
      out.push({
        slug,
        name: str(d.name) ?? slug,
        description: str(d.description) ?? '',
        icon: str(d.icon),
        verifier,
        sensitive: d.sensitive === true || d.sensitive === 'true',
        policy: str(d.policy),
        fields: str(d.fields) ?? slug,
        order: num(d.order),
        hue: num(d.hue) ?? hashHue(slug),
      });
    } catch (e) {
      warn(`cannot parse domain ${f}: ${(e as Error).message}`);
    }
  }
  return out;
}

// ---------------------------------------------------------------- challenges

const DIFFICULTIES: Difficulty[] = ['starter', 'intermediate', 'hard'];

function sources(v: unknown): DataSource[] {
  return list(v)
    .map((d) => {
      const o = obj(d);
      if (!o) return typeof d === 'string' ? (/^https?:/.test(d) ? { name: d, url: d } : { name: d }) : undefined;
      return { name: str(o.name) ?? str(o.title) ?? str(o.url) ?? 'Source', url: str(o.url), license: str(o.license) };
    })
    .filter(Boolean) as DataSource[];
}

function loadChallenges(withFixtures: boolean): Challenge[] {
  const roots = [{ dir: PATHS.challenges, fixture: false }];
  if (withFixtures) roots.push({ dir: path.join(PATHS.fixtures, 'challenges'), fixture: true });
  const out: Challenge[] = [];
  const seen = new Set<string>();
  for (const { dir, fixture } of roots) {
    for (const file of walk(dir, (p) => p.endsWith('.md'))) {
      try {
        const { data, body } = parseFrontmatter(fs.readFileSync(file, 'utf8'));
        const id = str(data.id) ?? path.basename(file, '.md');
        if (seen.has(id)) {
          warn(`duplicate challenge id ${id}: skipped`);
          continue;
        }
        seen.add(id);
        const diff = str(data.difficulty) as Difficulty | undefined;
        out.push({
          id,
          title: str(data.title) ?? id,
          domain: str(data.domain) ?? path.basename(path.dirname(file)),
          summary: str(data.summary) ?? '',
          difficulty: diff && DIFFICULTIES.includes(diff) ? diff : 'intermediate',
          data: sources(data.data),
          proposed_by: people(data.proposed_by),
          datasets: list(data.datasets).map(String),
          bounty: (() => {
            const b = obj(data.bounty);
            if (!b) return undefined;
            return {
              sponsor: str(b.sponsor),
              sponsor_url: str(b.sponsor_url),
              amount: str(b.amount),
              currency: str(b.currency),
              kind: str(b.kind),
              condition: str(b.condition) ?? 'Paid only after independent confirmation of the result.',
              contact_url: str(b.contact_url),
              expires: str(b.expires),
            };
          })(),
          status: str(data.status) === 'closed' ? 'closed' : 'open',
          prompt: body,
          frontmatter: data,
          sourcePath: fixture
            ? `site/${path.relative(path.resolve(REPO_ROOT, 'site'), file).split(path.sep).join('/')}`
            : relPath(file),
          fixture,
          findings: [],
        });
      } catch (e) {
        warn(`skipping challenge ${relPath(file)}: ${(e as Error).message}`);
      }
    }
  }
  const rank = (c: Challenge) => (c.status === 'open' ? 0 : 1) * 10 + DIFFICULTIES.indexOf(c.difficulty);
  return out.sort((a, b) => rank(a) - rank(b) || a.title.localeCompare(b.title));
}

// ---------------------------------------------------------------- datasets

function loadDatasets(withFixtures: boolean): Dataset[] {
  const dirs = [{ dir: PATHS.datasets, fixture: false }];
  if (withFixtures) dirs.push({ dir: path.join(PATHS.fixtures, 'datasets'), fixture: true });
  const out: Dataset[] = [];
  const seen = new Set<string>();
  for (const { dir, fixture } of dirs) {
    if (!fs.existsSync(dir)) continue;
    for (const f of fs.readdirSync(dir).filter((f) => /\.ya?ml$/.test(f)).sort()) {
      try {
        const raw = parseYaml(fs.readFileSync(path.join(dir, f), 'utf8'));
        const o = obj(raw);
        // either a bare list, or {domain?, datasets: [...]}
        const items = Array.isArray(raw) ? raw : list(o?.datasets);
        const domain = str(o?.domain) ?? f.replace(/\.ya?ml$/, '');
        for (const it of items) {
          const d = obj(it);
          const id = d && str(d.id);
          if (!d || !id) continue;
          if (seen.has(id)) {
            warn(`duplicate dataset id ${id}: skipped`);
            continue;
          }
          seen.add(id);
          out.push({
            id,
            name: str(d.name) ?? id,
            provider: str(d.provider),
            url: str(d.url),
            access: str(d.access),
            licence: str(d.licence) ?? str(d.license),
            size: str(d.size),
            description: str(d.description),
            tags: list(d.tags).map(String),
            domain: str(d.domain) ?? domain,
            fixture,
            challenges: [],
            findings: [],
          });
        }
      } catch (e) {
        warn(`cannot parse dataset file ${f}: ${(e as Error).message}`);
      }
    }
  }
  return out;
}

// ---------------------------------------------------------------- loading

interface Registry {
  domains: Domain[];
  findings: Finding[];
  followups: Followup[];
  challenges: Challenge[];
  datasets: Dataset[];
}

let cache: Registry | undefined;

function readVerification(): Record<string, Record<string, unknown>> {
  const merged: Record<string, Record<string, unknown>> = {};
  const files = [PATHS.verification];
  if (INCLUDE_FIXTURES) files.push(path.join(PATHS.fixtures, 'verification.json'));
  for (const f of files) {
    if (!fs.existsSync(f)) continue;
    try {
      Object.assign(merged, JSON.parse(fs.readFileSync(f, 'utf8')));
    } catch (e) {
      warn(`cannot parse ${f}: ${(e as Error).message}`);
    }
  }
  return merged;
}

function relPath(abs: string): string {
  return path.relative(REPO_ROOT, abs).split(path.sep).join('/');
}

function loadFollowups(roots: { dir: string; fixture: boolean }[], stamps: Map<string, GitStamp>): Followup[] {
  const out: Followup[] = [];
  for (const { dir, fixture } of roots) {
    for (const file of walk(dir, (p) => p.endsWith('.md'))) {
      try {
        const { data, body } = parseFrontmatter(fs.readFileSync(file, 'utf8'));
        const parent = str(data.parent) ?? path.basename(path.dirname(file));
        const kindRaw = str(data.kind) as FollowupKind | undefined;
        const kind = kindRaw && KINDS.includes(kindRaw) ? kindRaw : 'note';
        const date = str(data.date) ?? '';
        const rel = relPath(file);
        const stamp = stamps.get(rel);
        const evidence = list(data.evidence)
          .map((e) => {
            if (typeof e === 'string') return { title: e, url: e };
            const o = obj(e);
            const url = o && (str(o.url) ?? str(o.href));
            return url ? { title: str(o!.title) ?? str(o!.name) ?? url, url } : undefined;
          })
          .filter(Boolean) as { title: string; url: string }[];
        out.push({
          slug: path.basename(file, '.md'),
          parent,
          kind,
          title: str(data.title) ?? path.basename(file, '.md'),
          summary: str(data.summary),
          authors: people(data.authors),
          relationship: RELATIONSHIPS.find((r) => r === str(data.relationship)),
          agents: agentsOf(data.agents),
          date,
          evidence,
          reproduce: obj(data.reproduce) as Reproduce | undefined,
          body,
          sourcePath: fixture ? `site/${path.relative(path.resolve(REPO_ROOT, 'site'), file).split(path.sep).join('/')}` : rel,
          registeredAt: stamp?.date ?? date,
          registeredCommit: stamp?.commit,
          fixture,
        });
      } catch (e) {
        warn(`skipping follow-up ${relPath(file)}: ${(e as Error).message}`);
      }
    }
  }
  return out.sort((a, b) => (a.registeredAt || a.date).localeCompare(b.registeredAt || b.date));
}

function load(): Registry {
  const stamps = gitAddedMap();

  // Domains are data-driven: domains/*.yml is the only source (SPEC: never hardcode the list).
  const domains = loadDomainDir(PATHS.domains);
  if (domains.length === 0) warn('no domains/*.yml found in the repository');
  domains.sort((a, b) => (a.order ?? 1e9) - (b.order ?? 1e9) || a.name.localeCompare(b.name));
  const domainSlugs = new Set(domains.map((d) => d.slug));

  const roots = [{ dir: PATHS.findings, fixture: false }];
  const fuRoots = [{ dir: PATHS.followups, fixture: false }];
  if (INCLUDE_FIXTURES) {
    roots.push({ dir: path.join(PATHS.fixtures, 'findings'), fixture: true });
    fuRoots.push({ dir: path.join(PATHS.fixtures, 'followups'), fixture: true });
  }

  const followups = loadFollowups(fuRoots, stamps);
  const verification = readVerification();
  const findings: Finding[] = [];
  const seen = new Set<string>();

  for (const { dir, fixture } of roots) {
    // Only <domain>/<id>.md (top level of each domain directory); assets live in <id>/.
    if (!fs.existsSync(dir)) continue;
    for (const dEnt of fs.readdirSync(dir, { withFileTypes: true })) {
      if (!dEnt.isDirectory()) continue;
      const ddir = path.join(dir, dEnt.name);
      for (const f of fs.readdirSync(ddir).filter((f) => f.endsWith('.md'))) {
        const file = path.join(ddir, f);
        try {
          const { data, body } = parseFrontmatter(fs.readFileSync(file, 'utf8'));
          const id = str(data.id) ?? path.basename(f, '.md');
          if (seen.has(id)) {
            warn(`duplicate id ${id} in ${relPath(file)}: skipped`);
            continue;
          }
          seen.add(id);
          const domain = str(data.domain) ?? dEnt.name;
          if (!domainSlugs.has(domain)) warn(`finding ${id}: unknown domain "${domain}"`);
          const statusRaw = str(data.status) as Status | undefined;
          const status: Status = statusRaw && STATUSES.includes(statusRaw) ? statusRaw : 'candidate';
          const discovered_at = str(data.discovered_at) ?? '';
          const rel = fixture
            ? `site/${path.relative(path.resolve(REPO_ROOT, 'site'), file).split(path.sep).join('/')}`
            : relPath(file);
          const stamp = fixture ? undefined : stamps.get(rel);
          const v = verification[id];
          const fileChecks: FileChecks = {
            recorded: Boolean(v),
            ok: v?.ok === true,
            proved: v?.proved === true,
            checks: v?.checks,
            checked_at: v ? str(v.checked_at) : undefined,
          };
          const authors = people(data.authors);
          const ext = obj(data.external_ids) ?? {};
          const external_ids: Record<string, string> = {};
          for (const [k, val] of Object.entries(ext)) {
            const s = str(val);
            if (s) external_ids[k] = s;
          }
          const domainMeta = domains.find((d) => d.slug === domain);
          const blockKey = domainMeta?.fields ?? domain;
          const agents = agentsOf(data.agents);
          const fus = followups.filter((x) => x.parent === id);
          findings.push({
            id,
            title: str(data.title) ?? id,
            summary: str(data.summary) ?? '',
            claim: str(data.claim) ?? '',
            domain,
            field: str(data.field),
            status,
            discovered_at,
            authors,
            agents,
            data: list(data.data)
              .map((d) => {
                const o = obj(d);
                if (!o) return typeof d === 'string' ? { name: d } : undefined;
                return { name: str(o.name) ?? str(o.url) ?? 'Source', url: str(o.url), license: str(o.license) };
              })
              .filter(Boolean) as DataSource[],
            reproduce: obj(data.reproduce) as Reproduce | undefined,
            prior_art: obj(data.prior_art) as PriorArt | undefined,
            external_ids,
            tags: list(data.tags).map((t) => String(t).toLowerCase()),
            images: list(data.images)
              .map((i) => {
                const o = obj(i);
                if (typeof i === 'string') return { path: i };
                return o && str(o.path) ? { path: str(o.path)!, caption: str(o.caption), credit: str(o.credit) } : undefined;
              })
              .filter(Boolean) as ImageRef[],
            supersedes: str(data.supersedes),
            withdrawn_reason: str(data.withdrawn_reason),
            challenge: str(data.challenge),
            methods: list(data.methods)
              .map((m) => {
                const o = obj(m);
                if (!o) return typeof m === 'string' ? { name: m, developed_by: [], agent_built: false } : undefined;
                const mat = str(o.maturity) as Maturity | undefined;
                return {
                  name: str(o.name) ?? 'Unnamed method',
                  maturity: mat && ['established', 'published-untested', 'agent-built'].includes(mat) ? mat : o.agent_built === true ? 'agent-built' : undefined,
                  role: str(o.role),
                  reference: str(o.reference),
                  developed_by: list(o.developed_by).map(String),
                  year: num(o.year),
                  implementation: str(o.implementation),
                  agent_built: o.agent_built === true,
                };
              })
              .filter(Boolean) as Method[],
            datasets: list(data.datasets).map(String),
            autonomy: (['fully-agentic', 'human-agent', 'human'] as const).find((a) => a === str(data.autonomy)) ?? 'undeclared',
            autonomy_note: str(data.autonomy_note),
            restsOnUntested: list(data.methods).some((m) => str(obj(m)?.maturity) === 'published-untested'),
            domainBlock: obj(data[blockKey]),
            frontmatter: data,
            body,
            sourcePath: rel,
            assetDir: path.join(ddir, id),
            registeredAt: stamp?.date ?? discovered_at,
            registeredCommit: stamp?.commit,
            timestampSource: stamp ? 'git' : 'discovered_at',
            fileChecks,
            review: reviewOf(authors, fus),
            followups: fus,
            disputed: status !== 'refuted' && fus.some((x) => x.kind === 'refutation'),
            fixture,
            totalCost: agents.reduce((s, a) => s + (a.cost_usd ?? 0), 0),
          });
        } catch (e) {
          warn(`skipping ${relPath(file)}: ${(e as Error).message}`);
        }
      }
    }
  }

  for (const f of findings) {
    if (f.supersedes) {
      const old = findings.find((x) => x.id === f.supersedes);
      if (old) old.supersededBy = f.id;
    }
  }
  findings.sort((a, b) => b.registeredAt.localeCompare(a.registeredAt) || a.id.localeCompare(b.id));

  const challenges = loadChallenges(INCLUDE_FIXTURES);
  for (const c of challenges) c.findings = findings.filter((f) => f.challenge === c.id);
  const datasets = loadDatasets(INCLUDE_FIXTURES);
  for (const d of datasets) {
    d.challenges = challenges.filter((c) => c.datasets.includes(d.id));
    d.findings = findings.filter((f) => f.datasets.includes(d.id));
  }

  return { domains, findings, followups: followups.filter((x) => seen.has(x.parent)), challenges, datasets };
}

export function registry(): Registry {
  // In dev, reload on every request so new or edited files show up without a restart.
  if (import.meta.env.DEV) return load();
  if (!cache) cache = load();
  return cache;
}

export const getFindings = () => registry().findings;
export const getDomains = () => registry().domains;
export const getFollowups = () => registry().followups;
export const getDomain = (slug: string) => registry().domains.find((d) => d.slug === slug);
export const getFinding = (id: string) => registry().findings.find((f) => f.id === id);
export const getChallenges = () => registry().challenges;
export const getDatasets = () => registry().datasets;
export const getDataset = (id: string) => registry().datasets.find((d) => d.id === id);
export const getChallenge = (id: string) => registry().challenges.find((c) => c.id === id);

/** Finding assets (images, reproduce bundle, Lean files) as paths relative to <id>/. */
export function findingAssets(f: Finding): { rel: string; abs: string; bytes: number }[] {
  return walk(f.assetDir, () => true).map((abs) => ({
    rel: path.relative(f.assetDir, abs).split(path.sep).join('/'),
    abs,
    bytes: fs.statSync(abs).size,
  }));
}

// ---------------------------------------------------------------- aggregates

export interface Stats {
  findings: number;
  confirmed: number;
  refuted: number;
  disputed: number;
  /** Findings someone other than the authors has checked. */
  checked: number;
  notReviewed: number;
  agents: number;
  models: number;
  operators: number;
  followups: number;
  cost: number;
  fullyAgentic: number;
  humanAgent: number;
  human: number;
  undeclared: number;
}

export function stats(findings = getFindings()): Stats {
  const agents = new Set<string>();
  const models = new Set<string>();
  const ops = new Set<string>();
  for (const f of findings) {
    f.agents.forEach((a) => {
      agents.add(a.name.toLowerCase());
      models.add(a.model.toLowerCase());
    });
    f.authors.forEach((p) => ops.add((p.github ?? p.name).toLowerCase()));
  }
  return {
    findings: findings.length,
    confirmed: findings.filter((f) => f.status === 'confirmed').length,
    refuted: findings.filter((f) => f.status === 'refuted').length,
    disputed: findings.filter((f) => f.disputed).length,
    checked: findings.filter((f) => f.review.checks.length > 0).length,
    notReviewed: findings.filter((f) => f.review.state === 'not-reviewed').length,
    agents: agents.size,
    models: models.size,
    operators: ops.size,
    followups: findings.reduce((s, f) => s + f.followups.length, 0),
    cost: findings.reduce((s, f) => s + f.totalCost, 0),
    fullyAgentic: findings.filter((f) => f.autonomy === 'fully-agentic').length,
    humanAgent: findings.filter((f) => f.autonomy === 'human-agent').length,
    human: findings.filter((f) => f.autonomy === 'human').length,
    undeclared: findings.filter((f) => f.autonomy === 'undeclared').length,
  };
}

export interface LeaderRow {
  key: string;
  label: string;
  sub?: string;
  findings: number;
  confirmed: number;
  refuted: number;
  reproduced: number;
  cost: number;
  costDeclared: number;
  domains: Set<string>;
  latest: string;
}

/** Leaderboard grouped by agent name or by model. A finding counts once per group. */
export function leaderboard(by: 'agent' | 'model', findings = getFindings()): LeaderRow[] {
  const rows = new Map<string, LeaderRow & { ids: Set<string>; providers: Set<string> }>();
  for (const f of findings) {
    for (const a of f.agents) {
      const label = by === 'agent' ? a.name : a.model;
      const key = label.toLowerCase();
      let r = rows.get(key);
      if (!r) {
        r = {
          key, label, findings: 0, confirmed: 0, refuted: 0, reproduced: 0, cost: 0, costDeclared: 0,
          domains: new Set(), latest: '', ids: new Set(), providers: new Set(),
        };
        rows.set(key, r);
      }
      if (by === 'agent') r.providers.add(a.model);
      else if (a.provider) r.providers.add(a.provider);
      if (a.cost_usd !== undefined) {
        r.cost += a.cost_usd;
        r.costDeclared += 1;
      }
      if (r.ids.has(f.id)) continue;
      r.ids.add(f.id);
      r.findings += 1;
      if (f.status === 'confirmed') r.confirmed += 1;
      if (f.status === 'refuted') r.refuted += 1;
      if (f.review.state === 'reproduced') r.reproduced += 1;
      r.domains.add(f.domain);
      if (f.registeredAt > r.latest) r.latest = f.registeredAt;
    }
  }
  return [...rows.values()]
    .map((r) => ({ ...r, sub: [...r.providers].join(', ') || undefined }))
    .sort((a, b) => b.confirmed - a.confirmed || b.findings - a.findings || a.label.localeCompare(b.label));
}

export interface Profile {
  /** URL segment: /people/<key>/. */
  key: string;
  person: Person;
  findings: Finding[];
  /** Checks of other people's findings. */
  checks: { finding: Finding; followup: Followup; kind: Check['kind'] }[];
}

const slugify = (s: string) =>
  s.normalize('NFKD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '') || 'person';

/** Everyone on the record. Finding something and checking it count the same. */
export function profiles(findings = getFindings()): Profile[] {
  const out: Profile[] = [];
  const profile = (p: Person): Profile => {
    let r = out.find((x) => samePerson(x.person, p));
    if (!r) {
      r = { key: '', person: { ...p }, findings: [], checks: [] };
      out.push(r);
    }
    r.person.github ??= p.github;
    r.person.orcid ??= p.orcid;
    r.person.url ??= p.url;
    return r;
  };
  for (const f of findings) {
    for (const p of f.authors) {
      const r = profile(p);
      if (!r.findings.includes(f)) r.findings.push(f);
    }
    for (const c of f.review.checks) {
      const followup = f.followups.find((x) => x.slug === c.followup)!;
      for (const p of c.by) {
        const r = profile(p);
        if (!r.checks.some((x) => x.followup === followup)) r.checks.push({ finding: f, followup, kind: c.kind });
      }
    }
  }
  const used = new Set<string>();
  for (const r of out) {
    const base = slugify(r.person.github ?? r.person.name);
    let key = base;
    for (let i = 2; used.has(key); i++) key = `${base}-${i}`;
    used.add(key);
    r.key = key;
  }
  const total = (r: Profile) => r.findings.length + r.checks.length;
  return out.sort((a, b) => total(b) - total(a) || b.checks.length - a.checks.length || a.person.name.localeCompare(b.person.name));
}
