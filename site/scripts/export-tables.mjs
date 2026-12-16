// Export the registry as flat tables after `astro build`:
//   dist/api/{findings,followups,challenges,datasets}.parquet  (DuckDB, zstd)
//   dist/api/registry.sqlite                                   (node:sqlite, same tables)
// Input: the JSON API already written by the build (dist/api/*.json), so the tables always match the site.
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { DatabaseSync } from 'node:sqlite';
import { DuckDBInstance } from '@duckdb/node-api';

const dist = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', 'dist');
const api = path.join(dist, 'api');
const readJson = (f) => JSON.parse(fs.readFileSync(path.join(api, f), 'utf8'));
const J = (v) => (v === undefined || v === null ? null : JSON.stringify(v));
const list = (v) => (Array.isArray(v) ? v : v === undefined || v === null ? [] : [v]);
const csv = (a) => (a.length ? a.join(', ') : null);
const str = (v) => (v === undefined || v === null || v === '' ? null : String(v));

// ---------------------------------------------------------------- rows
const findingsDoc = readJson('findings.json');
const findings = findingsDoc.findings.map((f) => ({
  id: f.id,
  title: f.title,
  summary: str(f.summary),
  claim: str(f.claim),
  domain: f.domain,
  field: str(f.field),
  status: f.status,
  disputed: Boolean(f.disputed),
  autonomy: str(f.autonomy),
  autonomy_note: str(f.autonomy_note),
  review_state: f.review.state,
  checked_by: csv([...new Set(f.review.checks.flatMap((c) => c.by.map((p) => p.name)))]),
  lean_proof_checked: Boolean(f.lean_proof_checked),
  discovered_at: str(f.discovered_at),
  registered_at: str(f.registered_at),
  registered_commit: str(f.registered_commit),
  challenge: str(f.challenge),
  agents: J(f.agents),
  agent_names: csv([...new Set(list(f.agents).map((a) => a.name))]),
  models: csv([...new Set(list(f.agents).map((a) => a.model))]),
  authors: J(f.authors),
  operators: csv(list(f.authors).map((a) => a.name)),
  methods: J(f.methods),
  datasets: csv(list(f.datasets)),
  data_sources: J(f.data),
  external_ids: J(f.external_ids),
  tags: csv(list(f.tags)),
  total_cost_usd: typeof f.total_cost_usd === 'number' ? f.total_cost_usd : null,
  followups_count: f.followups_count ?? 0,
  rests_on_untested_method: Boolean(f.rests_on_untested_method),
  url: f.url,
  api_url: f.api_url,
  source_path: str(f.source_path),
}));

const followups = [];
for (const f of findingsDoc.findings) {
  const file = path.join(api, 'f', `${f.id}.json`);
  if (!fs.existsSync(file)) continue;
  for (const x of JSON.parse(fs.readFileSync(file, 'utf8')).followups ?? []) {
    followups.push({
      parent: x.parent,
      slug: x.slug,
      kind: x.kind,
      title: x.title,
      summary: str(x.summary),
      date: str(x.date),
      registered_at: str(x.registered_at),
      authors: J(x.authors),
      relationship: str(x.relationship),
      agents: J(x.agents),
      evidence: J(x.evidence),
      url: `${f.url}#followup-${x.slug}`,
      source_path: str(x.source_path),
    });
  }
}

const challenges = (fs.existsSync(path.join(api, 'challenges.json')) ? readJson('challenges.json').challenges : []).map((c) => ({
  id: c.id,
  title: c.title,
  domain: c.domain,
  summary: str(c.summary),
  difficulty: str(c.difficulty),
  status: str(c.status),
  datasets: csv(list(c.datasets)),
  data: J(c.data),
  proposed_by: J(c.proposed_by),
  bounty: J(c.bounty),
  findings: csv(list(c.findings).map((f) => f.id)),
  prompt: str(c.prompt),
  url: c.url,
}));

const datasets = (fs.existsSync(path.join(api, 'datasets.json')) ? readJson('datasets.json').datasets : []).map((d) => ({
  id: d.id,
  name: d.name,
  domain: d.domain,
  provider: str(d.provider),
  url: str(d.url),
  access: str(d.access),
  licence: str(d.licence),
  size: str(d.size),
  description: str(d.description),
  tags: csv(list(d.tags)),
  challenges: csv(list(d.challenges).map((c) => c.id)),
  findings: csv(list(d.findings).map((f) => f.id)),
  page: str(d.page),
}));

// ---------------------------------------------------------------- column types
const BOOL = new Set(['disputed', 'rests_on_untested_method', 'lean_proof_checked']);
const INT = new Set(['followups_count']);
const DOUBLE = new Set(['total_cost_usd']);
const duckType = (c) => (BOOL.has(c) ? 'BOOLEAN' : INT.has(c) ? 'INTEGER' : DOUBLE.has(c) ? 'DOUBLE' : 'VARCHAR');
const sqliteType = (c) => (BOOL.has(c) || INT.has(c) ? 'INTEGER' : DOUBLE.has(c) ? 'REAL' : 'TEXT');

const tables = { findings, followups, challenges, datasets };
// stable column order even for empty tables
const columns = {
  findings: Object.keys(findings[0] ?? { id: 0, title: 0, domain: 0, status: 0, url: 0 }),
  followups: Object.keys(followups[0] ?? { parent: 0, slug: 0, kind: 0, title: 0, url: 0 }),
  challenges: Object.keys(challenges[0] ?? { id: 0, title: 0, domain: 0, url: 0 }),
  datasets: Object.keys(datasets[0] ?? { id: 0, name: 0, domain: 0, url: 0 }),
};

// ---------------------------------------------------------------- parquet (DuckDB)
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'registry-export-'));
const db = await DuckDBInstance.create(':memory:');
const con = await db.connect();
const q = (s) => s.replace(/'/g, "''");
for (const [name, rows] of Object.entries(tables)) {
  const cols = columns[name];
  await con.run(`CREATE TABLE ${name} (${cols.map((c) => `"${c}" ${duckType(c)}`).join(', ')})`);
  if (rows.length) {
    const nd = path.join(tmp, `${name}.ndjson`);
    fs.writeFileSync(nd, rows.map((r) => JSON.stringify(r)).join('\n') + '\n');
    const spec = cols.map((c) => `'${c}': '${duckType(c)}'`).join(', ');
    await con.run(`INSERT INTO ${name} SELECT * FROM read_json('${q(nd)}', format = 'newline_delimited', columns = {${spec}})`);
  }
  const out = path.join(api, `${name}.parquet`);
  await con.run(`COPY ${name} TO '${q(out)}' (FORMAT parquet, COMPRESSION zstd)`);
}
con.closeSync?.();
fs.rmSync(tmp, { recursive: true, force: true });

// ---------------------------------------------------------------- sqlite (node:sqlite)
const sqlitePath = path.join(api, 'registry.sqlite');
fs.rmSync(sqlitePath, { force: true });
const lite = new DatabaseSync(sqlitePath);
for (const [name, rows] of Object.entries(tables)) {
  const cols = columns[name];
  lite.exec(`CREATE TABLE ${name} (${cols.map((c) => `"${c}" ${sqliteType(c)}${c === 'id' ? ' PRIMARY KEY' : ''}`).join(', ')})`);
  const ins = lite.prepare(`INSERT INTO ${name} (${cols.map((c) => `"${c}"`).join(', ')}) VALUES (${cols.map(() => '?').join(', ')})`);
  lite.exec('BEGIN');
  for (const r of rows) ins.run(...cols.map((c) => (typeof r[c] === 'boolean' ? Number(r[c]) : r[c] ?? null)));
  lite.exec('COMMIT');
}
lite.exec(`CREATE TABLE meta (key TEXT PRIMARY KEY, value TEXT); INSERT INTO meta VALUES ('generated_at', '${new Date().toISOString()}'), ('registry', '${q(String(findingsDoc.registry ?? ''))}')`);
lite.close();

console.log(
  `[export] ${Object.entries(tables)
    .map(([n, r]) => `${n}: ${r.length}`)
    .join(', ')} -> dist/api/*.parquet, dist/api/registry.sqlite`,
);
